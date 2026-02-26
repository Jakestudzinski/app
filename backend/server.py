from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import re


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Newsletter Models
class NewsletterSubscription(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    subscribed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = "website"
    is_active: bool = True

class NewsletterSubscribeRequest(BaseModel):
    email: str

class NewsletterResponse(BaseModel):
    success: bool
    message: str

# Order Models
class OrderCustomer(BaseModel):
    email: str
    firstName: str
    lastName: str
    phone: str

class OrderShipping(BaseModel):
    address: str
    apartment: Optional[str] = None
    city: str
    state: str
    zipCode: str

class OrderItem(BaseModel):
    productId: str
    name: str
    dosage: str
    price: float
    quantity: int
    isBulk: bool = False
    bulkQty: int = 1

class CreateOrderRequest(BaseModel):
    customer: OrderCustomer
    shipping: OrderShipping
    items: List[OrderItem]
    subtotal: float
    shipping: float = Field(alias='shipping_cost')
    total: float
    
    class Config:
        populate_by_name = True

class Order(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    orderId: str = Field(default_factory=lambda: f"RPL-{uuid.uuid4().hex[:8].upper()}")
    customer: dict
    shippingAddress: dict
    items: list
    subtotal: float
    shippingCost: float
    total: float
    status: str = "pending"
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    paymentStatus: str = "unpaid"

class StatusCheckCreate(BaseModel):
    client_name: str

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# Newsletter endpoints
@api_router.post("/newsletter/subscribe", response_model=NewsletterResponse)
async def subscribe_newsletter(request: NewsletterSubscribeRequest):
    # Validate email format
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, request.email):
        raise HTTPException(status_code=400, detail="Invalid email address")
    
    email_lower = request.email.lower().strip()
    
    # Check if email already exists
    existing = await db.newsletter_subscribers.find_one({"email": email_lower}, {"_id": 0})
    if existing:
        if existing.get("is_active"):
            return NewsletterResponse(success=True, message="You're already subscribed! Check your email for exclusive deals.")
        else:
            # Reactivate subscription
            await db.newsletter_subscribers.update_one(
                {"email": email_lower},
                {"$set": {"is_active": True, "subscribed_at": datetime.now(timezone.utc).isoformat()}}
            )
            return NewsletterResponse(success=True, message="Welcome back! Your subscription has been reactivated.")
    
    # Create new subscription
    subscription = NewsletterSubscription(email=email_lower)
    doc = subscription.model_dump()
    doc['subscribed_at'] = doc['subscribed_at'].isoformat()
    
    await db.newsletter_subscribers.insert_one(doc)
    
    return NewsletterResponse(success=True, message="Welcome! You'll receive exclusive deals and promotions.")

@api_router.get("/newsletter/subscribers")
async def get_newsletter_subscribers():
    """Admin endpoint to view subscribers"""
    subscribers = await db.newsletter_subscribers.find({"is_active": True}, {"_id": 0}).to_list(10000)
    return {"count": len(subscribers), "subscribers": subscribers}

# Order endpoints
@api_router.post("/orders")
async def create_order(request: dict):
    """Create a new order"""
    try:
        order_id = f"RPL-{uuid.uuid4().hex[:8].upper()}"
        
        order_doc = {
            "id": str(uuid.uuid4()),
            "orderId": order_id,
            "customer": request.get("customer"),
            "shippingAddress": request.get("shipping"),
            "items": request.get("items"),
            "subtotal": request.get("subtotal"),
            "shippingCost": 15,  # Fixed flat rate shipping
            "total": request.get("total"),
            "status": "pending",
            "paymentStatus": "unpaid",
            "createdAt": datetime.now(timezone.utc).isoformat()
        }
        
        await db.orders.insert_one(order_doc)
        
        return {"success": True, "orderId": order_id, "message": "Order created successfully"}
    except Exception as e:
        logging.error(f"Error creating order: {e}")
        raise HTTPException(status_code=500, detail="Failed to create order")

@api_router.get("/orders")
async def get_orders():
    """Admin endpoint to view all orders"""
    orders = await db.orders.find({}, {"_id": 0}).sort("createdAt", -1).to_list(1000)
    return {"count": len(orders), "orders": orders}

@api_router.get("/orders/{order_id}")
async def get_order(order_id: str):
    """Get a specific order by ID"""
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@api_router.patch("/orders/{order_id}/status")
async def update_order_status(order_id: str, status_update: dict):
    """Update order status"""
    result = await db.orders.update_one(
        {"orderId": order_id},
        {"$set": {
            "status": status_update.get("status", "pending"),
            "paymentStatus": status_update.get("paymentStatus", "unpaid")
        }}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"success": True, "message": "Order updated"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()