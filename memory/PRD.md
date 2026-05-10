# Milanam - Service Marketplace Platform PRD

## Overview
Milanam is a service marketplace platform where businesses can connect locally and customers can hire associates to get their work done. It serves as a comprehensive service marketplace for everything.

## Original Problem Statement
Build Milanam service marketplace with:
- Login with OTP (test OTP: 123456)
- Bottom nav: Home, Add Post (+), Profile
- Top nav: Logo, Back button, Menu dropdown, Login/Signup
- Create Post functionality
- Profile with Sub-home, Scheduled visits, Followups
- All UI in BLUE theme (no yellow)
- Dark visible placeholder text

## User Personas
1. **Service Seekers** - Customers looking to hire local service providers
2. **Associates** - Service providers offering various services
3. **Business Partners** - Companies wanting to partner with Milanam

## Core Requirements (Static)
- [x] OTP-based authentication
- [x] City-based service discovery
- [x] Post creation for service requests
- [x] Profile management with post tracking
- [x] Associate registration
- [x] Business partnership registration
- [x] Contact form
- [x] B2B services page

## What's Been Implemented (March 15, 2026)

### Latest Updates (May 10, 2026)

#### Real-Time OTP Authentication (May 10, 2026)
- **Dynamic OTP Generation**: Each OTP is uniquely generated (6 digits)
- **OTP Expiry**: 10 minutes validity
- **Attempt Limiting**: Max 3 failed attempts before OTP invalidation
- **Email OTP Ready**: Resend integration for email OTP (configure RESEND_API_KEY)
- **Demo Mode**: Shows OTP on screen when email not configured
- **Real User Registration**: New users are stored in MongoDB
- **No Seed Data**: Removed auto-seeding of dummy accounts

#### AI Voice Enquiry Assistant (May 10, 2026)
- **AI-powered form filling**: Users can now use an AI assistant to quickly create service enquiries
- **Natural language input**: Just describe your need in plain English (e.g., "I need a plumber urgently to fix my bathroom tap leak at Koramangala tomorrow morning")
- **Auto-fill**: AI extracts and automatically fills: Service Type, Title, Description, Location, Date, Time, Urgency
- **Gemini 3 Flash**: Uses cost-effective Gemini 3 Flash model for fast responses
- **Toggle interface**: Purple "Use AI Assistant (Quick Fill)" button at top of Create Service Request modal

#### ScheduledServiceCard UI Redesign (May 1, 2026)
- **Compact Header**: Slim green gradient bar with Case ID and service type badge
- **Inline Schedule Info**: Date/Time/Location displayed as horizontal pills instead of large boxes
- **Compact Contact Section**: Small avatar with provider/customer name and Details button
- **Clean Pricing**: Agreed amount and site visit fee in a subtle green container
- **Streamlined Actions**: Compact Chat and Cancel buttons side by side
- **Complete Visit**: Green CTA button for service providers to finish and generate invoice

### Previous Updates (March 15, 2026)

#### Service Request & Quotation System (NEW)
- **Enhanced Create Service Request Modal**:
  - Service Type dropdown (Plumbing, Electrical, Carpentry, etc.)
  - Urgency Level selector (Urgent/Normal/Flexible)
  - Preferred Date and Time inputs
  - GPS Location Capture button
  - Photos upload for accurate quotes

- **Associate/Business "Available Jobs" Tab**:
  - Shows all active service requests in their city
  - Displays service type, urgency, location, date/time, customer name
  - "Send Quotation" button for each job

- **Quotation Modal for Service Providers**:
  - Site Visit Charge (auto-calculated based on distance):
    - ₹50 within 5 KM
    - ₹100 within 10 KM  
    - ₹150 beyond 10 KM
  - Dynamic Price Breakup (add custom items like Material, Labor, etc.)
  - Final Estimate Range (Min/Max)
  - Additional Notes field

- **Customer "Quotations" Tab**:
  - View all received quotations with detailed price breakup
  - Accept/Reject quotation buttons
  - See associate name, type, and pricing

- **Post Status Flow**:
  - `active` → Shows in Sub-Home (customers) / Available Jobs (associates)
  - `quoted` → Shows in Followups (customers) / Quoted (associates)
  - `scheduled` → Shows in Scheduled tab (both)

- **Scheduled Service Features (NEW)**:
  - **Contact Details Panel**: 
    - For Associates: Shows customer name, phone (with copy button), location
    - For Customers: Shows service provider name, type, phone, location
    - "Open in Google Maps" button if GPS location captured
  - **Chat Box**:
    - Real-time messaging between customer and service provider
    - Message timestamps with date grouping (Today, Yesterday, etc.)
    - Sender name displayed for incoming messages
    - Only available for scheduled services

#### Previous Updates
- **File Upload UI (Demo)**: Added `FileUploadField` component for all document fields
  - Profile Photo (all users)
  - Shop Photo (Business)
  - Aadhar Card Photo (Associate)
  - PAN Card Photo (Associate)
  - Shop Registration Certificate (Business)
  - Features: Choose File, Camera Capture, URL paste option
  - File size validation (max 200 KB)
  - Preview with remove option
  
- **Location Capture (Business Partners Only)**: Added `LocationCaptureField` component
  - Uses browser Geolocation API
  - Captures latitude, longitude, accuracy, timestamp
  - View on Google Maps button
  - Update location feature
  - Error handling for permission denial, unavailable, timeout
  - Only visible in Business Partner's "Business Details" tab

### Home Page Sections
- Hero with FIND.HIRE.DONE tagline
- City selector with stats
- **Who We Are** - Platform description with benefits list and images
- **Available Services** - Painting, Plumber, Mechanic, Electrician, Construction, Salon, Deep Cleaning
- **From Local Hands to Your Home** - Inspirational section
- **What People Say** - Testimonials from Rajesh Kumar and Priya Sharma
- **Recent Posts** - Dynamic posts display

### Backend APIs
- `/api/auth/send-otp` - Send OTP to phone/email
- `/api/auth/verify-otp` - Verify OTP (test: 123456)
- `/api/auth/register` - User registration
- `/api/posts` - CRUD for posts
- `/api/associates` - Associate registration
- `/api/businesses` - Business registration
- `/api/contact` - Contact form submission
- `/api/stats` - Platform statistics
- `/api/cities` - Available cities list

### Frontend Pages
- **Home** - Hero section with FIND.HIRE.DONE, city selector, stats
- **Login** - OTP-based login flow
- **Profile** - User details, posts by status (Sub-home, Scheduled, Followups)
- **Create Post** - Modal with all fields (city, title, description, location, photos, contact)
- **Register Associate** - Full registration form with services selection
- **Partner Page** - Business partnership registration
- **Contact Page** - Contact form
- **B2B Services** - B2B offerings showcase
- **Admin Dashboard** - Complete platform analytics with data management

### Admin Dashboard Features
- Password-protected login (demo: admin123)
- Summary stats: Users, Associates, Businesses, Posts, Contacts
- City-wise statistics table
- Tabs for viewing all data with delete actions
- Logout functionality

### UI Features
- Blue theme throughout (no yellow)
- Dark visible placeholder text (gray-500)
- Top nav: Logo, Back button, Menu dropdown, Login
- Bottom nav: Home, Add Post (+), Profile
- Responsive design
- **City-specific stats** - Numbers change based on selected city
- **3 stat cards**: Businesses Registered, Associates Registered, Happy Customers

## Testing Status
- Backend: 100% tests passed
- Frontend: 90% tests passed (auth redirect working as designed)

## Login Flow

### Step 1: Select User Type
Users choose from 3 options with clear descriptions:
1. **Hire an Associate** (Customer) - Blue - "Looking to hire skilled professionals"
2. **I'm an Associate** (Service Provider) - Green - "Offer your services and connect with customers"
3. **Business Partner** (Business) - Purple - "Register your business and expand your reach"

### Step 2: Enter Phone & Verify OTP
- Shows selected user type badge
- "← Change login type" option to go back

### Profile Display
- **Top Navbar**: Shows name + colored badge (Customer/Associate/Business)
- **Profile Header**: Shows full label like "Associate (Service Provider)" or "Business (Business Partner)"

## Demo Accounts (for testing)
| Type | Phone | Name | City |
|------|-------|------|------|
| Business Partner | 1111111111 | Krishna Constructions | Bangalore |
| Business Partner | 2222222222 | Sharma Electricals | Bangalore |
| Associate | 3333333333 | Suresh Yadav | Bangalore |
| Associate | 4444444444 | Manoj Singh | Bangalore |
| Customer | 5555555555 | Priya Mehta | Bangalore |

**Note:** Use OTP `123456` for all demo logins

## Edit Profile Features (by User Type)

### Customer (Hire Associate)
- Full Name, City, Contact, Email
- Profile Picture URL
- Full Address

### Associate (Register as Associate)
**Basic Info:** Name, City, Contact, Email, Full Address, Profile Picture
**Services:** Services offered (multi-select), Experience, Service Range (KM), Description
**Documents:** Aadhar Number, PAN Number
**Bank Details:** Bank Name, Account Number, IFSC Code

### Business (Partner with Us)
**Basic Info:** Business Name, Owner Name, City, Primary Contact, Secondary Contact, Email, Full Address, Profile Picture
**Business Details:** Category, Year of Establishment, Service Range (KM), **Capture Business Location (GPS)**, Google Maps Link (optional), Shop Photo, Description
**Documents:** Shop Registration Certificate (with FileUpload UI)
**Bank Details:** Bank Name, Account Number, IFSC Code

## Prioritized Backlog

### P0 (Critical) - Completed
- [x] Authentication flow (3-role OTP login)
- [x] Home page with city selection
- [x] Create post functionality with unique IDs
- [x] Profile page with 3-column layout (Stats | Content | Updates)
- [x] File Upload Demo UI for documents
- [x] Location Capture for Business Partners
- [x] Service Request & Quotation flow (Enquiry -> Quote -> Schedule -> Complete)
- [x] In-app Chat for scheduled services
- [x] Cancel Visit & Complete Visit functionality
- [x] ScheduledServiceCard UI redesign (May 2026)

### P1 (High Priority) - Next Phase
- [ ] Document Verification System: Admin can approve/reject uploaded documents
- [ ] Real OTP integration (SMS/Email)
- [ ] Real cloud storage integration for file uploads

### P2 (Medium Priority)
- [ ] Ratings and Reviews: Customers rate associates after visit completion
- [ ] Enhanced Admin Analytics: Visual charts (pie/bar) for dashboard
- [ ] Search and filter posts
- [ ] Push notifications

### P3 (Future)
- [ ] Profile Completion Indicator
- [ ] Payment integration
- [ ] Mobile app (React Native)
- [ ] Refactoring: Break down monolithic App.js (5000+ lines) and server.py (1300+ lines)

## Tech Stack
- Frontend: React.js, Tailwind CSS, Lucide Icons
- Backend: FastAPI, MongoDB
- Auth: OTP-based (simulated for testing)

## Next Steps
1. Integrate real SMS/Email OTP service
2. Add cloud image upload
3. Implement search functionality
4. Add ratings system
