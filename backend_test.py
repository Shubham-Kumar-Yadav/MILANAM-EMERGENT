#!/usr/bin/env python3
"""
Milanam Backend API Testing Suite
Tests all backend endpoints with proper error handling
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class MilanamAPITester:
    def __init__(self, base_url="https://agent-register.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user = None
        self.test_post_id = None
        
    def log(self, message: str):
        """Log test message with timestamp"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
        
    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, 
                 data: Dict[Any, Any] = None, params: Dict[str, str] = None) -> tuple[bool, dict]:
        """Run a single API test"""
        url = f"{self.api_base}/{endpoint.lstrip('/')}"
        headers = {'Content-Type': 'application/json'}
        
        self.tests_run += 1
        self.log(f"🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, params=params, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                self.log(f"✅ {name} - Status: {response.status_code}")
                try:
                    return True, response.json()
                except:
                    return True, {"message": "Success - No JSON response"}
            else:
                self.log(f"❌ {name} - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    self.log(f"   Error: {error_data}")
                except:
                    self.log(f"   Response: {response.text}")
                return False, {}

        except requests.exceptions.RequestException as e:
            self.log(f"❌ {name} - Network Error: {str(e)}")
            return False, {}
        except Exception as e:
            self.log(f"❌ {name} - Error: {str(e)}")
            return False, {}

    def test_basic_endpoints(self):
        """Test basic API endpoints"""
        self.log("🚀 Starting Basic Endpoint Tests...")
        
        # Test root endpoint
        self.run_test("Root API", "GET", "/", 200)
        
        # Test cities endpoint
        success, cities_data = self.run_test("Get Cities", "GET", "/cities", 200)
        if success and "cities" in cities_data:
            self.log(f"   Found {len(cities_data['cities'])} cities")
        
        # Test stats endpoint
        success, stats_data = self.run_test("Get Stats", "GET", "/stats", 200)
        if success:
            self.log(f"   Stats: {stats_data}")
            
    def test_auth_flow(self):
        """Test complete authentication flow"""
        self.log("🔐 Starting Authentication Tests...")
        
        test_phone = "9876543210"
        
        # Test send OTP
        success, _ = self.run_test(
            "Send OTP", 
            "POST", 
            "/auth/send-otp",
            200,
            {"phone_or_email": test_phone}
        )
        
        # Test verify OTP with wrong OTP
        self.run_test(
            "Verify Wrong OTP",
            "POST",
            "/auth/verify-otp", 
            400,
            {"phone_or_email": test_phone, "otp": "999999"}
        )
        
        # Test verify OTP with correct test OTP
        success, otp_data = self.run_test(
            "Verify Correct OTP",
            "POST", 
            "/auth/verify-otp",
            200,
            {"phone_or_email": test_phone, "otp": "123456"}
        )
        
        if success:
            if otp_data.get("is_new_user"):
                self.log("   New user detected, proceeding with registration...")
                
                # Test user registration
                user_data = {
                    "name": "Test User",
                    "phone": test_phone,
                    "email": "test@milanam.com",
                    "city": "Mumbai"
                }
                
                success, user_response = self.run_test(
                    "Register User",
                    "POST",
                    "/auth/register",
                    200,
                    user_data
                )
                
                if success and "id" in user_response:
                    self.test_user = user_response
                    self.log(f"   User registered with ID: {user_response['id']}")
                    
                    # Test get user by ID
                    self.run_test(
                        "Get User by ID",
                        "GET",
                        f"/auth/user/{user_response['id']}",
                        200
                    )
            else:
                # Existing user
                self.test_user = otp_data.get("user")
                if self.test_user:
                    self.log(f"   Existing user found: {self.test_user['name']}")
            
    def test_posts_functionality(self):
        """Test posts CRUD operations"""
        self.log("📝 Starting Posts Tests...")
        
        if not self.test_user:
            self.log("⚠️ Skipping posts tests - no test user available")
            return
            
        # Test create post
        post_data = {
            "title": "Test Service Post",
            "description": "This is a test post for electrical services",
            "photos": ["https://example.com/photo1.jpg"],
            "location": "Andheri West",
            "city": "Mumbai", 
            "google_location": "https://maps.google.com/test",
            "contact_name": "Test Contact",
            "contact_phone": "9876543210"
        }
        
        success, post_response = self.run_test(
            "Create Post",
            "POST",
            f"/posts?user_id={self.test_user['id']}", 
            200,
            post_data
        )
        
        if success and "id" in post_response:
            self.test_post_id = post_response["id"]
            self.log(f"   Post created with ID: {self.test_post_id}")
            
        # Test get all posts
        self.run_test("Get All Posts", "GET", "/posts", 200)
        
        # Test get posts by city
        self.run_test("Get Posts by City", "GET", "/posts", 200, params={"city": "Mumbai"})
        
        # Test get user posts
        self.run_test(
            "Get User Posts",
            "GET", 
            f"/posts/user/{self.test_user['id']}",
            200
        )
        
        if self.test_post_id:
            # Test update post status (status passed as query parameter)
            self.run_test(
                "Update Post Status",
                "PUT",
                f"/posts/{self.test_post_id}/status",
                200,
                params={"status": "scheduled"}
            )
            
    def test_associates_functionality(self):
        """Test associates registration"""
        self.log("👷 Starting Associates Tests...")
        
        associate_data = {
            "name": "Test Associate 2",
            "phone": f"9876543{int(datetime.now().timestamp()) % 1000:03d}",  # Unique phone
            "email": f"associate{int(datetime.now().timestamp()) % 1000}@milanam.com", 
            "city": "Delhi",
            "services": ["Electrical", "Plumbing"],
            "experience": "5 years",
            "description": "Experienced electrician and plumber"
        }
        
        success, _ = self.run_test(
            "Register Associate",
            "POST",
            "/associates",
            200,
            associate_data
        )
        
        # Test get associates
        self.run_test("Get All Associates", "GET", "/associates", 200)
        
        # Test get associates by city
        self.run_test("Get Associates by City", "GET", "/associates", 200, params={"city": "Delhi"})
        
    def test_business_functionality(self):
        """Test business registration"""  
        self.log("🏢 Starting Business Tests...")
        
        business_data = {
            "business_name": "Test Business Ltd 2",
            "owner_name": "Business Owner 2",
            "phone": f"9876543{int(datetime.now().timestamp()) % 1000:03d}",  # Unique phone
            "email": f"business{int(datetime.now().timestamp()) % 1000}@milanam.com",
            "city": "Bangalore", 
            "category": "IT Services",
            "description": "Software development company"
        }
        
        success, _ = self.run_test(
            "Register Business", 
            "POST",
            "/businesses",
            200,
            business_data
        )
        
        # Test get businesses
        self.run_test("Get All Businesses", "GET", "/businesses", 200)
        
    def test_contact_functionality(self):
        """Test contact form submission"""
        self.log("📧 Starting Contact Tests...")
        
        contact_data = {
            "name": "Test Contact",
            "email": "contact@test.com",
            "phone": "9876543213",
            "message": "This is a test contact message"
        }
        
        self.run_test(
            "Submit Contact Form",
            "POST", 
            "/contact",
            200,
            contact_data
        )
        
    def run_all_tests(self):
        """Run complete test suite"""
        start_time = datetime.now()
        self.log("🎯 Starting Milanam Backend API Tests...")
        self.log(f"Backend URL: {self.base_url}")
        
        try:
            self.test_basic_endpoints()
            self.test_auth_flow() 
            self.test_posts_functionality()
            self.test_associates_functionality()
            self.test_business_functionality()
            self.test_contact_functionality()
            
        except Exception as e:
            self.log(f"❌ Test suite error: {str(e)}")
            
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        self.log(f"\n{'='*50}")
        self.log(f"📊 Test Results Summary")
        self.log(f"{'='*50}")
        self.log(f"Tests Run: {self.tests_run}")
        self.log(f"Tests Passed: {self.tests_passed}")
        self.log(f"Tests Failed: {self.tests_run - self.tests_passed}")
        self.log(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%" if self.tests_run > 0 else "Success Rate: 0%")
        self.log(f"Duration: {duration:.2f} seconds")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = MilanamAPITester()
    success = tester.run_all_tests()
    
    # Return appropriate exit code
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())