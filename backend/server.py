from fastapi import FastAPI, APIRouter, HTTPException, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============== Models ==============

class UserCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: str
    city: str
    user_type: str = "customer"  # customer, business, associate
    photo_url: Optional[str] = None

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: Optional[str] = None
    phone: str
    city: str
    user_type: str = "customer"  # customer, business, associate
    photo_url: Optional[str] = "https://api.dicebear.com/7.x/avataaars/svg?seed=default"
    full_address: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    photo_url: Optional[str] = None
    full_address: Optional[str] = None

class LoginRequest(BaseModel):
    phone_or_email: str

class OTPVerifyRequest(BaseModel):
    phone_or_email: str
    otp: str
    user_type: str = "customer"

class PostCreate(BaseModel):
    title: str
    description: str
    photos: List[str] = []
    location: str
    city: str
    google_location: Optional[str] = None
    captured_location: Optional[str] = None  # JSON with lat/long
    contact_name: str
    contact_phone: Optional[str] = None
    service_type: Optional[str] = None
    preferred_date: Optional[str] = None
    preferred_time: Optional[str] = None
    urgency: str = "normal"  # urgent, normal, flexible

class Quotation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    associate_id: str
    associate_name: str
    associate_phone: str
    associate_type: str  # associate or business
    site_visit_charge: int = 50  # Based on distance
    distance_km: Optional[float] = None
    min_estimate: int = 0
    max_estimate: int = 0
    price_breakup: List[dict] = []  # [{item: "Material", amount: 500}, ...]
    notes: Optional[str] = None
    status: str = "pending"  # pending, accepted, rejected
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Post(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    description: str
    photos: List[str] = []
    location: str
    city: str
    google_location: Optional[str] = None
    captured_location: Optional[str] = None
    contact_name: str
    contact_phone: Optional[str] = None
    service_type: Optional[str] = None
    preferred_date: Optional[str] = None
    preferred_time: Optional[str] = None
    urgency: str = "normal"
    status: str = "active"  # active, quoted, scheduled, in_progress, completed, cancelled
    quotations: List[dict] = []
    accepted_quotation_id: Optional[str] = None
    messages: List[dict] = []  # Chat messages
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatMessage(BaseModel):
    sender_id: str
    sender_name: str
    sender_type: str  # customer, associate, business
    message: str

class AssociateRegister(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    city: str
    services: List[str] = []
    experience: Optional[str] = None
    description: Optional[str] = None

class Associate(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    phone: str
    email: Optional[str] = None
    city: str
    photo_url: Optional[str] = "https://api.dicebear.com/7.x/avataaars/svg?seed=default"
    services: List[str] = []
    experience: Optional[str] = None
    description: Optional[str] = None
    service_range_km: Optional[int] = None
    aadhar_number: Optional[str] = None
    pan_number: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_name: Optional[str] = None
    verified: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AssociateUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    photo_url: Optional[str] = None
    services: Optional[List[str]] = None
    experience: Optional[str] = None
    description: Optional[str] = None
    service_range_km: Optional[int] = None
    aadhar_number: Optional[str] = None
    pan_number: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_name: Optional[str] = None

class BusinessRegister(BaseModel):
    business_name: str
    owner_name: str
    phone: str
    email: Optional[str] = None
    city: str
    category: str
    description: Optional[str] = None

class Business(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    business_name: str
    owner_name: str
    phone: str
    primary_contact: Optional[str] = None
    secondary_contact: Optional[str] = None
    email: Optional[str] = None
    city: str
    full_address: Optional[str] = None
    category: str
    description: Optional[str] = None
    service_range_km: Optional[int] = None
    shop_registration_certificate: Optional[str] = None
    map_pin_location: Optional[str] = None
    captured_location: Optional[str] = None  # JSON string with lat, long, accuracy, timestamp
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_name: Optional[str] = None
    shop_photo: Optional[str] = None
    year_of_establishment: Optional[int] = None
    verified: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BusinessUpdate(BaseModel):
    business_name: Optional[str] = None
    owner_name: Optional[str] = None
    primary_contact: Optional[str] = None
    secondary_contact: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    full_address: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    service_range_km: Optional[int] = None
    shop_registration_certificate: Optional[str] = None
    map_pin_location: Optional[str] = None
    captured_location: Optional[str] = None  # JSON string with lat, long, accuracy, timestamp
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_name: Optional[str] = None
    shop_photo: Optional[str] = None
    year_of_establishment: Optional[int] = None

class ContactForm(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    message: str

# ============== Auth Routes ==============

@api_router.post("/auth/send-otp")
async def send_otp(request: LoginRequest):
    """Send OTP to phone or email (simulated - always returns success)"""
    # In production, integrate with SMS/Email service
    logger.info(f"OTP sent to: {request.phone_or_email}")
    return {"success": True, "message": "OTP sent successfully"}

@api_router.post("/auth/verify-otp")
async def verify_otp(request: OTPVerifyRequest):
    """Verify OTP and return user data (test OTP: 123456)"""
    if request.otp != "123456":
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    # Check for user based on the expected user_type
    user_type = request.user_type
    
    # Check in appropriate collection based on user_type
    if user_type == "business":
        user = await db.businesses.find_one(
            {"$or": [{"phone": request.phone_or_email}, {"email": request.phone_or_email}]},
            {"_id": 0}
        )
        if user:
            user["user_type"] = "business"
            return {"success": True, "user": user, "is_new_user": False}
    elif user_type == "associate":
        user = await db.associates.find_one(
            {"$or": [{"phone": request.phone_or_email}, {"email": request.phone_or_email}]},
            {"_id": 0}
        )
        if user:
            user["user_type"] = "associate"
            return {"success": True, "user": user, "is_new_user": False}
    else:
        # Customer/user type
        user = await db.users.find_one(
            {"$or": [{"phone": request.phone_or_email}, {"email": request.phone_or_email}]},
            {"_id": 0}
        )
        if user:
            user["user_type"] = "customer"
            return {"success": True, "user": user, "is_new_user": False}
    
    return {"success": True, "user": None, "is_new_user": True, "phone_or_email": request.phone_or_email}

@api_router.post("/auth/register", response_model=User)
async def register_user(user_data: UserCreate):
    """Register a new user"""
    # Check if user already exists
    existing = await db.users.find_one(
        {"$or": [{"phone": user_data.phone}, {"email": user_data.email}]},
        {"_id": 0}
    )
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    
    user = User(**user_data.model_dump())
    doc = user.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.users.insert_one(doc)
    return user

@api_router.get("/auth/user/{user_id}", response_model=User)
async def get_user(user_id: str):
    """Get user by ID"""
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if isinstance(user.get('created_at'), str):
        user['created_at'] = datetime.fromisoformat(user['created_at'])
    return user

@api_router.put("/auth/user/{user_id}")
async def update_user(user_id: str, update_data: UserUpdate):
    """Update user profile"""
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    
    # Check if user exists first
    existing = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")
    
    if update_dict:
        await db.users.update_one({"id": user_id}, {"$set": update_dict})
    
    updated_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    return {"success": True, "user": updated_user}

@api_router.get("/auth/user-by-phone/{phone}")
async def get_user_by_phone(phone: str):
    """Get user by phone number - checks business and associate first"""
    
    # Check if it's a business first (Partner with us)
    business = await db.businesses.find_one({"phone": phone}, {"_id": 0})
    if business:
        return {"found": True, "type": "business", "data": business}
    
    # Check if it's an associate (Register as associate)
    associate = await db.associates.find_one({"phone": phone}, {"_id": 0})
    if associate:
        return {"found": True, "type": "associate", "data": associate}
    
    # Check if it's a regular user/customer (Hire associate)
    user = await db.users.find_one({"phone": phone}, {"_id": 0})
    if user:
        return {"found": True, "type": "user", "data": user}
    
    return {"found": False}

# ============== Posts Routes ==============

@api_router.post("/posts", response_model=Post)
async def create_post(post_data: PostCreate, user_id: str):
    """Create a new post"""
    post = Post(user_id=user_id, **post_data.model_dump())
    doc = post.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.posts.insert_one(doc)
    return post

@api_router.get("/posts", response_model=List[Post])
async def get_posts(city: Optional[str] = None, status: Optional[str] = None):
    """Get all posts, optionally filtered by city and status"""
    query = {}
    if city:
        query["city"] = city
    if status:
        query["status"] = status
    
    posts = await db.posts.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    for post in posts:
        if isinstance(post.get('created_at'), str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

@api_router.get("/posts/user/{user_id}", response_model=List[Post])
async def get_user_posts(user_id: str, status: Optional[str] = None):
    """Get posts by user ID"""
    query = {"user_id": user_id}
    if status:
        query["status"] = status
    
    posts = await db.posts.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    for post in posts:
        if isinstance(post.get('created_at'), str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

@api_router.put("/posts/{post_id}/status")
async def update_post_status(post_id: str, status: str):
    """Update post status"""
    result = await db.posts.update_one(
        {"id": post_id},
        {"$set": {"status": status}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"success": True}

@api_router.delete("/posts/{post_id}")
async def delete_post(post_id: str):
    """Delete a post"""
    result = await db.posts.delete_one({"id": post_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"success": True}

@api_router.get("/posts/available/{city}")
async def get_available_posts(city: str):
    """Get all active posts in a city for associates to view and quote"""
    posts = await db.posts.find(
        {"city": city, "status": {"$in": ["active", "quoted"]}},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    
    for post in posts:
        if isinstance(post.get('created_at'), str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

@api_router.get("/posts/quoted/{associate_id}")
async def get_quoted_posts(associate_id: str):
    """Get posts where this associate has submitted a quotation"""
    posts = await db.posts.find(
        {"quotations.associate_id": associate_id},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    
    for post in posts:
        if isinstance(post.get('created_at'), str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

@api_router.get("/posts/scheduled/{associate_id}")
async def get_scheduled_posts(associate_id: str):
    """Get posts scheduled with this associate"""
    posts = await db.posts.find(
        {
            "status": "scheduled",
            "quotations": {
                "$elemMatch": {
                    "associate_id": associate_id,
                    "status": "accepted"
                }
            }
        },
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    
    for post in posts:
        if isinstance(post.get('created_at'), str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

class QuotationSubmit(BaseModel):
    associate_id: str
    associate_name: str
    associate_phone: str
    associate_type: str
    site_visit_charge: int = 50
    distance_km: Optional[float] = None
    min_estimate: int
    max_estimate: int
    price_breakup: List[dict] = []
    notes: Optional[str] = None

@api_router.post("/posts/{post_id}/quote")
async def submit_quotation(post_id: str, quotation: QuotationSubmit):
    """Submit a quotation for a post"""
    # Check if post exists
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check if associate already quoted
    existing_quotes = post.get("quotations", [])
    for q in existing_quotes:
        if q.get("associate_id") == quotation.associate_id:
            raise HTTPException(status_code=400, detail="You have already submitted a quotation")
    
    # Create quotation
    quote_data = {
        "id": str(uuid.uuid4()),
        **quotation.model_dump(),
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    # Update post with quotation and change status to "quoted"
    await db.posts.update_one(
        {"id": post_id},
        {
            "$push": {"quotations": quote_data},
            "$set": {"status": "quoted"}
        }
    )
    
    return {"success": True, "quotation_id": quote_data["id"]}

@api_router.put("/posts/{post_id}/quote/{quotation_id}/accept")
async def accept_quotation(post_id: str, quotation_id: str):
    """Customer accepts a quotation - moves post to scheduled"""
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Update quotation status and post status
    quotations = post.get("quotations", [])
    updated = False
    for q in quotations:
        if q.get("id") == quotation_id:
            q["status"] = "accepted"
            updated = True
        else:
            q["status"] = "rejected"
    
    if not updated:
        raise HTTPException(status_code=404, detail="Quotation not found")
    
    await db.posts.update_one(
        {"id": post_id},
        {
            "$set": {
                "quotations": quotations,
                "status": "scheduled",
                "accepted_quotation_id": quotation_id
            }
        }
    )
    
    return {"success": True, "message": "Quotation accepted, service scheduled"}

@api_router.put("/posts/{post_id}/quote/{quotation_id}/reject")
async def reject_quotation(post_id: str, quotation_id: str):
    """Customer rejects a specific quotation"""
    result = await db.posts.update_one(
        {"id": post_id, "quotations.id": quotation_id},
        {"$set": {"quotations.$.status": "rejected"}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Post or quotation not found")
    
    return {"success": True}

@api_router.put("/posts/{post_id}/complete")
async def complete_post(post_id: str):
    """Mark a post/service as completed"""
    result = await db.posts.update_one(
        {"id": post_id},
        {"$set": {"status": "completed"}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"success": True}

# ============== Chat Routes ==============

@api_router.post("/posts/{post_id}/messages")
async def send_message(post_id: str, message: ChatMessage):
    """Send a chat message for a scheduled service"""
    # Check post exists and is scheduled
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    if post.get("status") != "scheduled":
        raise HTTPException(status_code=400, detail="Chat is only available for scheduled services")
    
    # Create message
    msg_data = {
        "id": str(uuid.uuid4()),
        **message.model_dump(),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    # Add message to post
    await db.posts.update_one(
        {"id": post_id},
        {"$push": {"messages": msg_data}}
    )
    
    return {"success": True, "message": msg_data}

@api_router.get("/posts/{post_id}/messages")
async def get_messages(post_id: str):
    """Get all chat messages for a post"""
    post = await db.posts.find_one({"id": post_id}, {"_id": 0, "messages": 1})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post.get("messages", [])

@api_router.get("/posts/{post_id}/details")
async def get_post_details(post_id: str):
    """Get full post details including contact info for scheduled services"""
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # If scheduled, get accepted quotation's associate details
    if post.get("status") == "scheduled" and post.get("accepted_quotation_id"):
        accepted_quote = None
        for q in post.get("quotations", []):
            if q.get("id") == post.get("accepted_quotation_id"):
                accepted_quote = q
                break
        
        if accepted_quote:
            # Get associate full details
            associate_type = accepted_quote.get("associate_type")
            if associate_type == "business":
                associate = await db.businesses.find_one(
                    {"id": accepted_quote.get("associate_id")},
                    {"_id": 0}
                )
            else:
                associate = await db.associates.find_one(
                    {"id": accepted_quote.get("associate_id")},
                    {"_id": 0}
                )
            
            if associate:
                post["associate_details"] = {
                    "id": accepted_quote.get("associate_id"),
                    "name": accepted_quote.get("associate_name"),
                    "phone": accepted_quote.get("associate_phone"),
                    "type": associate_type,
                    "city": associate.get("city"),
                    "full_address": associate.get("full_address"),
                    "email": associate.get("email"),
                    "services": associate.get("services", []),
                    "rating": 4.5  # Demo rating
                }
    
    return post


# ============== Profile Stats Routes ==============

@api_router.get("/profile-stats/{user_type}/{identifier}")
async def get_profile_stats(user_type: str, identifier: str):
    """Get profile statistics for a user based on their type"""
    import random
    
    # Get user data based on type
    user_data = None
    if user_type == "customer" or user_type == "user":
        user_data = await db.users.find_one(
            {"$or": [{"id": identifier}, {"phone": identifier}]},
            {"_id": 0}
        )
    elif user_type == "associate":
        user_data = await db.associates.find_one(
            {"$or": [{"id": identifier}, {"phone": identifier}]},
            {"_id": 0}
        )
    elif user_type == "business":
        user_data = await db.businesses.find_one(
            {"$or": [{"id": identifier}, {"phone": identifier}]},
            {"_id": 0}
        )
    
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get joining date
    joining_date = user_data.get("created_at")
    if isinstance(joining_date, datetime):
        joining_date = joining_date.isoformat()
    
    # Generate demo stats (in production, these would come from actual transaction data)
    # Base stats on user type
    if user_type == "customer" or user_type == "user":
        return {
            "rating": round(random.uniform(3.5, 5.0), 1),
            "total_reviews": random.randint(0, 20),
            "service_requests": random.randint(0, 15),
            "joining_date": joining_date
        }
    else:
        # Associate or Business stats
        visits = random.randint(10, 200)
        avg_earning = random.randint(1500, 5000)
        return {
            "rating": round(random.uniform(3.5, 5.0), 1),
            "total_reviews": random.randint(5, 100),
            "visits_completed": visits,
            "total_earning": visits * avg_earning,
            "highest_earning": random.randint(10000, 50000),
            "average_earning": avg_earning,
            "max_range_serviced": random.randint(5, 50),
            "joining_date": joining_date
        }


@api_router.get("/updates/{user_type}/{identifier}")
async def get_user_updates(user_type: str, identifier: str):
    """Get updates/notifications for a user"""
    import random
    from datetime import timedelta
    
    now = datetime.now(timezone.utc)
    
    # Generate demo updates based on user type
    if user_type == "customer" or user_type == "user":
        updates = [
            {
                "id": 1,
                "type": "accepted",
                "title": "Service Request Accepted",
                "message": "Suresh Yadav accepted your plumbing request",
                "service": "Plumbing",
                "time": (now - timedelta(hours=2)).isoformat(),
                "read": False
            },
            {
                "id": 2,
                "type": "message",
                "title": "New Message",
                "message": "You have a new message from Manoj Singh regarding your painting work",
                "service": "Painting",
                "time": (now - timedelta(hours=5)).isoformat(),
                "read": False
            },
            {
                "id": 3,
                "type": "completed",
                "title": "Service Completed",
                "message": "Your electrical repair has been marked as completed",
                "service": "Electrical",
                "time": (now - timedelta(days=1)).isoformat(),
                "read": True
            },
            {
                "id": 4,
                "type": "cancelled",
                "title": "Service Cancelled",
                "message": "Your AC repair request was cancelled by the associate",
                "service": "AC Repair",
                "time": (now - timedelta(days=2)).isoformat(),
                "read": True
            }
        ]
    else:
        # Associate or Business updates
        updates = [
            {
                "id": 1,
                "type": "new_request",
                "title": "New Service Request",
                "message": "Priya Mehta requested plumbing service in your area",
                "service": "Plumbing",
                "time": (now - timedelta(hours=1)).isoformat(),
                "read": False
            },
            {
                "id": 2,
                "type": "message",
                "title": "New Message",
                "message": "Customer sent a message about the painting project details",
                "service": "Painting",
                "time": (now - timedelta(hours=3)).isoformat(),
                "read": False
            },
            {
                "id": 3,
                "type": "accepted",
                "title": "Request Confirmed",
                "message": "Customer confirmed your visit for tomorrow at 10 AM",
                "service": "Carpentry",
                "time": (now - timedelta(hours=6)).isoformat(),
                "read": True
            },
            {
                "id": 4,
                "type": "completed",
                "title": "Payment Received",
                "message": "Payment of ₹2,500 received for electrical work",
                "service": "Electrical",
                "time": (now - timedelta(days=1)).isoformat(),
                "read": True
            },
            {
                "id": 5,
                "type": "cancelled",
                "title": "Request Cancelled",
                "message": "Customer cancelled the deep cleaning request",
                "service": "Deep Cleaning",
                "time": (now - timedelta(days=3)).isoformat(),
                "read": True
            }
        ]
    
    return updates



# ============== Associate Routes ==============

@api_router.post("/associates", response_model=Associate)
async def register_associate(data: AssociateRegister):
    """Register as an associate"""
    # Check if already registered
    existing = await db.associates.find_one({"phone": data.phone}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Already registered as associate")
    
    associate = Associate(**data.model_dump())
    doc = associate.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.associates.insert_one(doc)
    return associate

@api_router.get("/associates", response_model=List[Associate])
async def get_associates(city: Optional[str] = None, service: Optional[str] = None):
    """Get all associates"""
    query = {}
    if city:
        query["city"] = city
    if service:
        query["services"] = {"$in": [service]}
    
    associates = await db.associates.find(query, {"_id": 0}).to_list(100)
    for a in associates:
        if isinstance(a.get('created_at'), str):
            a['created_at'] = datetime.fromisoformat(a['created_at'])
    return associates

@api_router.get("/associates/{associate_id}")
async def get_associate(associate_id: str):
    """Get associate by ID"""
    associate = await db.associates.find_one({"id": associate_id}, {"_id": 0})
    if not associate:
        raise HTTPException(status_code=404, detail="Associate not found")
    return associate

@api_router.put("/associates/{associate_id}")
async def update_associate(associate_id: str, update_data: AssociateUpdate):
    """Update associate profile"""
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.associates.update_one({"id": associate_id}, {"$set": update_dict})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Associate not found")
    
    updated = await db.associates.find_one({"id": associate_id}, {"_id": 0})
    return {"success": True, "associate": updated}

@api_router.put("/associates/by-phone/{phone}")
async def update_associate_by_phone(phone: str, update_data: AssociateUpdate):
    """Update associate profile by phone"""
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    
    # Check if associate exists first
    existing = await db.associates.find_one({"phone": phone}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Associate not found")
    
    if update_dict:
        await db.associates.update_one({"phone": phone}, {"$set": update_dict})
    
    updated = await db.associates.find_one({"phone": phone}, {"_id": 0})
    return {"success": True, "associate": updated}

# ============== Business Routes ==============

@api_router.post("/businesses", response_model=Business)
async def register_business(data: BusinessRegister):
    """Register a business"""
    existing = await db.businesses.find_one({"phone": data.phone}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Business already registered")
    
    business = Business(**data.model_dump())
    doc = business.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.businesses.insert_one(doc)
    return business

@api_router.get("/businesses/{business_id}")
async def get_business(business_id: str):
    """Get business by ID"""
    business = await db.businesses.find_one({"id": business_id}, {"_id": 0})
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business

@api_router.put("/businesses/{business_id}")
async def update_business(business_id: str, update_data: BusinessUpdate):
    """Update business profile"""
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.businesses.update_one({"id": business_id}, {"$set": update_dict})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Business not found")
    
    updated = await db.businesses.find_one({"id": business_id}, {"_id": 0})
    return {"success": True, "business": updated}

@api_router.put("/businesses/by-phone/{phone}")
async def update_business_by_phone(phone: str, update_data: BusinessUpdate):
    """Update business profile by phone"""
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    
    # Check if business exists first
    existing = await db.businesses.find_one({"phone": phone}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Business not found")
    
    if update_dict:
        await db.businesses.update_one({"phone": phone}, {"$set": update_dict})
    
    updated = await db.businesses.find_one({"phone": phone}, {"_id": 0})
    return {"success": True, "business": updated}

@api_router.get("/businesses", response_model=List[Business])
async def get_businesses(city: Optional[str] = None, category: Optional[str] = None):
    """Get all businesses"""
    query = {}
    if city:
        query["city"] = city
    if category:
        query["category"] = category
    
    businesses = await db.businesses.find(query, {"_id": 0}).to_list(100)
    for b in businesses:
        if isinstance(b.get('created_at'), str):
            b['created_at'] = datetime.fromisoformat(b['created_at'])
    return businesses

# ============== Contact Routes ==============

@api_router.post("/contact")
async def submit_contact(data: ContactForm):
    """Submit contact form"""
    doc = data.model_dump()
    doc['id'] = str(uuid.uuid4())
    doc['created_at'] = datetime.now(timezone.utc).isoformat()
    
    await db.contacts.insert_one(doc)
    return {"success": True, "message": "Message sent successfully"}

# ============== Admin Routes ==============

ADMIN_PASSWORD = "admin123"  # Simple admin password for demo

class AdminLoginRequest(BaseModel):
    password: str

@api_router.post("/admin/login")
async def admin_login(request: AdminLoginRequest):
    """Admin login with password"""
    if request.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid admin password")
    return {"success": True, "message": "Admin logged in successfully"}

@api_router.get("/admin/dashboard")
async def get_admin_dashboard():
    """Get complete dashboard data for admin"""
    # Get counts
    users_count = await db.users.count_documents({})
    businesses_count = await db.businesses.count_documents({})
    associates_count = await db.associates.count_documents({})
    posts_count = await db.posts.count_documents({})
    contacts_count = await db.contacts.count_documents({})
    
    # Get all data
    users = await db.users.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    businesses = await db.businesses.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    associates = await db.associates.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    posts = await db.posts.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    contacts = await db.contacts.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
    
    # Get city-wise stats
    city_stats = {}
    for city in INDIAN_CITIES:
        city_users = await db.users.count_documents({"city": city})
        city_associates = await db.associates.count_documents({"city": city})
        city_businesses = await db.businesses.count_documents({"city": city})
        city_posts = await db.posts.count_documents({"city": city})
        if city_users > 0 or city_associates > 0 or city_businesses > 0 or city_posts > 0:
            city_stats[city] = {
                "users": city_users,
                "associates": city_associates,
                "businesses": city_businesses,
                "posts": city_posts
            }
    
    return {
        "summary": {
            "total_users": users_count,
            "total_businesses": businesses_count,
            "total_associates": associates_count,
            "total_posts": posts_count,
            "total_contacts": contacts_count
        },
        "city_stats": city_stats,
        "data": {
            "users": users,
            "businesses": businesses,
            "associates": associates,
            "posts": posts,
            "contacts": contacts
        }
    }

@api_router.get("/admin/users")
async def get_all_users():
    """Get all registered users"""
    users = await db.users.find({}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    return {"users": users, "count": len(users)}

@api_router.get("/admin/contacts")
async def get_all_contacts():
    """Get all contact form submissions"""
    contacts = await db.contacts.find({}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    return {"contacts": contacts, "count": len(contacts)}

@api_router.delete("/admin/user/{user_id}")
async def delete_user(user_id: str):
    """Delete a user"""
    result = await db.users.delete_one({"id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"success": True}

@api_router.delete("/admin/associate/{associate_id}")
async def delete_associate(associate_id: str):
    """Delete an associate"""
    result = await db.associates.delete_one({"id": associate_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Associate not found")
    return {"success": True}

@api_router.delete("/admin/business/{business_id}")
async def delete_business(business_id: str):
    """Delete a business"""
    result = await db.businesses.delete_one({"id": business_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Business not found")
    return {"success": True}

# ============== Stats Routes ==============

@api_router.get("/stats")
async def get_stats(city: Optional[str] = None):
    """Get platform statistics, optionally filtered by city"""
    
    # Base query for city filter
    query = {"city": city} if city else {}
    
    # Get actual counts from database
    businesses_count = await db.businesses.count_documents(query)
    associates_count = await db.associates.count_documents(query)
    customers_count = await db.users.count_documents(query)
    
    # Add demo numbers for display purposes (to show activity)
    # These are base numbers + actual database counts
    demo_base = {
        "Mumbai": {"businesses": 127, "associates": 284, "customers": 1520},
        "Delhi": {"businesses": 156, "associates": 312, "customers": 1890},
        "Bangalore": {"businesses": 189, "associates": 425, "customers": 2150},
        "Hyderabad": {"businesses": 98, "associates": 187, "customers": 980},
        "Chennai": {"businesses": 112, "associates": 234, "customers": 1230},
        "Kolkata": {"businesses": 87, "associates": 156, "customers": 890},
        "Pune": {"businesses": 134, "associates": 267, "customers": 1450},
        "Ahmedabad": {"businesses": 76, "associates": 145, "customers": 720},
        "Jaipur": {"businesses": 65, "associates": 123, "customers": 650},
        "Surat": {"businesses": 54, "associates": 98, "customers": 520},
        "Lucknow": {"businesses": 43, "associates": 87, "customers": 430},
        "Kanpur": {"businesses": 38, "associates": 72, "customers": 380},
        "Nagpur": {"businesses": 45, "associates": 89, "customers": 450},
        "Indore": {"businesses": 52, "associates": 104, "customers": 510},
        "Thane": {"businesses": 67, "associates": 134, "customers": 680},
        "Bhopal": {"businesses": 41, "associates": 82, "customers": 410},
        "Visakhapatnam": {"businesses": 35, "associates": 67, "customers": 350},
        "Patna": {"businesses": 29, "associates": 54, "customers": 290},
        "Vadodara": {"businesses": 48, "associates": 96, "customers": 480},
        "Ghaziabad": {"businesses": 56, "associates": 112, "customers": 560}
    }
    
    if city and city in demo_base:
        # Return city-specific demo numbers + actual counts
        return {
            "businesses": demo_base[city]["businesses"] + businesses_count,
            "associates": demo_base[city]["associates"] + associates_count,
            "customers": demo_base[city]["customers"] + customers_count
        }
    else:
        # Return total of all cities + actual counts
        total_businesses = sum(d["businesses"] for d in demo_base.values()) + businesses_count
        total_associates = sum(d["associates"] for d in demo_base.values()) + associates_count
        total_customers = sum(d["customers"] for d in demo_base.values()) + customers_count
        return {
            "businesses": total_businesses,
            "associates": total_associates,
            "customers": total_customers
        }

# ============== Cities ==============

INDIAN_CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat",
    "Lucknow", "Kanpur", "Nagpur", "Indore", "Thane",
    "Bhopal", "Visakhapatnam", "Patna", "Vadodara", "Ghaziabad"
]

@api_router.get("/cities")
async def get_cities():
    """Get list of available cities"""
    return {"cities": INDIAN_CITIES}

# ============== Seed Demo Data ==============

@api_router.post("/seed-demo-data")
async def seed_demo_data():
    """Seed demo accounts for testing - All in Bangalore"""
    
    # Demo Business Partners (Partner with us) - 1111111111, 2222222222 - Bangalore
    business_partners = [
        {
            "id": str(uuid.uuid4()),
            "business_name": "Krishna Constructions",
            "owner_name": "Ramesh Sharma",
            "phone": "1111111111",
            "email": "ramesh@krishnaconstructions.com",
            "city": "Bangalore",
            "category": "Construction",
            "description": "Leading construction company with 15+ years experience",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "business_name": "Sharma Electricals",
            "owner_name": "Vijay Kumar",
            "phone": "2222222222",
            "email": "vijay@sharmaelectricals.com",
            "city": "Bangalore",
            "category": "Electrical",
            "description": "Professional electrical services for residential and commercial",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    # Demo Associates (Register as associate) - 3333333333, 4444444444 - Bangalore
    associates = [
        {
            "id": str(uuid.uuid4()),
            "name": "Suresh Yadav",
            "phone": "3333333333",
            "email": "suresh.yadav@email.com",
            "city": "Bangalore",
            "services": ["Plumbing", "Painting", "Carpentry"],
            "experience": "8 years",
            "description": "Experienced plumber and painter, available for all types of residential work",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Manoj Singh",
            "phone": "4444444444",
            "email": "manoj.singh@email.com",
            "city": "Bangalore",
            "services": ["Electrician", "AC Repair", "Appliance Repair"],
            "experience": "10 years",
            "description": "Certified electrician with expertise in home and industrial electrical work",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    # Demo Customer (Hire associate) - 5555555555 - Bangalore
    customers = [
        {
            "id": str(uuid.uuid4()),
            "name": "Priya Mehta",
            "phone": "5555555555",
            "email": "priya.mehta@email.com",
            "city": "Bangalore",
            "user_type": "customer",
            "photo_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=priya",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    # Insert data (skip if already exists)
    results = {"businesses": 0, "associates": 0, "customers": 0}
    
    for bp in business_partners:
        existing = await db.businesses.find_one({"phone": bp["phone"]})
        if not existing:
            await db.businesses.insert_one(bp)
            results["businesses"] += 1
    
    for assoc in associates:
        existing = await db.associates.find_one({"phone": assoc["phone"]})
        if not existing:
            await db.associates.insert_one(assoc)
            results["associates"] += 1
    
    for cust in customers:
        existing = await db.users.find_one({"phone": cust["phone"]})
        if not existing:
            await db.users.insert_one(cust)
            results["customers"] += 1
    
    return {
        "success": True,
        "message": "Demo data seeded successfully - All accounts in Bangalore",
        "created": results,
        "demo_accounts": {
            "business_partners": ["1111111111", "2222222222"],
            "associates": ["3333333333", "4444444444"],
            "customers": ["5555555555"],
            "city": "Bangalore"
        }
    }

@api_router.post("/reset-demo-data")
async def reset_demo_data():
    """Clear all data and re-seed with correct demo accounts"""
    # Clear all collections
    await db.businesses.delete_many({})
    await db.associates.delete_many({})
    await db.users.delete_many({})
    await db.posts.delete_many({})
    await db.contacts.delete_many({})
    
    # Re-seed with correct data (all in Bangalore)
    business_partners = [
        {
            "id": str(uuid.uuid4()),
            "business_name": "Krishna Constructions",
            "owner_name": "Ramesh Sharma",
            "phone": "1111111111",
            "email": "ramesh@krishnaconstructions.com",
            "city": "Bangalore",
            "category": "Construction",
            "description": "Leading construction company with 15+ years experience",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "business_name": "Sharma Electricals",
            "owner_name": "Vijay Kumar",
            "phone": "2222222222",
            "email": "vijay@sharmaelectricals.com",
            "city": "Bangalore",
            "category": "Electrical",
            "description": "Professional electrical services for residential and commercial",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    associates = [
        {
            "id": str(uuid.uuid4()),
            "name": "Suresh Yadav",
            "phone": "3333333333",
            "email": "suresh.yadav@email.com",
            "city": "Bangalore",
            "services": ["Plumbing", "Painting", "Carpentry"],
            "experience": "8 years",
            "description": "Experienced plumber and painter, available for all types of residential work",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Manoj Singh",
            "phone": "4444444444",
            "email": "manoj.singh@email.com",
            "city": "Bangalore",
            "services": ["Electrician", "AC Repair", "Appliance Repair"],
            "experience": "10 years",
            "description": "Certified electrician with expertise in home and industrial electrical work",
            "verified": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    customers = [
        {
            "id": str(uuid.uuid4()),
            "name": "Priya Mehta",
            "phone": "5555555555",
            "email": "priya.mehta@email.com",
            "city": "Bangalore",
            "user_type": "customer",
            "photo_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=priya",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    # Insert fresh data
    for bp in business_partners:
        await db.businesses.insert_one(bp)
    
    for assoc in associates:
        await db.associates.insert_one(assoc)
    
    for cust in customers:
        await db.users.insert_one(cust)
    
    return {
        "success": True,
        "message": "Data reset complete - All 5 demo accounts in Bangalore, 0 posts",
        "demo_accounts": {
            "business_partners": [
                {"phone": "1111111111", "name": "Krishna Constructions", "city": "Bangalore"},
                {"phone": "2222222222", "name": "Sharma Electricals", "city": "Bangalore"}
            ],
            "associates": [
                {"phone": "3333333333", "name": "Suresh Yadav", "city": "Bangalore"},
                {"phone": "4444444444", "name": "Manoj Singh", "city": "Bangalore"}
            ],
            "customers": [
                {"phone": "5555555555", "name": "Priya Mehta", "city": "Bangalore"}
            ]
        },
        "posts": 0
    }

# Root endpoint
@api_router.get("/")
async def root():
    return {"message": "Milanam API is running"}

# Include the router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
