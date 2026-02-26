from fastapi import FastAPI, APIRouter, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import re
import jwt
import asyncio
from email_service import send_order_confirmation, send_tracking_email, send_contact_email, send_blast_email

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Auth config
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
JWT_SECRET = os.environ.get("JWT_SECRET")

app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- Models ---

class NewsletterSubscribeRequest(BaseModel):
    email: str

class NewsletterResponse(BaseModel):
    success: bool
    message: str

class ContactFormRequest(BaseModel):
    name: str
    email: str
    inquiryType: str
    subject: str
    message: str

class AdminLoginRequest(BaseModel):
    username: str
    password: str

class TrackingRequest(BaseModel):
    trackingNumber: str
    carrier: str = "USPS"

class OrderStatusUpdate(BaseModel):
    status: Optional[str] = None
    paymentStatus: Optional[str] = None

class AdminNoteRequest(BaseModel):
    note: str

class EmailBlastRequest(BaseModel):
    subject: str
    htmlBody: str

class EmailTemplateRequest(BaseModel):
    name: str
    subject: str
    htmlBody: str

class PromoCodeRequest(BaseModel):
    code: str
    discountType: str  # "percentage" or "fixed"
    discountValue: float
    minOrder: float = 0
    maxUses: int = 0  # 0 = unlimited
    expiresAt: Optional[str] = None

class OrderLookupRequest(BaseModel):
    orderId: str
    email: str

# --- Auth helpers ---

def create_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=["HS256"])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# --- Public endpoints ---

@api_router.get("/")
async def root():
    return {"message": "Red Pepper Labs API"}


@api_router.post("/newsletter/subscribe", response_model=NewsletterResponse)
async def subscribe_newsletter(request: NewsletterSubscribeRequest):
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, request.email):
        raise HTTPException(status_code=400, detail="Invalid email address")

    email_lower = request.email.lower().strip()

    existing = await db.newsletter_subscribers.find_one({"email": email_lower}, {"_id": 0})
    if existing:
        if existing.get("is_active"):
            return NewsletterResponse(success=True, message="You're already subscribed! Check your email for exclusive deals.")
        else:
            await db.newsletter_subscribers.update_one(
                {"email": email_lower},
                {"$set": {"is_active": True, "subscribed_at": datetime.now(timezone.utc).isoformat()}}
            )
            return NewsletterResponse(success=True, message="Welcome back! Your subscription has been reactivated.")

    doc = {
        "id": str(uuid.uuid4()),
        "email": email_lower,
        "subscribed_at": datetime.now(timezone.utc).isoformat(),
        "source": "website",
        "is_active": True,
    }
    await db.newsletter_subscribers.insert_one(doc)
    return NewsletterResponse(success=True, message="Welcome! You'll receive exclusive deals and promotions.")


@api_router.post("/contact")
async def submit_contact_form(request: ContactFormRequest):
    # Save to DB
    doc = {
        "id": str(uuid.uuid4()),
        "name": request.name,
        "email": request.email,
        "inquiryType": request.inquiryType,
        "subject": request.subject,
        "message": request.message,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "status": "new",
    }
    await db.contact_messages.insert_one(doc)

    # Send email in background
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, send_contact_email, request.name, request.email, request.inquiryType, request.subject, request.message)

    return {"success": True, "message": "Message sent successfully"}


@api_router.post("/orders")
async def create_order(request: dict):
    try:
        order_id = f"RPL-{uuid.uuid4().hex[:8].upper()}"
        discount = 0
        promo_code = request.get("promoCode")

        if promo_code:
            promo = await db.promo_codes.find_one({"code": promo_code.upper(), "isActive": True}, {"_id": 0})
            if promo:
                # Check expiry
                if promo.get("expiresAt") and promo["expiresAt"] < datetime.now(timezone.utc).isoformat():
                    pass
                # Check max uses
                elif promo.get("maxUses", 0) > 0 and promo.get("usedCount", 0) >= promo["maxUses"]:
                    pass
                else:
                    subtotal = request.get("subtotal", 0)
                    if subtotal >= promo.get("minOrder", 0):
                        if promo["discountType"] == "percentage":
                            discount = subtotal * (promo["discountValue"] / 100)
                        else:
                            discount = min(promo["discountValue"], subtotal)
                        await db.promo_codes.update_one(
                            {"code": promo_code.upper()},
                            {"$inc": {"usedCount": 1}}
                        )

        subtotal = request.get("subtotal", 0)
        total = subtotal + 15 - discount

        order_doc = {
            "id": str(uuid.uuid4()),
            "orderId": order_id,
            "customer": request.get("customer"),
            "shippingAddress": request.get("shipping"),
            "items": request.get("items"),
            "subtotal": subtotal,
            "shippingCost": 15,
            "discount": round(discount, 2),
            "promoCode": promo_code.upper() if promo_code and discount > 0 else None,
            "total": round(total, 2),
            "status": "pending",
            "paymentStatus": "unpaid",
            "trackingNumber": None,
            "carrier": None,
            "notes": [],
            "createdAt": datetime.now(timezone.utc).isoformat(),
        }
        await db.orders.insert_one(order_doc)

        # Send confirmation email in background
        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, send_order_confirmation, order_doc)

        return {"success": True, "orderId": order_id, "discount": round(discount, 2), "total": round(total, 2), "message": "Order created successfully"}
    except Exception as e:
        logger.error(f"Error creating order: {e}")
        raise HTTPException(status_code=500, detail="Failed to create order")


@api_router.get("/orders/{order_id}")
async def get_order(order_id: str):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@api_router.post("/orders/lookup")
async def lookup_order(body: OrderLookupRequest):
    order = await db.orders.find_one(
        {"orderId": body.orderId.upper(), "customer.email": body.email.lower()},
        {"_id": 0}
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found. Please check your order ID and email.")
    # Return limited info for public
    return {
        "orderId": order["orderId"],
        "status": order["status"],
        "paymentStatus": order["paymentStatus"],
        "trackingNumber": order.get("trackingNumber"),
        "carrier": order.get("carrier"),
        "items": [{"name": i["name"], "dosage": i.get("dosage"), "quantity": i.get("quantity", 1)} for i in order.get("items", [])],
        "total": order["total"],
        "createdAt": order["createdAt"],
    }


@api_router.post("/promo-codes/validate")
async def validate_promo_code(body: dict):
    code = body.get("code", "").upper()
    subtotal = body.get("subtotal", 0)

    promo = await db.promo_codes.find_one({"code": code, "isActive": True}, {"_id": 0})
    if not promo:
        raise HTTPException(status_code=404, detail="Invalid promo code")

    if promo.get("expiresAt") and promo["expiresAt"] < datetime.now(timezone.utc).isoformat():
        raise HTTPException(status_code=400, detail="Promo code has expired")

    if promo.get("maxUses", 0) > 0 and promo.get("usedCount", 0) >= promo["maxUses"]:
        raise HTTPException(status_code=400, detail="Promo code usage limit reached")

    if subtotal < promo.get("minOrder", 0):
        raise HTTPException(status_code=400, detail=f"Minimum order ${promo['minOrder']:.2f} required")

    if promo["discountType"] == "percentage":
        discount = subtotal * (promo["discountValue"] / 100)
        label = f"{promo['discountValue']}% off"
    else:
        discount = min(promo["discountValue"], subtotal)
        label = f"${promo['discountValue']:.2f} off"

    return {"valid": True, "discount": round(discount, 2), "label": label, "code": code}


# --- Admin auth ---

@api_router.post("/admin/login")
async def admin_login(request: AdminLoginRequest):
    if request.username == ADMIN_USERNAME and request.password == ADMIN_PASSWORD:
        token = create_token(request.username)
        return {"success": True, "token": token}
    raise HTTPException(status_code=401, detail="Invalid credentials")


@api_router.get("/admin/verify")
async def verify_admin(username: str = Depends(verify_token)):
    return {"success": True, "username": username}


# --- Admin: Orders (with search & filters) ---

@api_router.get("/admin/orders")
async def admin_get_orders(
    username: str = Depends(verify_token),
    search: str = Query(default=""),
    status: str = Query(default=""),
    dateFrom: str = Query(default=""),
    dateTo: str = Query(default=""),
):
    query = {}
    if status:
        query["status"] = status
    if dateFrom:
        query["createdAt"] = query.get("createdAt", {})
        query["createdAt"]["$gte"] = dateFrom
    if dateTo:
        query["createdAt"] = query.get("createdAt", {})
        query["createdAt"]["$lte"] = dateTo + "T23:59:59"

    orders = await db.orders.find(query, {"_id": 0}).sort("createdAt", -1).to_list(1000)

    if search:
        s = search.lower()
        orders = [o for o in orders if
            s in o.get("orderId", "").lower() or
            s in o.get("customer", {}).get("email", "").lower() or
            s in o.get("customer", {}).get("firstName", "").lower() or
            s in o.get("customer", {}).get("lastName", "").lower()
        ]

    return {"count": len(orders), "orders": orders}


@api_router.get("/admin/orders/{order_id}")
async def admin_get_order(order_id: str, username: str = Depends(verify_token)):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@api_router.patch("/admin/orders/{order_id}/status")
async def admin_update_order_status(order_id: str, body: OrderStatusUpdate, username: str = Depends(verify_token)):
    update_fields = {}
    if body.status:
        update_fields["status"] = body.status
    if body.paymentStatus:
        update_fields["paymentStatus"] = body.paymentStatus
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")

    result = await db.orders.update_one({"orderId": order_id}, {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"success": True}


@api_router.post("/admin/orders/{order_id}/tracking")
async def admin_add_tracking(order_id: str, body: TrackingRequest, username: str = Depends(verify_token)):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    await db.orders.update_one(
        {"orderId": order_id},
        {"$set": {
            "trackingNumber": body.trackingNumber,
            "carrier": body.carrier,
            "status": "shipped",
        }}
    )

    # Send tracking email in background
    order["trackingNumber"] = body.trackingNumber
    order["carrier"] = body.carrier
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, send_tracking_email, order, body.trackingNumber, body.carrier)

    return {"success": True, "message": "Tracking added and email sent"}


@api_router.post("/admin/orders/{order_id}/resend-confirmation")
async def admin_resend_confirmation(order_id: str, username: str = Depends(verify_token)):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, send_order_confirmation, order)

    if result:
        return {"success": True, "message": "Confirmation email resent"}
    raise HTTPException(status_code=500, detail="Failed to send email")


@api_router.post("/admin/orders/{order_id}/notes")
async def admin_add_note(order_id: str, body: AdminNoteRequest, username: str = Depends(verify_token)):
    note = {
        "text": body.note,
        "author": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    result = await db.orders.update_one(
        {"orderId": order_id},
        {"$push": {"notes": note}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"success": True}


# --- Admin: Newsletter ---

@api_router.get("/admin/subscribers")
async def admin_get_subscribers(username: str = Depends(verify_token)):
    subscribers = await db.newsletter_subscribers.find({}, {"_id": 0}).sort("subscribed_at", -1).to_list(10000)
    active = [s for s in subscribers if s.get("is_active")]
    return {"total": len(subscribers), "active": len(active), "subscribers": subscribers}


# --- Admin: Contact messages ---

@api_router.get("/admin/messages")
async def admin_get_messages(username: str = Depends(verify_token)):
    messages = await db.contact_messages.find({}, {"_id": 0}).sort("createdAt", -1).to_list(1000)
    return {"count": len(messages), "messages": messages}


# --- Admin: Dashboard stats ---

@api_router.get("/admin/stats")
async def admin_get_stats(username: str = Depends(verify_token)):
    total_orders = await db.orders.count_documents({})
    pending_orders = await db.orders.count_documents({"status": "pending"})
    shipped_orders = await db.orders.count_documents({"status": "shipped"})
    completed_orders = await db.orders.count_documents({"status": "completed"})
    total_subscribers = await db.newsletter_subscribers.count_documents({"is_active": True})
    total_messages = await db.contact_messages.count_documents({"status": "new"})

    # Revenue
    pipeline = [{"$group": {"_id": None, "total": {"$sum": "$total"}}}]
    revenue_result = await db.orders.aggregate(pipeline).to_list(1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0

    return {
        "totalOrders": total_orders,
        "pendingOrders": pending_orders,
        "shippedOrders": shipped_orders,
        "completedOrders": completed_orders,
        "totalSubscribers": total_subscribers,
        "newMessages": total_messages,
        "totalRevenue": total_revenue,
    }


# Include router
app.include_router(api_router)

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
