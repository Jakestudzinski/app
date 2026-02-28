from fastapi import FastAPI, APIRouter, HTTPException, Depends, Query, Request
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
import ssl
import socket
import asyncio
from urllib.parse import urlparse
from email_service import send_order_confirmation, send_tracking_email, send_contact_email, send_blast_email, send_abandoned_cart_email, _send_email
from customer_auth import (
    register_customer, login_customer, get_customer_profile,
    update_customer_profile, get_customer_orders,
    add_customer_address, delete_customer_address, decode_customer_token,
)
from referral_service import (
    create_referral, track_referral_purchase, process_wc_webhook,
    check_and_issue_rewards, send_referral_email,
    send_referral_program_notification, verify_wc_webhook_signature,
)
from woocommerce_service import create_wc_order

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

class CustomerRegisterRequest(BaseModel):
    email: str
    password: str
    firstName: str
    lastName: str

class CustomerLoginRequest(BaseModel):
    email: str
    password: str

class CustomerUpdateRequest(BaseModel):
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    phone: Optional[str] = None

class ReviewSubmitRequest(BaseModel):
    rating: int
    text: str
    productName: Optional[str] = None

class LoyaltyRedeemRequest(BaseModel):
    points: int

class LoyaltySettingsRequest(BaseModel):
    pointsPerDollar: float = 1.0
    redemptionRate: float = 100.0
    minRedemption: int = 100
    enabled: bool = True
    tiers: Optional[List[dict]] = None

class LoyaltyAdjustRequest(BaseModel):
    email: str
    points: int
    note: str = ""

class SocialReferralClaimRequest(BaseModel):
    platform: str  # "tiktok" or "twitter"
    postUrl: str
    referralCode: Optional[str] = None

class GenerateWinnerCodeRequest(BaseModel):
    email: str
    contestCycleId: str

class BanIPRequest(BaseModel):
    ip_address: str
    reason: str = ""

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


def verify_customer_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        return decode_customer_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# --- Public endpoints ---

FREE_SHIPPING_THRESHOLD = 200

@api_router.post("/track-visit")
async def track_visit(req: Request):
    """Track unique visitors by IP."""
    ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if ip and "," in ip:
        ip = ip.split(",")[0].strip()
    now = datetime.now(timezone.utc)
    await db.visitor_logs.update_one(
        {"ip": ip, "date": now.strftime("%Y-%m-%d")},
        {"$set": {"ip": ip, "date": now.strftime("%Y-%m-%d"), "lastVisit": now.isoformat()}, "$inc": {"hits": 1}},
        upsert=True,
    )
    return {"ok": True}


@api_router.get("/admin/visitors")
async def admin_get_visitors(username: str = Depends(verify_token)):
    """Visitor analytics: total unique, today, this week, this month, with comparisons."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    yesterday = (now - timedelta(days=1)).strftime("%Y-%m-%d")

    # Current week (Mon-Sun)
    week_start = (now - timedelta(days=now.weekday())).strftime("%Y-%m-%d")
    prev_week_start = (now - timedelta(days=now.weekday() + 7)).strftime("%Y-%m-%d")
    prev_week_end = (now - timedelta(days=now.weekday() + 1)).strftime("%Y-%m-%d")

    # Current month
    month_start = now.strftime("%Y-%m-01")
    prev_month_end = (now.replace(day=1) - timedelta(days=1))
    prev_month_start = prev_month_end.strftime("%Y-%m-01")
    prev_month_end_str = prev_month_end.strftime("%Y-%m-%d")

    async def count_unique(date_filter):
        pipeline = [{"$match": date_filter}, {"$group": {"_id": "$ip"}}, {"$count": "total"}]
        result = await db.visitor_logs.aggregate(pipeline).to_list(1)
        return result[0]["total"] if result else 0

    async def count_hits(date_filter):
        pipeline = [{"$match": date_filter}, {"$group": {"_id": None, "total": {"$sum": "$hits"}}}]
        result = await db.visitor_logs.aggregate(pipeline).to_list(1)
        return result[0]["total"] if result else 0

    total_unique = await count_unique({})
    total_hits = await count_hits({})
    today_count = await count_unique({"date": today})
    today_hits = await count_hits({"date": today})
    yesterday_count = await count_unique({"date": yesterday})
    yesterday_hits = await count_hits({"date": yesterday})
    week_count = await count_unique({"date": {"$gte": week_start}})
    week_hits = await count_hits({"date": {"$gte": week_start}})
    prev_week_count = await count_unique({"date": {"$gte": prev_week_start, "$lte": prev_week_end}})
    prev_week_hits = await count_hits({"date": {"$gte": prev_week_start, "$lte": prev_week_end}})
    month_count = await count_unique({"date": {"$gte": month_start}})
    month_hits = await count_hits({"date": {"$gte": month_start}})
    prev_month_count = await count_unique({"date": {"$gte": prev_month_start, "$lte": prev_month_end_str}})
    prev_month_hits = await count_hits({"date": {"$gte": prev_month_start, "$lte": prev_month_end_str}})

    return {
        "totalUnique": total_unique, "totalHits": total_hits,
        "today": today_count, "todayHits": today_hits,
        "yesterday": yesterday_count, "yesterdayHits": yesterday_hits,
        "thisWeek": week_count, "thisWeekHits": week_hits,
        "prevWeek": prev_week_count, "prevWeekHits": prev_week_hits,
        "thisMonth": month_count, "thisMonthHits": month_hits,
        "prevMonth": prev_month_count, "prevMonthHits": prev_month_hits,
    }


@api_router.get("/admin/visitor-log")
async def admin_get_visitor_log(username: str = Depends(verify_token)):
    """Detailed visitor log grouped by date."""
    pipeline = [
        {"$group": {"_id": "$date", "uniqueIPs": {"$addToSet": "$ip"}, "totalHits": {"$sum": "$hits"}}},
        {"$project": {"_id": 0, "date": "$_id", "uniqueVisitors": {"$size": "$uniqueIPs"}, "totalHits": 1}},
        {"$sort": {"date": -1}},
        {"$limit": 60},
    ]
    log = await db.visitor_logs.aggregate(pipeline).to_list(60)
    return {"log": log}


@api_router.get("/")
async def root():
    return {"message": "Red Pepper Labs API"}


@api_router.get("/debug/wc-config")
async def debug_wc_config():
    db_config = await db.app_settings.find_one({"key": "wc_config"}, {"_id": 0})
    return {
        "env_url": os.environ.get("WC_STORE_URL", "NOT_SET")[:30],
        "env_key_set": bool(os.environ.get("WC_CONSUMER_KEY")),
        "db_config_set": bool(db_config),
    }


@api_router.post("/admin/wc-config")
async def admin_set_wc_config(body: dict, username: str = Depends(verify_token)):
    config = {
        "url": body.get("url", ""),
        "key": body.get("key", ""),
        "secret": body.get("secret", ""),
    }
    await db.app_settings.update_one(
        {"key": "wc_config"},
        {"$set": {"config": config, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True}


# --- Product Stock Management ---

@api_router.get("/stock")
async def get_stock_status():
    items = await db.product_stock.find({}, {"_id": 0}).to_list(100)
    result = {}
    for item in items:
        entry = {"inStock": item["inStock"], "lowStock": item.get("lowStock", False)}
        if item.get("restockDate"):
            entry["restockDate"] = item["restockDate"]
        result[item["productId"]] = entry
    return result


@api_router.get("/pricing")
async def get_pricing():
    """Public endpoint to get all pricing overrides."""
    items = await db.product_pricing.find({}, {"_id": 0}).to_list(200)
    return {item["productId"]: item for item in items}


@api_router.get("/admin/stock")
async def admin_get_stock(username: str = Depends(verify_token)):
    items = await db.product_stock.find({}, {"_id": 0}).to_list(100)
    stock = {}
    low_stock = {}
    quantities = {}
    restock_dates = {}
    for item in items:
        pid = item["productId"]
        stock[pid] = item["inStock"]
        low_stock[pid] = item.get("lowStock", False)
        if "quantity" in item:
            quantities[pid] = item["quantity"]
        if item.get("restockDate"):
            restock_dates[pid] = item["restockDate"]
    return {"stock": stock, "lowStock": low_stock, "quantities": quantities, "restockDates": restock_dates}


@api_router.get("/admin/pricing")
async def admin_get_pricing(username: str = Depends(verify_token)):
    items = await db.product_pricing.find({}, {"_id": 0}).to_list(200)
    return {"pricing": {item["productId"]: item for item in items}}


@api_router.post("/admin/pricing/{product_id}")
async def admin_update_pricing(product_id: str, body: dict, username: str = Depends(verify_token)):
    update = {
        "productId": product_id,
        "singlePrice": body.get("singlePrice"),
        "bulkPrice": body.get("bulkPrice"),
        "onSale": body.get("onSale", False),
        "displayName": body.get("displayName"),
        "trialDataUrl": body.get("trialDataUrl"),
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "updatedBy": username,
    }
    await db.product_pricing.update_one(
        {"productId": product_id},
        {"$set": update},
        upsert=True,
    )
    return {"success": True, "productId": product_id}


@api_router.post("/admin/stock/{product_id}")
async def admin_toggle_stock(product_id: str, body: dict, username: str = Depends(verify_token)):
    in_stock = body.get("inStock", True)
    low_stock = body.get("lowStock", False)
    update_fields = {
        "inStock": in_stock,
        "lowStock": low_stock,
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }
    if "quantity" in body:
        update_fields["quantity"] = body["quantity"]
    if "restockDate" in body:
        update_fields["restockDate"] = body["restockDate"]
    elif not in_stock and "restockDate" not in body:
        pass  # keep existing restockDate
    await db.product_stock.update_one(
        {"productId": product_id},
        {"$set": update_fields},
        upsert=True,
    )
    return {"success": True, "productId": product_id, "inStock": in_stock, "lowStock": low_stock}


@api_router.get("/admin/inventory/projections")
async def admin_inventory_projections(username: str = Depends(verify_token)):
    """Calculate projected days of supply for each product based on recent sales."""
    now = datetime.now(timezone.utc)
    thirty_days_ago = (now - timedelta(days=30)).isoformat()

    # Get all orders from last 30 days
    orders = await db.orders.find(
        {"createdAt": {"$gte": thirty_days_ago}},
        {"_id": 0, "items": 1, "createdAt": 1}
    ).to_list(1000)

    # Count units sold per product
    sales = {}
    for order in orders:
        for item in (order.get("items") or []):
            pid = item.get("id") or item.get("productId", "")
            qty = item.get("quantity", 1)
            if item.get("isBulk"):
                qty = item.get("bulkQuantity", qty)
            sales[pid] = sales.get(pid, 0) + qty

    # Get current stock quantities
    stock_items = await db.product_stock.find({}, {"_id": 0}).to_list(200)
    stock_map = {item["productId"]: item for item in stock_items}

    projections = {}
    for pid, item in stock_map.items():
        qty = item.get("quantity", 0)
        sold_30d = sales.get(pid, 0)
        avg_daily = sold_30d / 30 if sold_30d > 0 else 0
        days_supply = round(qty / avg_daily, 1) if avg_daily > 0 else None
        projections[pid] = {
            "quantity": qty,
            "sold30d": sold_30d,
            "avgDaily": round(avg_daily, 2),
            "daysOfSupply": days_supply,
            "needsReorder": days_supply is not None and days_supply < 14,
        }

    return {"projections": projections}


@api_router.post("/admin/inventory/{product_id}")
async def admin_update_inventory(product_id: str, body: dict, username: str = Depends(verify_token)):
    """Update inventory quantity for a product."""
    quantity = body.get("quantity", 0)
    await db.product_stock.update_one(
        {"productId": product_id},
        {"$set": {"quantity": quantity, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "productId": product_id, "quantity": quantity}


# --- Custom Products CRUD ---

@api_router.get("/admin/products")
async def admin_get_products(username: str = Depends(verify_token)):
    products = await db.custom_products.find({}, {"_id": 0}).to_list(200)
    return {"products": products}


@api_router.post("/admin/products")
async def admin_create_product(body: dict, username: str = Depends(verify_token)):
    product_id = body.get("id") or f"custom-{uuid.uuid4().hex[:8]}"
    product = {
        "id": product_id,
        "name": body.get("name", ""),
        "dosage": body.get("dosage", ""),
        "category": body.get("category", "Peptide"),
        "singlePrice": body.get("singlePrice"),
        "bulkPrice": body.get("bulkPrice"),
        "bulkQty": body.get("bulkQty", 10),
        "description": body.get("description", ""),
        "form": body.get("form", "Lyophilized"),
        "imageUrl": body.get("imageUrl", ""),
        "purchaseType": body.get("purchaseType", "individual"),
        "woocommerceSlug": body.get("woocommerceSlug"),
        "trialDataUrl": body.get("trialDataUrl"),
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "createdBy": username,
        "isCustom": True,
    }
    await db.custom_products.insert_one(product)
    return {"success": True, "product": {k: v for k, v in product.items() if k != "_id"}}


@api_router.put("/admin/products/{product_id}")
async def admin_update_product(product_id: str, body: dict, username: str = Depends(verify_token)):
    body.pop("_id", None)
    body.pop("id", None)
    body["updatedAt"] = datetime.now(timezone.utc).isoformat()
    body["updatedBy"] = username
    result = await db.custom_products.update_one(
        {"id": product_id},
        {"$set": body},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"success": True, "productId": product_id}


@api_router.delete("/admin/products/{product_id}")
async def admin_delete_product(product_id: str, username: str = Depends(verify_token)):
    result = await db.custom_products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"success": True, "productId": product_id}


@api_router.get("/products/custom")
async def get_custom_products():
    """Public endpoint to get custom products added by admin."""
    products = await db.custom_products.find({}, {"_id": 0}).to_list(200)
    return {"products": products}
@api_router.post("/newsletter/subscribe", response_model=NewsletterResponse)
async def subscribe_newsletter(request: NewsletterSubscribeRequest, req: Request):
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, request.email):
        raise HTTPException(status_code=400, detail="Invalid email address")

    email_lower = request.email.lower().strip()

    # Get client IP for outlier detection
    client_ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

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

    # Check for same IP outlier (multiple signups from same IP)
    same_ip_count = await db.newsletter_subscribers.count_documents({"ip_address": client_ip})
    is_flagged = same_ip_count >= 3

    doc = {
        "id": str(uuid.uuid4()),
        "email": email_lower,
        "subscribed_at": datetime.now(timezone.utc).isoformat(),
        "source": "website",
        "is_active": True,
        "ip_address": client_ip,
        "flagged": is_flagged,
    }
    await db.newsletter_subscribers.insert_one(doc)

    # Auto-award 300 loyalty points if email matches a customer
    customer = await db.customers.find_one({"email": email_lower})
    bonus_msg = ""
    if customer:
        await db.customers.update_one(
            {"email": email_lower},
            {"$inc": {"loyaltyPoints": 300, "lifetimePoints": 300}}
        )
        bonus_msg = " Plus, 300 reward points have been added to your account!"

    return NewsletterResponse(success=True, message=f"Welcome! You'll receive exclusive deals and promotions.{bonus_msg}")


@api_router.post("/contact")
async def submit_contact_form(request: ContactFormRequest, req: Request):
    # Get client IP
    client_ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    # Check if IP is banned
    banned = await db.banned_ips.find_one({"ip_address": client_ip})
    if banned:
        raise HTTPException(status_code=403, detail="Your IP has been blocked from sending messages.")

    # Save to DB
    doc = {
        "id": str(uuid.uuid4()),
        "name": request.name,
        "email": request.email,
        "inquiryType": request.inquiryType,
        "subject": request.subject,
        "message": request.message,
        "ip_address": client_ip,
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
        customer_email = request.get("customer", {}).get("email", "").lower().strip()

        # SERVER-SIDE PRICE RESOLUTION: Always use the authoritative price from the DB
        # This ensures sale prices, price-matched prices, and base prices are always correct
        raw_items = request.get("items", [])
        resolved_items = []
        all_pricing = {p["productId"]: p async for p in db.product_pricing.find({}, {"_id": 0})}
        corrected_subtotal = 0

        for item in raw_items:
            pid = item.get("productId", item.get("id", ""))
            qty = item.get("quantity", 1)
            is_bulk = item.get("isBulk", False)
            bulk_qty = item.get("bulkQty", 10)

            # Check for an active price match for this customer+product
            price_match = None
            if customer_email:
                price_match = await db.customer_price_matches.find_one(
                    {"email": customer_email, "productId": pid, "expiresAt": {"$gte": datetime.now(timezone.utc).isoformat()}},
                    {"_id": 0}
                )

            # Determine the correct price (priority: price match > admin sale price > frontend price)
            override = all_pricing.get(pid)
            if price_match and price_match.get("matchedPrice"):
                resolved_price = price_match["matchedPrice"]
            elif override:
                if is_bulk and override.get("bulkPrice") is not None:
                    resolved_price = override["bulkPrice"] * (bulk_qty / 10)
                elif not is_bulk and override.get("singlePrice") is not None:
                    resolved_price = override["singlePrice"]
                else:
                    resolved_price = item.get("price", 0)
            else:
                resolved_price = item.get("price", 0)

            resolved_item = {**item, "price": round(resolved_price, 2)}
            resolved_items.append(resolved_item)
            corrected_subtotal += round(resolved_price * qty, 2)

        subtotal = round(corrected_subtotal, 2)

        # Calculate promo discount against the server-resolved subtotal
        discount = 0
        promo_code = request.get("promoCode")
        if promo_code:
            promo = await db.promo_codes.find_one({"code": promo_code.upper(), "isActive": True}, {"_id": 0})
            if promo:
                if promo.get("expiresAt") and promo["expiresAt"] < datetime.now(timezone.utc).isoformat():
                    pass
                elif promo.get("maxUses", 0) > 0 and promo.get("usedCount", 0) >= promo["maxUses"]:
                    pass
                else:
                    if subtotal >= promo.get("minOrder", 0):
                        if promo["discountType"] == "percentage":
                            discount = subtotal * (promo["discountValue"] / 100)
                        else:
                            discount = min(promo["discountValue"], subtotal)
                        await db.promo_codes.update_one(
                            {"code": promo_code.upper()},
                            {"$inc": {"usedCount": 1}}
                        )

        shipping_cost = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else 15
        total = subtotal + shipping_cost - discount

        # Handle loyalty points redemption
        loyalty_discount = 0
        loyalty_points_used = request.get("loyaltyPointsUsed", 0)
        if loyalty_points_used > 0 and customer_email:
            customer = await db.customers.find_one({"email": customer_email}, {"_id": 0})
            if customer and customer.get("loyaltyPoints", 0) >= loyalty_points_used:
                config = await get_loyalty_settings()
                if config.get("enabled", True):
                    rate = config.get("redemptionRate", 100.0)
                    loyalty_discount = round(loyalty_points_used / rate, 2)
                    total = max(0, total - loyalty_discount)
                    # Deduct points
                    await db.customers.update_one(
                        {"email": customer_email},
                        {"$inc": {"loyaltyPoints": -loyalty_points_used}}
                    )
                    # Log transaction
                    tx = {
                        "id": str(uuid.uuid4()),
                        "email": customer_email,
                        "type": "redeem",
                        "points": -loyalty_points_used,
                        "orderId": order_id,
                        "note": f"Redeemed on order {order_id}",
                        "createdAt": datetime.now(timezone.utc).isoformat(),
                    }
                    await db.loyalty_transactions.insert_one(tx)

        order_doc = {
            "id": str(uuid.uuid4()),
            "orderId": order_id,
            "customer": request.get("customer"),
            "shippingAddress": request.get("shippingAddress") or request.get("shipping") or {},
            "items": resolved_items,
            "subtotal": subtotal,
            "shippingCost": 0 if subtotal >= FREE_SHIPPING_THRESHOLD else 15,
            "discount": round(discount, 2),
            "promoCode": promo_code.upper() if promo_code and discount > 0 else None,
            "referralUsed": request.get("referralCode"),
            "loyaltyPointsUsed": loyalty_points_used if loyalty_discount > 0 else 0,
            "loyaltyDiscount": loyalty_discount,
            "total": round(total, 2),
            "status": "pending",
            "paymentStatus": "unpaid",
            "trackingNumber": None,
            "carrier": None,
            "notes": [],
            "createdAt": datetime.now(timezone.utc).isoformat(),
        }
        await db.orders.insert_one(order_doc)

        # Track partner commission if promo code belongs to a partner
        if promo_code:
            partner = await db.partners.find_one({"promoCode": promo_code.upper(), "isActive": True}, {"_id": 0})
            if partner:
                # Commissionable = what customer pays + value of reward points used
                # (reward points shouldn't be deducted from commission base)
                commissionable_amount = round(total + loyalty_discount, 2)
                commission_rate = partner.get("commissionRate", 0.20)
                commission_earned = round(commissionable_amount * commission_rate, 2)
                await db.partner_commissions.insert_one({
                    "partnerId": partner["partnerId"],
                    "orderId": order_id,
                    "customerEmail": customer_email,
                    "orderTotal": round(total, 2),
                    "loyaltyPointsValue": loyalty_discount,
                    "commissionableAmount": commissionable_amount,
                    "commissionRate": commission_rate,
                    "commissionEarned": commission_earned,
                    "createdAt": datetime.now(timezone.utc).isoformat(),
                })
                await db.orders.update_one({"orderId": order_id}, {"$set": {"partnerId": partner["partnerId"], "partnerCommission": commission_earned}})

        # Create WooCommerce order and get payment URL
        wc_settings = await db.app_settings.find_one({"key": "wc_config"}, {"_id": 0})
        wc_db_config = wc_settings.get("config") if wc_settings else None
        wc_result = await asyncio.get_event_loop().run_in_executor(None, create_wc_order, order_doc, wc_db_config)
        payment_url = None
        if wc_result:
            payment_url = wc_result.get("payment_url")
            wc_order_id = wc_result.get("wc_order_id")
            await db.orders.update_one(
                {"orderId": order_id},
                {"$set": {"wcOrderId": wc_order_id, "paymentUrl": payment_url}}
            )
        else:
            logger.error(f"WooCommerce order creation failed for {order_id} - total: {round(total, 2)}, discount: {round(discount, 2)}, loyaltyDiscount: {loyalty_discount}")
            await db.orders.update_one(
                {"orderId": order_id},
                {"$set": {"wcError": "WooCommerce order creation failed"}}
            )

        # Note: Confirmation email is now sent when payment is processed via WooCommerce webhook
        # (Previously sent here before payment)

        # Track referral purchase if referral code was used
        ref_code = request.get("referralCode")
        if ref_code:
            await track_referral_purchase(db, ref_code, customer_email, order_id)

        # Generate referral link for this customer
        referral = await create_referral(db, customer_email, order_id)
        referral_code = referral.get("referralCode") if referral else None
        if referral_code:
            site_url = os.environ.get("REACT_APP_BACKEND_URL", "https://redpep.shop")
            loop.run_in_executor(None, send_referral_email, customer_email, referral_code, site_url)

        # Award loyalty points
        points_earned = 0
        if customer_email:
            points_earned = await award_loyalty_points(customer_email, order_id, total)

        return {
            "success": True,
            "orderId": order_id,
            "items": [{k: v for k, v in item.items() if k != "_id"} for item in resolved_items],
            "subtotal": subtotal,
            "discount": round(discount, 2),
            "total": round(total, 2),
            "referralCode": referral_code,
            "paymentUrl": payment_url,
            "pointsEarned": points_earned,
            "message": "Order created successfully",
        }
    except Exception as e:
        logger.error(f"Error creating order: {e}")
        raise HTTPException(status_code=500, detail="Failed to create order")


@api_router.post("/orders/{order_id}/retry-payment")
async def retry_payment(order_id: str):
    """Retry WooCommerce order creation if initial attempt failed."""
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.get("paymentUrl"):
        return {"success": True, "paymentUrl": order["paymentUrl"]}

    wc_settings = await db.app_settings.find_one({"key": "wc_config"}, {"_id": 0})
    wc_db_config = wc_settings.get("config") if wc_settings else None
    wc_result = await asyncio.get_event_loop().run_in_executor(None, create_wc_order, order, wc_db_config)
    if wc_result:
        payment_url = wc_result.get("payment_url")
        wc_order_id = wc_result.get("wc_order_id")
        await db.orders.update_one(
            {"orderId": order_id},
            {"$set": {"wcOrderId": wc_order_id, "paymentUrl": payment_url}, "$unset": {"wcError": ""}}
        )
        return {"success": True, "paymentUrl": payment_url}
    raise HTTPException(status_code=502, detail="Could not connect to payment processor. Please try again or contact support.")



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


@api_router.delete("/admin/messages/{msg_id}")
async def admin_delete_message(msg_id: str, username: str = Depends(verify_token)):
    result = await db.contact_messages.delete_one({"id": msg_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"success": True}


@api_router.get("/admin/banned-ips")
async def admin_get_banned_ips(username: str = Depends(verify_token)):
    ips = await db.banned_ips.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    return {"bannedIps": ips}


@api_router.post("/admin/ban-ip")
async def admin_ban_ip(body: BanIPRequest, username: str = Depends(verify_token)):
    existing = await db.banned_ips.find_one({"ip_address": body.ip_address})
    if existing:
        raise HTTPException(status_code=400, detail="IP already banned")
    doc = {
        "id": str(uuid.uuid4()),
        "ip_address": body.ip_address,
        "reason": body.reason,
        "bannedBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.banned_ips.insert_one(doc)
    return {"success": True}


@api_router.delete("/admin/banned-ips/{ban_id}")
async def admin_unban_ip(ban_id: str, username: str = Depends(verify_token)):
    result = await db.banned_ips.delete_one({"id": ban_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ban record not found")
    return {"success": True}


# --- Admin: Dashboard stats ---

@api_router.get("/admin/stats")
async def admin_get_stats(username: str = Depends(verify_token)):
    total_orders = await db.orders.count_documents({})
    pending_orders = await db.orders.count_documents({"status": "pending"})
    shipped_orders = await db.orders.count_documents({"status": "shipped"})
    completed_orders = await db.orders.count_documents({"status": "completed"})
    total_subscribers = await db.newsletter_subscribers.count_documents({"is_active": True})
    total_messages = await db.contact_messages.count_documents({"status": "new"})
    abandoned_carts = await db.abandoned_carts.count_documents({"status": "abandoned"})

    # Revenue - Total (only count paid orders)
    pipeline = [{"$match": {"paymentStatus": "paid"}}, {"$group": {"_id": None, "total": {"$sum": "$total"}}}]
    revenue_result = await db.orders.aggregate(pipeline).to_list(1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0

    # Revenue - Time-based breakdowns
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    week_start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()
    year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()

    async def revenue_since(since):
        p = [{"$match": {"createdAt": {"$gte": since}, "paymentStatus": "paid"}}, {"$group": {"_id": None, "total": {"$sum": "$total"}}}]
        r = await db.orders.aggregate(p).to_list(1)
        return r[0]["total"] if r else 0

    rev_day = await revenue_since(today_start)
    rev_week = await revenue_since(week_start)
    rev_month = await revenue_since(month_start)
    rev_ytd = await revenue_since(year_start)

    # Loyalty stats
    total_loyalty_customers = await db.customers.count_documents({"loyaltyPoints": {"$gt": 0}})
    loyalty_pipeline = [{"$match": {"loyaltyPoints": {"$gt": 0}}}, {"$group": {"_id": None, "total": {"$sum": "$loyaltyPoints"}}}]
    loyalty_result = await db.customers.aggregate(loyalty_pipeline).to_list(1)
    total_loyalty_points = loyalty_result[0]["total"] if loyalty_result else 0

    # Price match count
    price_match_count = await db.price_match_log.count_documents({})

    return {
        "totalOrders": total_orders,
        "pendingOrders": pending_orders,
        "shippedOrders": shipped_orders,
        "completedOrders": completed_orders,
        "totalSubscribers": total_subscribers,
        "newMessages": total_messages,
        "abandonedCarts": abandoned_carts,
        "totalRevenue": total_revenue,
        "revenueDay": rev_day,
        "revenueWeek": rev_week,
        "revenueMonth": rev_month,
        "revenueYTD": rev_ytd,
        "loyaltyCustomers": total_loyalty_customers,
        "totalLoyaltyPoints": total_loyalty_points,
        "priceMatchCount": price_match_count,
    }


# --- Admin: Analytics ---

@api_router.get("/admin/analytics")
async def admin_get_analytics(username: str = Depends(verify_token)):
    # Top selling single vials (isBulk = false or not set) - only paid orders
    single_pipeline = [
        {"$match": {"paymentStatus": "paid"}},
        {"$unwind": "$items"},
        {"$match": {"$or": [{"items.isBulk": False}, {"items.isBulk": {"$exists": False}}]}},
        {"$group": {"_id": "$items.name", "totalQty": {"$sum": "$items.quantity"}, "totalRevenue": {"$sum": "$items.price"}}},
        {"$sort": {"totalQty": -1}},
        {"$limit": 5},
    ]
    top_single = await db.orders.aggregate(single_pipeline).to_list(5)
    top_single = [{"name": p["_id"], "totalQty": p["totalQty"], "totalRevenue": p["totalRevenue"]} for p in top_single]

    # Top selling bulk products - only paid orders
    bulk_pipeline = [
        {"$match": {"paymentStatus": "paid"}},
        {"$unwind": "$items"},
        {"$match": {"items.isBulk": True}},
        {"$group": {"_id": "$items.name", "totalQty": {"$sum": "$items.quantity"}, "totalRevenue": {"$sum": "$items.price"}}},
        {"$sort": {"totalQty": -1}},
        {"$limit": 5},
    ]
    top_bulk = await db.orders.aggregate(bulk_pipeline).to_list(5)
    top_bulk = [{"name": p["_id"], "totalQty": p["totalQty"], "totalRevenue": p["totalRevenue"]} for p in top_bulk]

    # Orders by day (last 30 days) - revenue only from paid orders
    thirty_days_ago = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    day_pipeline = [
        {"$match": {"createdAt": {"$gte": thirty_days_ago}, "paymentStatus": "paid"}},
        {"$group": {
            "_id": {"$substr": ["$createdAt", 0, 10]},
            "count": {"$sum": 1},
            "revenue": {"$sum": "$total"},
        }},
        {"$sort": {"_id": 1}},
    ]
    daily_stats = await db.orders.aggregate(day_pipeline).to_list(30)
    daily_stats = [{"date": d["_id"], "count": d["count"], "revenue": d["revenue"]} for d in daily_stats]

    # Status breakdown
    status_pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}},
    ]
    status_counts = await db.orders.aggregate(status_pipeline).to_list(10)
    status_counts = {s["_id"]: s["count"] for s in status_counts}

    return {
        "topSingleProducts": top_single,
        "topBulkProducts": top_bulk,
        "dailyStats": daily_stats,
        "statusBreakdown": status_counts,
    }


# --- Admin: Email blast ---

@api_router.post("/admin/email-blast")
async def admin_send_blast(body: EmailBlastRequest, username: str = Depends(verify_token)):
    subscribers = await db.newsletter_subscribers.find({"is_active": True}, {"_id": 0}).to_list(10000)
    emails = [s["email"] for s in subscribers]

    if not emails:
        raise HTTPException(status_code=400, detail="No active subscribers")

    # Save blast record
    blast_doc = {
        "id": str(uuid.uuid4()),
        "subject": body.subject,
        "recipientCount": len(emails),
        "sentBy": username,
        "sentAt": datetime.now(timezone.utc).isoformat(),
        "status": "sending",
    }
    await db.email_blasts.insert_one(blast_doc)

    # Send in background
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _send_blast_background, emails, body.subject, body.htmlBody, blast_doc["id"])

    return {"success": True, "recipientCount": len(emails), "message": f"Sending to {len(emails)} subscribers"}


def _send_blast_background(emails, subject, html_body, blast_id):
    sent = 0
    for email in emails:
        if send_blast_email(email, subject, html_body):
            sent += 1
    # Update blast record (sync)
    import pymongo
    sync_client = pymongo.MongoClient(os.environ['MONGO_URL'])
    sync_db = sync_client[os.environ['DB_NAME']]
    sync_db.email_blasts.update_one({"id": blast_id}, {"$set": {"status": "sent", "sentCount": sent}})
    sync_client.close()


@api_router.get("/admin/email-blasts")
async def admin_get_blasts(username: str = Depends(verify_token)):
    blasts = await db.email_blasts.find({}, {"_id": 0}).sort("sentAt", -1).to_list(100)
    return {"blasts": blasts}


# --- Admin: Email templates ---

@api_router.get("/admin/email-templates")
async def admin_get_templates(username: str = Depends(verify_token)):
    templates = await db.email_templates.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    return {"templates": templates}


@api_router.post("/admin/email-templates")
async def admin_save_template(body: EmailTemplateRequest, username: str = Depends(verify_token)):
    doc = {
        "id": str(uuid.uuid4()),
        "name": body.name,
        "subject": body.subject,
        "htmlBody": body.htmlBody,
        "createdBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.email_templates.insert_one(doc)
    return {"success": True, "id": doc["id"]}


@api_router.delete("/admin/email-templates/{template_id}")
async def admin_delete_template(template_id: str, username: str = Depends(verify_token)):
    result = await db.email_templates.delete_one({"id": template_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Template not found")
    return {"success": True}


# --- Admin: Promo codes ---

@api_router.get("/admin/promo-codes")
async def admin_get_promo_codes(username: str = Depends(verify_token)):
    codes = await db.promo_codes.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    # Calculate sales stats per promo code (only paid orders)
    for code in codes:
        orders = await db.orders.find(
            {"promoCode": code["code"], "paymentStatus": "paid"},
            {"_id": 0, "total": 1, "discount": 1, "orderId": 1}
        ).to_list(10000)
        code["salesCount"] = len(orders)
        code["totalRevenue"] = round(sum(o.get("total", 0) for o in orders), 2)
        code["totalDiscountGiven"] = round(sum(o.get("discount", 0) for o in orders), 2)
    return {"codes": codes}


@api_router.post("/admin/promo-codes")
async def admin_create_promo_code(body: PromoCodeRequest, username: str = Depends(verify_token)):
    existing = await db.promo_codes.find_one({"code": body.code.upper()})
    if existing:
        raise HTTPException(status_code=400, detail="Promo code already exists")

    doc = {
        "id": str(uuid.uuid4()),
        "code": body.code.upper(),
        "discountType": body.discountType,
        "discountValue": body.discountValue,
        "minOrder": body.minOrder,
        "maxUses": body.maxUses,
        "usedCount": 0,
        "isActive": True,
        "expiresAt": body.expiresAt,
        "createdBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.promo_codes.insert_one(doc)
    return {"success": True, "id": doc["id"]}


@api_router.delete("/admin/promo-codes/{code_id}")
async def admin_delete_promo_code(code_id: str, username: str = Depends(verify_token)):
    result = await db.promo_codes.update_one({"id": code_id}, {"$set": {"isActive": False}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Promo code not found")
    return {"success": True}


# --- Abandoned Cart ---

@api_router.post("/cart/abandon")
async def save_abandoned_cart(body: dict):
    email = body.get("email", "").lower().strip()
    items = body.get("items", [])
    if not email or not items:
        raise HTTPException(status_code=400, detail="Email and items required")

    # Upsert by email — update if exists, create if not
    doc = {
        "email": email,
        "items": items,
        "subtotal": body.get("subtotal", 0),
        "status": "abandoned",
        "reminderSent": False,
        "reminderCount": 0,
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }
    existing = await db.abandoned_carts.find_one({"email": email, "status": "abandoned"})
    if existing:
        await db.abandoned_carts.update_one(
            {"email": email, "status": "abandoned"},
            {"$set": {"items": items, "subtotal": doc["subtotal"], "updatedAt": doc["updatedAt"]}}
        )
    else:
        doc["id"] = str(uuid.uuid4())
        doc["createdAt"] = doc["updatedAt"]
        await db.abandoned_carts.insert_one(doc)

    return {"success": True}


@api_router.post("/cart/convert")
async def convert_abandoned_cart(body: dict):
    email = body.get("email", "").lower().strip()
    if not email:
        return {"success": True}
    await db.abandoned_carts.update_many(
        {"email": email, "status": "abandoned"},
        {"$set": {"status": "converted", "convertedAt": datetime.now(timezone.utc).isoformat()}}
    )
    return {"success": True}


# --- Admin: Abandoned Carts ---

@api_router.get("/admin/abandoned-carts")
async def admin_get_abandoned_carts(username: str = Depends(verify_token)):
    carts = await db.abandoned_carts.find(
        {"status": "abandoned"},
        {"_id": 0}
    ).sort("updatedAt", -1).to_list(500)
    total_value = sum(c.get("subtotal", 0) for c in carts)
    return {"count": len(carts), "totalValue": round(total_value, 2), "carts": carts}


@api_router.post("/admin/abandoned-carts/{cart_id}/send-reminder")
async def admin_send_cart_reminder(cart_id: str, username: str = Depends(verify_token)):
    cart = await db.abandoned_carts.find_one({"id": cart_id, "status": "abandoned"}, {"_id": 0})
    if not cart:
        raise HTTPException(status_code=404, detail="Abandoned cart not found")

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, send_abandoned_cart_email, cart)

    if result:
        await db.abandoned_carts.update_one(
            {"id": cart_id},
            {"$set": {"reminderSent": True, "lastReminderAt": datetime.now(timezone.utc).isoformat()},
             "$inc": {"reminderCount": 1}}
        )
        return {"success": True, "message": "Reminder sent"}
    raise HTTPException(status_code=500, detail="Failed to send reminder")


@api_router.post("/admin/abandoned-carts/send-all-reminders")
async def admin_send_all_reminders(username: str = Depends(verify_token)):
    # Send to all abandoned carts older than 1 hour that haven't received a reminder in the last 24 hours
    one_hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    one_day_ago = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    carts = await db.abandoned_carts.find({
        "status": "abandoned",
        "updatedAt": {"$lte": one_hour_ago},
        "$or": [
            {"lastReminderAt": {"$exists": False}},
            {"lastReminderAt": {"$lte": one_day_ago}},
        ],
        "reminderCount": {"$lt": 3},  # Max 3 reminders
    }, {"_id": 0}).to_list(100)

    if not carts:
        return {"success": True, "sent": 0, "message": "No eligible abandoned carts"}

    sent = 0
    loop = asyncio.get_event_loop()
    for cart in carts:
        result = await loop.run_in_executor(None, send_abandoned_cart_email, cart)
        if result:
            sent += 1
            await db.abandoned_carts.update_one(
                {"id": cart["id"]},
                {"$set": {"reminderSent": True, "lastReminderAt": datetime.now(timezone.utc).isoformat()},
                 "$inc": {"reminderCount": 1}}
            )

    return {"success": True, "sent": sent, "message": f"Sent {sent} reminder(s)"}


@api_router.delete("/admin/abandoned-carts/{cart_id}")
async def admin_delete_abandoned_cart(cart_id: str, username: str = Depends(verify_token)):
    result = await db.abandoned_carts.delete_one({"id": cart_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Cart not found")
    return {"success": True}


# --- Customer Auth ---

@api_router.post("/auth/register")
async def customer_register(body: CustomerRegisterRequest):
    result, error = await register_customer(db, body.email, body.password, body.firstName, body.lastName)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return result


@api_router.post("/auth/login")
async def customer_login(body: CustomerLoginRequest):
    result, error = await login_customer(db, body.email, body.password)
    if error:
        raise HTTPException(status_code=401, detail=error)
    return result


@api_router.get("/auth/me")
async def customer_me(email: str = Depends(verify_customer_token)):
    profile = await get_customer_profile(db, email)
    if not profile:
        raise HTTPException(status_code=404, detail="Customer not found")
    return profile


@api_router.patch("/auth/me")
async def customer_update(body: CustomerUpdateRequest, email: str = Depends(verify_customer_token)):
    profile = await update_customer_profile(db, email, body.dict(exclude_none=True))
    return profile


@api_router.get("/auth/orders")
async def customer_orders(email: str = Depends(verify_customer_token)):
    orders = await get_customer_orders(db, email)
    return {"orders": orders}


@api_router.post("/auth/addresses")
async def customer_add_address(body: dict, email: str = Depends(verify_customer_token)):
    address = await add_customer_address(db, email, body)
    return {"success": True, "address": address}


@api_router.delete("/auth/addresses/{address_id}")
async def customer_delete_address(address_id: str, email: str = Depends(verify_customer_token)):
    await delete_customer_address(db, email, address_id)
    return {"success": True}


# --- Reviews ---

@api_router.post("/reviews")
async def submit_review(body: ReviewSubmitRequest, email: str = Depends(verify_customer_token)):
    if body.rating < 1 or body.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be 1-5")
    if not body.text or len(body.text.strip()) < 3:
        raise HTTPException(status_code=400, detail="Review text is required")
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "firstName": customer.get("firstName", ""),
        "lastName": customer.get("lastName", ""),
        "rating": body.rating,
        "text": body.text.strip(),
        "productName": body.productName,
        "status": "active",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.reviews.insert_one(doc)
    return {"success": True, "id": doc["id"]}


@api_router.get("/reviews")
async def get_public_reviews():
    settings = await db.app_settings.find_one({"key": "reviews_display"}, {"_id": 0})
    if settings and not settings.get("enabled", True):
        return {"reviews": [], "averageRating": 0, "totalCount": 0}
    reviews = await db.reviews.find(
        {"status": "active", "rating": {"$gte": 3}},
        {"_id": 0, "email": 0}
    ).sort("createdAt", -1).to_list(50)
    all_active = await db.reviews.find({"status": "active", "rating": {"$gte": 3}}, {"rating": 1, "_id": 0}).to_list(1000)
    ratings = [r["rating"] for r in all_active]
    avg = round(sum(ratings) / len(ratings), 1) if ratings else 0
    return {"reviews": reviews, "averageRating": avg, "totalCount": len(ratings)}


@api_router.get("/auth/reviews")
async def get_customer_reviews(email: str = Depends(verify_customer_token)):
    reviews = await db.reviews.find({"email": email}, {"_id": 0}).sort("createdAt", -1).to_list(50)
    return {"reviews": reviews}


@api_router.get("/auth/referral-code")
async def get_customer_referral_code(email: str = Depends(verify_customer_token)):
    referral = await db.referrals.find_one(
        {"referrerEmail": email, "status": {"$in": ["active", "pending_reward"]}},
        {"_id": 0, "referralCode": 1}
    )
    return {"referralCode": referral.get("referralCode") if referral else None}


@api_router.get("/admin/reviews")
async def admin_get_reviews(username: str = Depends(verify_token)):
    reviews = await db.reviews.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    settings = await db.app_settings.find_one({"key": "reviews_display"}, {"_id": 0})
    display_enabled = settings.get("enabled", True) if settings else True
    all_active = [r for r in reviews if r.get("status") == "active" and r.get("rating", 0) >= 3]
    ratings = [r["rating"] for r in all_active]
    avg = round(sum(ratings) / len(ratings), 1) if ratings else 0
    return {"reviews": reviews, "displayEnabled": display_enabled, "averageRating": avg}


@api_router.patch("/admin/reviews/{review_id}/toggle")
async def admin_toggle_review(review_id: str, username: str = Depends(verify_token)):
    review = await db.reviews.find_one({"id": review_id}, {"_id": 0})
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    new_status = "paused" if review["status"] == "active" else "active"
    await db.reviews.update_one({"id": review_id}, {"$set": {"status": new_status}})
    return {"success": True, "status": new_status}


@api_router.delete("/admin/reviews/{review_id}")
async def admin_delete_review(review_id: str, username: str = Depends(verify_token)):
    result = await db.reviews.delete_one({"id": review_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"success": True}


@api_router.post("/admin/reviews/toggle-display")
async def admin_toggle_reviews_display(body: dict, username: str = Depends(verify_token)):
    enabled = body.get("enabled", True)
    await db.app_settings.update_one(
        {"key": "reviews_display"},
        {"$set": {"enabled": enabled, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "enabled": enabled}


# --- Referral Program ---

@api_router.get("/referral-program/status")
async def get_referral_program_status():
    settings = await db.app_settings.find_one({"key": "referral_program"}, {"_id": 0})
    return {"enabled": settings.get("enabled", False) if settings else False}


@api_router.post("/admin/referral-program/toggle")
async def admin_toggle_referral_program(body: dict, username: str = Depends(verify_token)):
    enabled = body.get("enabled", False)
    await db.app_settings.update_one(
        {"key": "referral_program"},
        {"$set": {"enabled": enabled, "updatedAt": datetime.now(timezone.utc).isoformat(), "updatedBy": username}},
        upsert=True,
    )

    # Notify mailing list if requested
    if body.get("notifySubscribers", False):
        subscribers = await db.newsletter_subscribers.find({"is_active": True}, {"_id": 0}).to_list(10000)
        emails = [s["email"] for s in subscribers]
        if emails:
            loop = asyncio.get_event_loop()
            loop.run_in_executor(None, send_referral_program_notification, emails, enabled)

    await db.referral_logs.insert_one({
        "id": str(uuid.uuid4()),
        "event": "program_toggled",
        "data": {"enabled": enabled, "by": username, "notified": body.get("notifySubscribers", False)},
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    return {"success": True, "enabled": enabled}


@api_router.get("/admin/referrals")
async def admin_get_referrals(username: str = Depends(verify_token)):
    referrals = await db.referrals.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    return {"count": len(referrals), "referrals": referrals}


@api_router.get("/admin/referral-logs")
async def admin_get_referral_logs(username: str = Depends(verify_token)):
    logs = await db.referral_logs.find({}, {"_id": 0}).sort("createdAt", -1).to_list(200)
    return {"logs": logs}


@api_router.post("/admin/referrals/process-rewards")
async def admin_process_rewards(username: str = Depends(verify_token)):
    issued = await check_and_issue_rewards(db)
    return {"success": True, "issued": issued}


# --- WooCommerce Webhook ---

@api_router.post("/webhooks/woocommerce")
async def wc_webhook(request: Request):
    try:
        body = await request.json()
    except Exception:
        return {"success": True}
    if not body or not isinstance(body, dict):
        return {"success": True}
    await process_wc_webhook(db, body)

    # Send confirmation email now that payment is processed
    billing = body.get("billing", {})
    email = billing.get("email", "").lower()
    wc_status = body.get("status", "")
    if email and wc_status in ("processing", "completed", "on-hold"):
        order = await db.orders.find_one({"customer.email": email, "paymentStatus": {"$in": ["unpaid", "pending"]}}, {"_id": 0})
        if not order:
            wc_id = str(body.get("id", ""))
            order = await db.orders.find_one({"wcOrderId": wc_id}, {"_id": 0})
        if order:
            await db.orders.update_one(
                {"orderId": order["orderId"]},
                {"$set": {"paymentStatus": "paid"}}
            )
            loop = asyncio.get_event_loop()
            loop.run_in_executor(None, send_order_confirmation, order)

    return {"success": True}


# --- Loyalty Points System ---

DEFAULT_TIERS = [
    {"name": "Bronze", "minPoints": 0, "multiplier": 1.0, "color": "#CD7F32", "perks": ["Earn 1 point per $1 spent", "Access to member-only promos"]},
    {"name": "Silver", "minPoints": 500, "multiplier": 1.25, "color": "#C0C0C0", "perks": ["1.25x point multiplier on all purchases", "All Bronze perks"]},
    {"name": "Gold", "minPoints": 2000, "multiplier": 1.5, "color": "#FFD700", "perks": ["1.5x point multiplier on all purchases", "Price Match Guarantee access", "Priority customer support", "All Silver perks"]},
    {"name": "Platinum", "minPoints": 5000, "multiplier": 2.0, "color": "#E5E4E2", "perks": ["2x point multiplier on all purchases", "Price Match Guarantee access", "Expedited packaging", "Exclusive Platinum-only offers", "All Gold perks"]},
]


def get_customer_tier(lifetime_points: int, tiers=None):
    tiers = tiers or DEFAULT_TIERS
    current = tiers[0]
    for t in tiers:
        if lifetime_points >= t["minPoints"]:
            current = t
    return current


async def get_loyalty_settings():
    settings = await db.app_settings.find_one({"key": "loyalty_config"}, {"_id": 0})
    defaults = {"pointsPerDollar": 1.0, "redemptionRate": 100.0, "minRedemption": 100, "enabled": True, "tiers": DEFAULT_TIERS}
    if not settings:
        return defaults
    config = settings.get("config", defaults)
    if "tiers" not in config:
        config["tiers"] = DEFAULT_TIERS
    else:
        # Merge default perks into tiers that don't have perks set
        default_perks_map = {t["name"]: t.get("perks", []) for t in DEFAULT_TIERS}
        for tier in config["tiers"]:
            if "perks" not in tier:
                tier["perks"] = default_perks_map.get(tier["name"], [])
    return config


async def award_loyalty_points(email: str, order_id: str, order_total: float):
    config = await get_loyalty_settings()
    if not config.get("enabled", True):
        return 0
    # Get customer's lifetime earned points to determine tier
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0)) if customer else 0
    tier = get_customer_tier(lifetime, config.get("tiers", DEFAULT_TIERS))
    multiplier = tier.get("multiplier", 1.0)
    base_points = int(order_total * config.get("pointsPerDollar", 1.0))
    points = int(base_points * multiplier)
    if points <= 0:
        return 0
    tx = {
        "id": str(uuid.uuid4()),
        "email": email,
        "type": "earn",
        "points": points,
        "orderId": order_id,
        "note": f"Earned from order {order_id} ({tier['name']} {multiplier}x)",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.loyalty_transactions.insert_one(tx)
    await db.customers.update_one({"email": email}, {"$inc": {"loyaltyPoints": points, "lifetimePoints": points}})
    return points



@api_router.get("/loyalty/tiers")
async def get_public_loyalty_tiers():
    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    return {"tiers": tiers, "pointsPerDollar": config.get("pointsPerDollar", 1.0), "redemptionRate": config.get("redemptionRate", 100.0), "minRedemption": config.get("minRedemption", 100)}


@api_router.get("/auth/loyalty")
async def get_customer_loyalty(email: str = Depends(verify_customer_token)):
    customer = await db.customers.find_one({"email": email}, {"_id": 0, "passwordHash": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    config = await get_loyalty_settings()
    transactions = await db.loyalty_transactions.find(
        {"email": email}, {"_id": 0}
    ).sort("createdAt", -1).to_list(100)
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0))
    tiers = config.get("tiers", DEFAULT_TIERS)
    current_tier = get_customer_tier(lifetime, tiers)
    # Find next tier
    next_tier = None
    for t in tiers:
        if t["minPoints"] > lifetime:
            next_tier = t
            break
    return {
        "points": customer.get("loyaltyPoints", 0),
        "lifetimePoints": lifetime,
        "tier": current_tier,
        "nextTier": next_tier,
        "tiers": tiers,
        "transactions": transactions,
        "settings": {
            "pointsPerDollar": config.get("pointsPerDollar", 1.0),
            "redemptionRate": config.get("redemptionRate", 100.0),
            "minRedemption": config.get("minRedemption", 100),
            "enabled": config.get("enabled", True),
        }
    }


@api_router.post("/loyalty/redeem")
async def redeem_loyalty_points(body: LoyaltyRedeemRequest, email: str = Depends(verify_customer_token)):
    config = await get_loyalty_settings()
    if not config.get("enabled", True):
        raise HTTPException(status_code=400, detail="Loyalty program is not active")
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    current_points = customer.get("loyaltyPoints", 0)
    if body.points > current_points:
        raise HTTPException(status_code=400, detail="Insufficient points")
    min_redeem = config.get("minRedemption", 100)
    if body.points < min_redeem:
        raise HTTPException(status_code=400, detail=f"Minimum {min_redeem} points required to redeem")
    rate = config.get("redemptionRate", 100.0)
    discount = round(body.points / rate, 2)
    return {"discount": discount, "pointsUsed": body.points}


# --- Admin Loyalty ---

@api_router.get("/admin/loyalty/settings")
async def admin_get_loyalty_settings(username: str = Depends(verify_token)):
    config = await get_loyalty_settings()
    return config


@api_router.post("/admin/loyalty/settings")
async def admin_update_loyalty_settings(body: LoyaltySettingsRequest, username: str = Depends(verify_token)):
    config = {
        "pointsPerDollar": body.pointsPerDollar,
        "redemptionRate": body.redemptionRate,
        "minRedemption": body.minRedemption,
        "enabled": body.enabled,
        "tiers": body.tiers or DEFAULT_TIERS,
    }
    await db.app_settings.update_one(
        {"key": "loyalty_config"},
        {"$set": {"config": config, "updatedAt": datetime.now(timezone.utc).isoformat(), "updatedBy": username}},
        upsert=True,
    )
    return {"success": True, "config": config}


@api_router.get("/admin/loyalty/customers")
async def admin_get_loyalty_customers(username: str = Depends(verify_token)):
    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    customers = await db.customers.find(
        {}, {"_id": 0, "passwordHash": 0}
    ).sort("loyaltyPoints", -1).to_list(500)
    for c in customers:
        lifetime = c.get("lifetimePoints", c.get("loyaltyPoints", 0))
        c["tier"] = get_customer_tier(lifetime, tiers)
    return {"customers": customers, "tiers": tiers}


@api_router.post("/admin/loyalty/adjust")
async def admin_adjust_loyalty(body: LoyaltyAdjustRequest, username: str = Depends(verify_token)):
    customer = await db.customers.find_one({"email": body.email.lower()}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    tx = {
        "id": str(uuid.uuid4()),
        "email": body.email.lower(),
        "type": "adjust",
        "points": body.points,
        "orderId": None,
        "note": body.note or f"Adjusted by admin ({username})",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.loyalty_transactions.insert_one(tx)
    await db.customers.update_one({"email": body.email.lower()}, {"$inc": {"loyaltyPoints": body.points}})
    updated = await db.customers.find_one({"email": body.email.lower()}, {"_id": 0, "passwordHash": 0})
    new_balance = updated.get("loyaltyPoints", 0)

    # Send email notification
    action = "added to" if body.points > 0 else "deducted from"
    abs_points = abs(body.points)
    note = body.note or f"Adjusted by admin"
    _send_loyalty_adjustment_email(body.email.lower(), abs_points, action, new_balance, note)

    return {"success": True, "newBalance": new_balance}


@api_router.get("/referral-leaderboard")
async def public_referral_leaderboard():
    """Public leaderboard showing top 3 anonymized referrers for current cycle."""
    cycle = get_current_contest_cycle()
    top = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"], "status": "approved", "referredBuys": {"$gt": 0}},
        {"_id": 0, "email": 1, "referredBuys": 1, "platform": 1}
    ).sort("referredBuys", -1).limit(3).to_list(3)

    # Anonymize emails
    leaderboard = []
    for i, entry in enumerate(top):
        email = entry.get("email", "")
        if "@" in email:
            user, domain = email.split("@", 1)
            masked = user[0] + "*" * min(len(user) - 2, 5) + (user[-1] if len(user) > 1 else "") + "@" + domain
        else:
            masked = "***"
        leaderboard.append({
            "rank": i + 1,
            "email": masked,
            "buys": entry.get("referredBuys", 0),
            "platform": entry.get("platform", ""),
        })

    return {"leaderboard": leaderboard, "cycle": cycle}


# --- Social Referral Contest System ---

CONTEST_START = datetime(2026, 3, 1, tzinfo=timezone.utc)
CONTEST_CYCLE_DAYS = 90


def get_current_contest_cycle():
    """Get the current 90-day contest cycle."""
    now = datetime.now(timezone.utc)
    if now < CONTEST_START:
        cycle_start = CONTEST_START
        cycle_end = CONTEST_START + timedelta(days=CONTEST_CYCLE_DAYS)
        cycle_num = 1
    else:
        days_since = (now - CONTEST_START).days
        cycle_num = (days_since // CONTEST_CYCLE_DAYS) + 1
        cycle_start = CONTEST_START + timedelta(days=(cycle_num - 1) * CONTEST_CYCLE_DAYS)
        cycle_end = cycle_start + timedelta(days=CONTEST_CYCLE_DAYS)
    cycle_id = f"cycle-{cycle_start.strftime('%Y%m%d')}"
    return {
        "cycleId": cycle_id,
        "cycleNumber": cycle_num,
        "startDate": cycle_start.isoformat(),
        "endDate": cycle_end.isoformat(),
        "daysRemaining": max(0, (cycle_end - now).days),
        "year": cycle_start.year,
    }


@api_router.post("/auth/social-referral-claim")
async def submit_social_referral_claim(
    body: SocialReferralClaimRequest,
    request: Request,
    email: str = Depends(verify_customer_token),
):
    """Submit a social media referral claim with IP logging and 90-day enforcement."""
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    # Check 90-day cooldown by email
    ninety_days_ago = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    recent_by_email = await db.social_referral_claims.find_one(
        {"email": email, "createdAt": {"$gte": ninety_days_ago}, "status": {"$ne": "rejected"}}
    )
    if recent_by_email:
        raise HTTPException(status_code=400, detail="You can only claim once every 90 days. Check back later!")

    # Check 90-day cooldown by IP
    recent_by_ip = await db.social_referral_claims.find_one(
        {"ip": client_ip, "createdAt": {"$gte": ninety_days_ago}, "status": {"$ne": "rejected"}}
    )
    if recent_by_ip:
        raise HTTPException(status_code=400, detail="A claim from this location was already submitted recently.")

    cycle = get_current_contest_cycle()
    claim = {
        "id": str(uuid.uuid4()),
        "email": email,
        "ip": client_ip,
        "platform": body.platform,
        "postUrl": body.postUrl,
        "referralCode": body.referralCode,
        "status": "pending",  # pending, approved, rejected
        "contestCycleId": cycle["cycleId"],
        "referredBuys": 0,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.social_referral_claims.insert_one(claim)
    return {"success": True, "message": "Claim submitted! We'll verify your post and send your code.", "claimId": claim["id"]}


@api_router.get("/auth/social-referral-status")
async def get_social_referral_status(email: str = Depends(verify_customer_token)):
    """Get customer's social referral claim history and contest percentile."""
    claims = await db.social_referral_claims.find(
        {"email": email}, {"_id": 0}
    ).sort("createdAt", -1).to_list(20)
    ninety_days_ago = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    can_claim = not any(
        c.get("createdAt", "") >= ninety_days_ago and c.get("status") != "rejected" for c in claims
    )
    cycle = get_current_contest_cycle()

    # Calculate percentile ranking among all approved claims this cycle
    percentile = None
    rank = None
    total_participants = 0
    my_buys = 0
    all_approved = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"], "status": "approved"},
        {"_id": 0, "email": 1, "referredBuys": 1}
    ).sort("referredBuys", -1).to_list(500)
    total_participants = len(all_approved)
    if total_participants > 0:
        for i, entry in enumerate(all_approved):
            if entry.get("email") == email:
                rank = i + 1
                my_buys = entry.get("referredBuys", 0)
                break
        if rank is not None:
            percentile = round(((total_participants - rank) / total_participants) * 100)
        else:
            percentile = 0

    return {
        "claims": claims,
        "canClaim": can_claim,
        "currentCycle": cycle,
        "contest": {
            "rank": rank,
            "totalParticipants": total_participants,
            "percentile": percentile,
            "myBuys": my_buys,
        },
    }


# --- Admin Referral Analytics & Contest ---

@api_router.get("/admin/referral-analytics")
async def admin_referral_analytics(username: str = Depends(verify_token)):
    """Referral analytics overview."""
    cycle = get_current_contest_cycle()

    total_claims = await db.social_referral_claims.count_documents({})
    pending_claims = await db.social_referral_claims.count_documents({"status": "pending"})
    approved_claims = await db.social_referral_claims.count_documents({"status": "approved"})
    cycle_claims = await db.social_referral_claims.count_documents({"contestCycleId": cycle["cycleId"]})

    # Total referral buys this cycle
    cycle_pipeline = [
        {"$match": {"contestCycleId": cycle["cycleId"], "status": "approved"}},
        {"$group": {"_id": None, "totalBuys": {"$sum": "$referredBuys"}}},
    ]
    buys_result = await db.social_referral_claims.aggregate(cycle_pipeline).to_list(1)
    total_buys = buys_result[0]["totalBuys"] if buys_result else 0

    # Platform breakdown
    platform_pipeline = [
        {"$group": {"_id": "$platform", "count": {"$sum": 1}}},
    ]
    platform_data = await db.social_referral_claims.aggregate(platform_pipeline).to_list(10)
    platforms = {p["_id"]: p["count"] for p in platform_data if p["_id"]}

    return {
        "totalClaims": total_claims,
        "pendingClaims": pending_claims,
        "approvedClaims": approved_claims,
        "cycleClaims": cycle_claims,
        "cycleBuys": total_buys,
        "currentCycle": cycle,
        "platforms": platforms,
    }


@api_router.get("/admin/referral-contest")
async def admin_referral_contest(username: str = Depends(verify_token)):
    """Get current contest standings."""
    cycle = get_current_contest_cycle()

    # Leaderboard: approved claims this cycle, sorted by referredBuys
    standings = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"], "status": "approved"},
        {"_id": 0}
    ).sort("referredBuys", -1).to_list(50)

    # All claims in this cycle (including pending)
    all_claims = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"]},
        {"_id": 0}
    ).sort("createdAt", -1).to_list(100)

    return {
        "currentCycle": cycle,
        "standings": standings,
        "allClaims": all_claims,
    }


@api_router.get("/admin/referral-contest/winners")
async def admin_get_contest_winners(username: str = Depends(verify_token)):
    """Get all contest winners for the year."""
    winners = await db.contest_winners.find(
        {}, {"_id": 0}
    ).sort("awardedAt", -1).to_list(50)
    return {"winners": winners}


@api_router.post("/admin/referral-contest/generate-winner-code")
async def admin_generate_winner_code(body: GenerateWinnerCodeRequest, username: str = Depends(verify_token)):
    """Award $200 in reward points to the contest winner."""
    # Calculate points: $200 worth based on redemption rate (default 100 pts = $1)
    config = await get_loyalty_settings()
    redemption_rate = config.get("redemptionRate", 100.0)
    points_to_award = int(200 * redemption_rate)  # $200 * 100 pts/$ = 20,000 pts

    # Award loyalty points to the winner
    customer = await db.customers.find_one({"email": body.email})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found. They must have an account to receive reward points.")

    tx = {
        "id": str(uuid.uuid4()),
        "email": body.email,
        "type": "earn",
        "points": points_to_award,
        "note": f"Referral contest winner - Cycle {body.contestCycleId}",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.loyalty_transactions.insert_one(tx)
    await db.customers.update_one(
        {"email": body.email},
        {"$inc": {"loyaltyPoints": points_to_award, "lifetimePoints": points_to_award}},
    )

    # Record winner
    winner = {
        "id": str(uuid.uuid4()),
        "email": body.email,
        "contestCycleId": body.contestCycleId,
        "pointsAwarded": points_to_award,
        "awardedBy": username,
        "awardedAt": datetime.now(timezone.utc).isoformat(),
        "year": datetime.now(timezone.utc).year,
    }
    await db.contest_winners.insert_one(winner)

    # Send winner email
    _send_contest_winner_email(body.email, points_to_award)

    return {"success": True, "pointsAwarded": points_to_award, "winner": body.email}


@api_router.post("/admin/social-referral-claims/{claim_id}/approve")
async def admin_approve_claim(claim_id: str, username: str = Depends(verify_token)):
    """Approve a social referral claim and issue the 33% coupon."""
    claim = await db.social_referral_claims.find_one({"id": claim_id}, {"_id": 0})
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    if claim.get("status") == "approved":
        raise HTTPException(status_code=400, detail="Already approved")

    # Generate 33% off single vial code
    code = f"SOCIAL33-{uuid.uuid4().hex[:6].upper()}"
    promo = {
        "id": str(uuid.uuid4()),
        "code": code,
        "discountType": "percentage",
        "discountValue": 33,
        "minOrder": 0,
        "maxUses": 1,
        "usedCount": 0,
        "isActive": True,
        "singleVialOnly": True,
        "expiresAt": (datetime.now(timezone.utc) + timedelta(days=90)).isoformat(),
        "createdBy": f"social_referral_{username}",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.promo_codes.insert_one(promo)

    await db.social_referral_claims.update_one(
        {"id": claim_id},
        {"$set": {"status": "approved", "promoCode": code, "approvedBy": username, "approvedAt": datetime.now(timezone.utc).isoformat()}}
    )

    # Send approval email with the promo code
    _send_social_referral_approved_email(claim.get("email", ""), code, claim.get("platform", ""))

    return {"success": True, "promoCode": code}


@api_router.post("/admin/social-referral-claims/{claim_id}/reject")
async def admin_reject_claim(claim_id: str, username: str = Depends(verify_token)):
    await db.social_referral_claims.update_one(
        {"id": claim_id},
        {"$set": {"status": "rejected", "rejectedAt": datetime.now(timezone.utc).isoformat()}}
    )
    return {"success": True}


@api_router.post("/admin/social-referral-claims/{claim_id}/add-buy")
async def admin_add_referral_buy(claim_id: str, username: str = Depends(verify_token)):
    """Increment the referred buys count for contest tracking."""
    await db.social_referral_claims.update_one(
        {"id": claim_id},
        {"$inc": {"referredBuys": 1}}
    )
    return {"success": True}


# --- Email helpers for referral system ---

def _send_social_referral_approved_email(email: str, code: str, platform: str):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:22px;margin:0 0 8px;">Your Referral Claim is Approved!</h1>
            <p style="color:#A1A1AA;font-size:14px;line-height:1.6;margin:0 0 24px;">
                Your {platform} post has been verified. Here's your <strong style="color:#FF3B30;">33% off</strong> code for any single vial:
            </p>
            <div style="background:#111;border:2px solid #34C759;padding:24px;margin-bottom:24px;text-align:center;">
                <p style="color:#34C759;font-size:28px;font-weight:bold;margin:0;letter-spacing:3px;">{code}</p>
                <p style="color:#A1A1AA;font-size:12px;margin:8px 0 0;">33% off a single vial | Valid for 90 days | One-time use</p>
            </div>
            <div style="background:#111;border:1px solid #FFD700;padding:16px;margin-bottom:24px;">
                <p style="color:#FFD700;font-size:13px;font-weight:bold;margin:0 0 4px;">Don't forget the 90-Day Contest!</p>
                <p style="color:#A1A1AA;font-size:12px;margin:0;line-height:1.5;">
                    The more referral purchases you generate, the higher you climb on the leaderboard.
                    The top referrer each cycle wins a <strong style="color:#34C759;">free vial of their choice</strong> (shipping only)!
                </p>
            </div>
            <p style="color:#52525B;font-size:11px;text-align:center;">
                Cannot be combined with other promotions.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""
    return _send_email(email, "Your 33% Referral Code is Ready!", html)


def _send_contest_winner_email(email: str, points: int):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FFD700,#FF9500);padding:4px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
            <h1 style="color:#FFD700;font-size:24px;margin:0 0 8px;">You Won the Referral Contest!</h1>
            <p style="color:#A1A1AA;font-size:14px;line-height:1.6;margin:0 0 24px;">
                Congratulations! You generated the most referral purchases this cycle and earned
                <strong style="color:#34C759;">{points:,} reward points ($200 value)</strong>.
            </p>
            <div style="background:#111;border:2px solid #FFD700;padding:24px;margin-bottom:24px;text-align:center;">
                <p style="color:#FFD700;font-size:10px;letter-spacing:2px;margin:0 0 8px;">REWARD POINTS ADDED</p>
                <p style="color:#34C759;font-size:32px;font-weight:bold;margin:0;letter-spacing:3px;">{points:,} pts</p>
                <p style="color:#A1A1AA;font-size:12px;margin:8px 0 0;">$200 in reward points | Added to your account</p>
            </div>
            <p style="color:#A1A1AA;font-size:13px;line-height:1.6;margin:0 0 24px;">
                Your points have been added to your account. Use them at checkout to save on your next order. Keep sharing to stay on top next cycle!
            </p>
            <p style="color:#52525B;font-size:11px;text-align:center;">
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""
    return _send_email(email, "You Won $200 in Reward Points! - Red Pepper Labs Referral Contest", html)


def _send_loyalty_adjustment_email(email: str, points: int, action: str, new_balance: int, note: str):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF9500,#FFD700);padding:4px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
            <h1 style="color:#FF9500;font-size:22px;margin:0 0 8px;">Loyalty Points Update</h1>
            <p style="color:#A1A1AA;font-size:14px;margin:0 0 20px;">
                <strong style="color:#fff;">{points:,} points</strong> have been {action} your account.
            </p>
            <div style="background:#111;border:1px solid #FF9500;padding:20px;margin-bottom:20px;text-align:center;">
                <p style="color:#FF9500;font-size:10px;letter-spacing:2px;margin:0 0 6px;">YOUR NEW BALANCE</p>
                <p style="color:#FFD700;font-size:36px;font-weight:bold;margin:0;">{new_balance:,} pts</p>
            </div>
            {f'<p style="color:#52525B;font-size:12px;margin:0 0 16px;">Reason: {note}</p>' if note else ''}
            <p style="color:#A1A1AA;font-size:13px;">
                Redeem your points at checkout to save on your next order!
            </p>
            <p style="color:#52525B;font-size:11px;text-align:center;margin-top:24px;">
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _send_email, email, "Loyalty Points Update - Red Pepper Labs", html)


# --- Price Match System ---

import requests as http_requests
from bs4 import BeautifulSoup

def _scrape_competitor_price(url: str):
    """Scrape a competitor URL and extract the product price."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        resp = http_requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        if resp.status_code != 200:
            return None, "Could not access the URL"

        soup = BeautifulSoup(resp.text, "lxml")

        # Strategy 1: Schema.org product price
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                import json
                data = json.loads(script.string)
                items = data if isinstance(data, list) else [data]
                for item in items:
                    if item.get("@type") == "Product":
                        offers = item.get("offers", {})
                        if isinstance(offers, list):
                            offers = offers[0] if offers else {}
                        price = offers.get("price") or offers.get("lowPrice")
                        if price:
                            return float(price), None
            except Exception:
                continue

        # Strategy 2: meta og:price
        meta_price = soup.find("meta", property="product:price:amount") or soup.find("meta", attrs={"name": "price"})
        if meta_price and meta_price.get("content"):
            try:
                return float(meta_price["content"].replace(",", "")), None
            except ValueError:
                pass

        # Strategy 3: Common price CSS selectors
        price_selectors = [
            ".price", ".product-price", ".Price", "[data-price]",
            ".woocommerce-Price-amount", ".current-price", ".sale-price",
            "#priceblock_ourprice", ".a-price-whole", ".ProductPrice",
            ".price--main", "span.price", ".product__price",
        ]
        for sel in price_selectors:
            el = soup.select_one(sel)
            if el:
                text = el.get_text(strip=True)
                match = re.search(r'\$?([\d,]+\.?\d*)', text)
                if match:
                    price = float(match.group(1).replace(",", ""))
                    if 0.01 < price < 50000:
                        return price, None

        # Strategy 4: Regex scan of visible text for prices
        body_text = soup.get_text()
        prices = re.findall(r'\$\s*([\d,]+\.?\d{0,2})', body_text)
        if prices:
            valid_prices = []
            for p in prices:
                try:
                    val = float(p.replace(",", ""))
                    if 1 < val < 5000:
                        valid_prices.append(val)
                except ValueError:
                    continue
            if valid_prices:
                return min(valid_prices), None

        return None, "Could not extract a price from this page"
    except http_requests.exceptions.Timeout:
        return None, "The competitor page took too long to respond"
    except http_requests.exceptions.ConnectionError:
        return None, "Could not connect to the competitor URL"
    except Exception as e:
        logger.error(f"Price scrape error: {e}")
        return None, "An error occurred while verifying the competitor price"


@api_router.post("/price-match/check")
async def price_match_check(body: dict, request: Request, email: str = Depends(verify_customer_token)):
    """Check a competitor URL and return the matched price. Gold & Platinum only. 1 per week."""
    url = body.get("url", "").strip()
    product_id = body.get("productId", "")
    is_bulk = body.get("isBulk", False)

    if not url or not product_id:
        raise HTTPException(status_code=400, detail="URL and product ID required")

    if not re.match(r'^https?://', url):
        raise HTTPException(status_code=400, detail="Please enter a valid URL starting with http:// or https://")

    # Get client IP
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    # Check customer tier
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0))
    tier = get_customer_tier(lifetime, tiers)

    if tier["name"] not in ("Gold", "Platinum"):
        raise HTTPException(status_code=403, detail="Price Match is exclusive to Gold & Platinum members")

    # Rate limit: 1 per week
    one_week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent_checks = await db.price_match_log.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
        "status": {"$in": ["matched", "manual_approved"]}
    })
    recent_manual = await db.price_match_requests.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
    })
    if recent_checks + recent_manual >= 1:
        raise HTTPException(status_code=429, detail="You can submit one price match per week. Please try again next week.")

    # Get our product price
    pricing = await db.product_pricing.find_one({"productId": product_id}, {"_id": 0})
    if is_bulk:
        our_price = pricing.get("bulkPrice") if pricing else None
    else:
        our_price = pricing.get("singlePrice") if pricing else None
    if not our_price:
        raise HTTPException(status_code=400, detail="Product price not configured for matching")

    # Get floor price
    floor_doc = await db.price_match_floors.find_one({"productId": product_id}, {"_id": 0})
    if is_bulk:
        floor_price = floor_doc.get("floorPriceBulk", 0) if floor_doc else 0
    else:
        floor_price = floor_doc.get("floorPriceSingle", floor_doc.get("floorPrice", 0)) if floor_doc else 0

    # Scrape competitor price
    loop = asyncio.get_event_loop()
    competitor_price, error = await loop.run_in_executor(None, _scrape_competitor_price, url)

    if error or competitor_price is None:
        await db.price_match_log.insert_one({
            "email": email,
            "productId": product_id,
            "competitorUrl": url,
            "status": "verification_failed",
            "error": error or "Could not verify price",
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })
        return {
            "success": False,
            "error": error or "We had trouble verifying the price on that page. Please ensure the URL leads directly to a product page with a visible price.",
        }

    # Check if competitor price is ridiculously low (below floor)
    if competitor_price < floor_price:
        await db.price_match_log.insert_one({
            "email": email,
            "productId": product_id,
            "competitorUrl": url,
            "competitorPrice": competitor_price,
            "floorPrice": floor_price,
            "status": "below_floor",
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })
        return {
            "success": False,
            "belowFloor": True,
            "competitorPrice": competitor_price,
            "floorPrice": floor_price,
            "message": f"We're sorry — the price ${competitor_price:.2f} is below our minimum threshold for this product. We can't match prices that low, but you can use your reward points to bring the price down even further!",
        }

    # Beat the price by $1
    matched_price = round(competitor_price - 1, 2)
    if matched_price < floor_price:
        matched_price = floor_price

    # Log the successful match
    match_id = str(uuid.uuid4())[:12]
    await db.price_match_log.insert_one({
        "matchId": match_id,
        "email": email,
        "productId": product_id,
        "competitorUrl": url,
        "competitorPrice": competitor_price,
        "matchedPrice": matched_price,
        "originalPrice": our_price,
        "isBulk": is_bulk,
        "status": "matched",
        "ip_address": client_ip,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    # Store active price match for this customer
    await db.customer_price_matches.update_one(
        {"email": email, "productId": product_id, "isBulk": is_bulk},
        {"$set": {
            "matchId": match_id,
            "matchedPrice": matched_price,
            "competitorPrice": competitor_price,
            "competitorUrl": url,
            "originalPrice": our_price,
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
        }},
        upsert=True,
    )

    return {
        "success": True,
        "matchId": match_id,
        "competitorPrice": competitor_price,
        "matchedPrice": matched_price,
        "originalPrice": our_price,
        "savings": round(our_price - matched_price, 2),
        "isBulk": is_bulk,
    }


@api_router.get("/price-match/active")
async def get_active_price_matches(email: str = Depends(verify_customer_token)):
    """Get all active price matches for the current customer."""
    now = datetime.now(timezone.utc).isoformat()
    matches = await db.customer_price_matches.find(
        {"email": email, "expiresAt": {"$gte": now}}, {"_id": 0}
    ).to_list(50)
    return {"matches": {m["productId"]: m for m in matches}}


# --- Admin: Price Match Floor Prices ---

@api_router.get("/admin/price-match/floors")
async def admin_get_floors(username: str = Depends(verify_token)):
    floors = await db.price_match_floors.find({}, {"_id": 0}).to_list(200)
    return {"floors": {f["productId"]: {"floorPriceSingle": f.get("floorPriceSingle", f.get("floorPrice", 0)), "floorPriceBulk": f.get("floorPriceBulk", 0)} for f in floors}}


@api_router.post("/admin/price-match/floors/{product_id}")
async def admin_set_floor(product_id: str, body: dict, username: str = Depends(verify_token)):
    floor_single = body.get("floorPriceSingle", body.get("floorPrice", 0))
    floor_bulk = body.get("floorPriceBulk", 0)
    await db.price_match_floors.update_one(
        {"productId": product_id},
        {"$set": {"productId": product_id, "floorPriceSingle": floor_single, "floorPriceBulk": floor_bulk, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "productId": product_id, "floorPriceSingle": floor_single, "floorPriceBulk": floor_bulk}


@api_router.get("/admin/price-match/log")
async def admin_get_price_match_log(username: str = Depends(verify_token)):
    logs = await db.price_match_log.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    return {"logs": logs}


@api_router.get("/price-match/count")
async def get_price_match_count():
    """Public endpoint for total successful price matches."""
    count = await db.price_match_log.count_documents({"status": {"$in": ["matched", "manual_approved"]}})
    return {"count": count}


def scan_url_safety(url: str) -> dict:
    """
    Perform comprehensive security scanning on a submitted URL.
    Returns risk level (low/medium/high) with detailed reasons.
    """
    import requests as req_lib
    from bs4 import BeautifulSoup
    risks = []
    warnings = []
    score = 0  # Higher = riskier

    parsed = urlparse(url)
    domain = parsed.hostname or ""
    scheme = parsed.scheme

    # 1. URL Structure Checks
    # Check for IP-based URLs (no domain name)
    try:
        socket.inet_aton(domain)
        risks.append("URL uses raw IP address instead of domain name")
        score += 30
    except socket.error:
        pass

    # Excessive subdomains (common phishing trick)
    parts = domain.split(".")
    if len(parts) > 4:
        risks.append(f"Excessive subdomains ({len(parts)} levels) — common phishing pattern")
        score += 20

    # Suspicious TLDs
    suspicious_tlds = [".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".buzz", ".club", ".icu", ".cam", ".rest", ".surf"]
    if any(domain.endswith(tld) for tld in suspicious_tlds):
        risks.append(f"Suspicious top-level domain: {domain.split('.')[-1]}")
        score += 25

    # URL encoding tricks (obfuscation)
    if "%00" in url or "%2e%2e" in url.lower() or "@" in parsed.netloc:
        risks.append("URL contains obfuscation characters (null bytes, encoded dots, or @ symbols)")
        score += 30

    # Very long URL (phishing often uses extremely long URLs)
    if len(url) > 500:
        warnings.append(f"Unusually long URL ({len(url)} chars)")
        score += 10

    # No HTTPS
    if scheme != "https":
        risks.append("Site does not use HTTPS encryption")
        score += 15

    # 2. SSL Certificate Check
    if scheme == "https":
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
                s.settimeout(5)
                s.connect((domain, 443))
                cert = s.getpeercert()
                # Check if cert is expired
                import datetime as dt
                not_after = ssl.cert_time_to_seconds(cert["notAfter"])
                if not_after < dt.datetime.now().timestamp():
                    risks.append("SSL certificate is EXPIRED")
                    score += 25
                # Check cert subject matches domain
                cn = dict(x[0] for x in cert.get("subject", [()])).get("commonName", "")
                san = [entry[1] for entry in cert.get("subjectAltName", []) if entry[0] == "DNS"]
                all_names = [cn] + san
                domain_matched = any(
                    d == domain or (d.startswith("*.") and domain.endswith(d[1:]))
                    for d in all_names
                )
                if not domain_matched:
                    risks.append(f"SSL certificate doesn't match domain (cert: {cn})")
                    score += 20
        except ssl.SSLError as e:
            risks.append(f"SSL certificate error: {str(e)[:80]}")
            score += 25
        except (socket.timeout, socket.error, OSError):
            warnings.append("Could not verify SSL certificate (connection failed)")
            score += 5

    # 3. HTTP Response Analysis
    try:
        resp = req_lib.get(url, timeout=8, allow_redirects=True, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

        # Check redirect chain for suspicious hops
        if len(resp.history) > 3:
            redirect_domains = [urlparse(r.url).hostname for r in resp.history]
            risks.append(f"Excessive redirects ({len(resp.history)} hops) through: {', '.join(set(redirect_domains))}")
            score += 20
        elif len(resp.history) > 0:
            final_domain = urlparse(resp.url).hostname
            if final_domain != domain:
                warnings.append(f"Redirects to different domain: {final_domain}")
                score += 10

        # 4. Content Analysis
        content_type = resp.headers.get("Content-Type", "")
        if "text/html" not in content_type and "application/json" not in content_type:
            warnings.append(f"Unexpected content type: {content_type}")
            score += 10

        if "text/html" in content_type:
            html = resp.text[:50000]  # Limit analysis to first 50KB
            html_lower = html.lower()

            # Check for known malware/phishing patterns
            malware_patterns = [
                (r'<iframe[^>]+style\s*=\s*["\'].*?display\s*:\s*none', "Hidden iframe detected (common malware vector)"),
                (r'document\.write\s*\(\s*unescape', "Obfuscated JavaScript (unescape pattern)"),
                (r'eval\s*\(\s*atob', "Obfuscated JavaScript (base64 eval)"),
                (r'eval\s*\(\s*String\.fromCharCode', "Obfuscated JavaScript (charcode eval)"),
                (r'window\.location\s*=\s*["\']data:', "Data URI redirect (potential exploit)"),
            ]
            for pattern, reason in malware_patterns:
                if re.search(pattern, html, re.IGNORECASE):
                    risks.append(reason)
                    score += 30

            # Phishing indicators
            phishing_keywords = ["verify your account", "confirm your identity", "suspended your account",
                                 "update your payment", "unusual activity detected", "click here immediately"]
            found_phishing = [kw for kw in phishing_keywords if kw in html_lower]
            if len(found_phishing) >= 2:
                risks.append(f"Multiple phishing keywords detected: {', '.join(found_phishing[:3])}")
                score += 25

            # Check for auto-download triggers
            if re.search(r'<meta[^>]+refresh[^>]+url\s*=\s*["\'][^"\']*\.(exe|msi|bat|cmd|scr|js|vbs)', html, re.IGNORECASE):
                risks.append("Auto-download of executable file detected")
                score += 40

            # Cryptocurrency scam patterns
            crypto_scam = ["send bitcoin", "wallet address", "double your crypto", "guaranteed return"]
            found_crypto = [kw for kw in crypto_scam if kw in html_lower]
            if len(found_crypto) >= 2:
                risks.append(f"Cryptocurrency scam indicators: {', '.join(found_crypto[:3])}")
                score += 25

            # Check for excessive external scripts
            soup = BeautifulSoup(html, "html.parser")
            scripts = soup.find_all("script", src=True)
            ext_scripts = [s["src"] for s in scripts if s["src"].startswith("http") and domain not in s["src"]]
            if len(ext_scripts) > 15:
                warnings.append(f"High number of external scripts ({len(ext_scripts)}) — potential tracking/malware")
                score += 10

    except req_lib.exceptions.SSLError:
        risks.append("SSL verification failed during content fetch")
        score += 20
    except req_lib.exceptions.ConnectionError:
        risks.append("Could not connect to site — may be offline or blocking requests")
        score += 15
    except req_lib.exceptions.Timeout:
        warnings.append("Site took too long to respond (>8s)")
        score += 5
    except Exception as e:
        warnings.append(f"Scan error: {str(e)[:60]}")
        score += 5

    # Determine risk level
    if score >= 40:
        level = "high"
    elif score >= 20:
        level = "medium"
    else:
        level = "low"

    return {
        "riskLevel": level,
        "riskScore": score,
        "risks": risks,
        "warnings": warnings,
        "domain": domain,
        "usesHttps": scheme == "https",
        "scannedAt": datetime.now(timezone.utc).isoformat(),
    }


@api_router.post("/price-match/manual-request")
async def price_match_manual_request(body: dict, request: Request, email: str = Depends(verify_customer_token)):
    """Submit a price match for manual review."""
    url = body.get("url", "").strip()
    product_id = body.get("productId", "")
    claimed_price = body.get("claimedPrice")
    is_bulk = body.get("isBulk", False)

    if not url or not product_id or not claimed_price:
        raise HTTPException(status_code=400, detail="URL, product ID, and claimed price are required")

    if not re.match(r'^https?://', url):
        raise HTTPException(status_code=400, detail="Please enter a valid URL")

    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0))
    tier = get_customer_tier(lifetime, tiers)

    if tier["name"] not in ("Gold", "Platinum"):
        raise HTTPException(status_code=403, detail="Price Match is exclusive to Gold & Platinum members")

    # Rate limit: 1 per week (combined auto + manual)
    one_week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent_checks = await db.price_match_log.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
        "status": {"$in": ["matched", "manual_approved"]}
    })
    recent_manual = await db.price_match_requests.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
    })
    if recent_checks + recent_manual >= 1:
        raise HTTPException(status_code=429, detail="You can submit one price match per week. Please try again next week.")

    # Scan URL for safety
    url_scan = await asyncio.get_event_loop().run_in_executor(None, scan_url_safety, url)

    request_id = str(uuid.uuid4())[:12]
    await db.price_match_requests.insert_one({
        "requestId": request_id,
        "email": email,
        "customerName": f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip(),
        "tier": tier["name"],
        "productId": product_id,
        "competitorUrl": url,
        "claimedPrice": float(claimed_price),
        "isBulk": is_bulk,
        "status": "pending",
        "adminResponse": None,
        "ip_address": client_ip,
        "urlScan": url_scan,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    return {"success": True, "requestId": request_id}


@api_router.get("/admin/price-match/requests")
async def admin_get_price_match_requests(username: str = Depends(verify_token)):
    """Get all manual price match requests for admin review."""
    requests_list = await db.price_match_requests.find({}, {"_id": 0}).sort("createdAt", -1).to_list(200)

    # Calculate high-risk flags
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    all_logs = await db.price_match_log.find({}, {"_id": 0}).to_list(1000)
    all_requests = await db.price_match_requests.find({}, {"_id": 0}).to_list(500)

    # Build IP -> activity map
    ip_activity = {}
    for entry in all_logs + all_requests:
        ip = entry.get("ip_address", "")
        if not ip:
            continue
        if ip not in ip_activity:
            ip_activity[ip] = {"count": 0, "today_count": 0, "emails": set(), "max_price": 0}
        ip_activity[ip]["count"] += 1
        ip_activity[ip]["emails"].add(entry.get("email", ""))
        if entry.get("createdAt", "") >= today_start:
            ip_activity[ip]["today_count"] += 1
        price = entry.get("claimedPrice") or entry.get("competitorPrice") or 0
        if price > ip_activity[ip]["max_price"]:
            ip_activity[ip]["max_price"] = price

    # Flag high-risk entries
    high_risk_ips = set()
    for ip, data in ip_activity.items():
        if data["today_count"] > 3 or data["max_price"] > 500 or len(data["emails"]) > 1:
            high_risk_ips.add(ip)

    # Annotate requests
    for req in requests_list:
        ip = req.get("ip_address", "")
        req["highRisk"] = ip in high_risk_ips
        # Also flag if URL scan found high risk
        url_scan = req.get("urlScan")
        if url_scan and url_scan.get("riskLevel") == "high":
            req["highRisk"] = True
            req["urlHighRisk"] = True
        if ip in high_risk_ips:
            data = ip_activity.get(ip, {})
            reasons = []
            if data.get("today_count", 0) > 3:
                reasons.append(f"{data['today_count']} requests today")
            if data.get("max_price", 0) > 500:
                reasons.append(f"large $ (${data['max_price']:.0f})")
            if len(data.get("emails", set())) > 1:
                reasons.append(f"{len(data['emails'])} different accounts from same IP")
            req["riskReasons"] = req.get("riskReasons", []) + reasons

    return {"requests": requests_list, "highRiskIPs": list(high_risk_ips)}


@api_router.post("/admin/price-match/requests/{request_id}/respond")
async def admin_respond_price_match(request_id: str, body: dict, username: str = Depends(verify_token)):
    """Admin responds to a manual price match request."""
    action = body.get("action")  # approved, denied, below_threshold
    verified_price = body.get("verifiedPrice")
    admin_note = body.get("adminNote", "")

    if action not in ("approved", "denied", "below_threshold", "high_risk_url"):
        raise HTTPException(status_code=400, detail="Action must be approved, denied, below_threshold, or high_risk_url")

    req = await db.price_match_requests.find_one({"requestId": request_id}, {"_id": 0})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    # Pre-built responses
    response_map = {
        "approved": f"Your price match request has been approved! We've verified the competitor's price and beaten it by $1. Your new price has been applied and is valid for 24 hours.",
        "denied": f"After careful review, we were unable to verify the competitor's price from the URL provided. This may be due to a temporary listing, a different product variant, or the URL no longer being active. Please try submitting again with a direct product page link.",
        "below_threshold": f"We appreciate you bringing this to our attention! Unfortunately, the verified price falls below our minimum match threshold for this product. We suggest using your reward points to bring the price down further — your loyalty deserves to be rewarded!",
        "high_risk_url": f"We're sorry, but we were unable to process your price match request. Our security team identified the submitted URL as potentially unsafe — it exhibited indicators associated with malware, phishing, or other online threats. For your safety and ours, we are unable to verify pricing from sites that do not meet our security standards. If you believe this was an error, please reach out to our support team at support@redpep.shop with the product details and we'll be happy to assist you.",
    }
    response_text = admin_note or response_map[action]

    update = {
        "status": action,
        "adminResponse": response_text,
        "respondedBy": username,
        "respondedAt": datetime.now(timezone.utc).isoformat(),
    }

    if action == "approved" and verified_price:
        matched_price = round(float(verified_price) - 1, 2)

        # Check floor
        floor_doc = await db.price_match_floors.find_one({"productId": req["productId"]}, {"_id": 0})
        floor_price = floor_doc.get("floorPrice", 0) if floor_doc else 0
        if matched_price < floor_price:
            matched_price = floor_price

        update["verifiedPrice"] = float(verified_price)
        update["matchedPrice"] = matched_price

        # Apply the price match to customer
        pricing = await db.product_pricing.find_one({"productId": req["productId"]}, {"_id": 0})
        original_price = pricing.get("singlePrice", 0) if pricing else 0

        match_id = str(uuid.uuid4())[:12]
        await db.customer_price_matches.update_one(
            {"email": req["email"], "productId": req["productId"]},
            {"$set": {
                "matchId": match_id,
                "matchedPrice": matched_price,
                "competitorPrice": float(verified_price),
                "competitorUrl": req["competitorUrl"],
                "originalPrice": original_price,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
            }},
            upsert=True,
        )

        # Log successful match
        await db.price_match_log.insert_one({
            "matchId": match_id,
            "email": req["email"],
            "productId": req["productId"],
            "competitorUrl": req["competitorUrl"],
            "competitorPrice": float(verified_price),
            "matchedPrice": matched_price,
            "originalPrice": original_price,
            "status": "manual_approved",
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })

    await db.price_match_requests.update_one(
        {"requestId": request_id},
        {"$set": update},
    )

    # Send email notification to customer
    customer_email = req["email"]
    product_name = req.get("productId", "product").replace("-", " ").title()
    subject_map = {
        "approved": f"Price Match Approved: {product_name} - Red Pepper Labs",
        "denied": f"Price Match Update: {product_name} - Red Pepper Labs",
        "below_threshold": f"Price Match Update: {product_name} - Red Pepper Labs",
        "high_risk_url": f"Price Match Request: Security Notice - Red Pepper Labs",
    }
    price_info = ""
    if action == "approved" and update.get("matchedPrice"):
        price_info = f'<div style="background:#111;padding:12px;margin:12px 0;border:1px solid #34C759"><p style="color:#52525B;font-size:10px;margin:0">YOUR NEW PRICE</p><p style="color:#34C759;font-size:24px;font-weight:900;margin:4px 0">${update["matchedPrice"]:.2f}</p><p style="color:#52525B;font-size:10px;margin:0">Valid for 24 hours</p></div>'
    security_icon = ""
    if action == "high_risk_url":
        security_icon = '<div style="background:#FF3B30;color:white;padding:8px 12px;margin:12px 0;font-size:12px;font-weight:bold">&#9888; Security Alert: Unsafe URL Detected</div>'
    html = f"""<div style="font-family:monospace;background:#0A0A0A;color:#fff;padding:20px;max-width:500px">
        <h2 style="color:{'#34C759' if action == 'approved' else '#FF3B30' if action == 'high_risk_url' else '#FF9500'}">{'Price Match Approved!' if action == 'approved' else 'Security Notice' if action == 'high_risk_url' else 'Price Match Update'}</h2>
        <p style="color:#fff;font-size:14px;font-weight:bold;margin:8px 0">Product: {product_name}</p>
        {security_icon}
        {price_info}
        <p style="color:#A1A1AA;font-size:13px">{response_text}</p>
        <p style="color:#52525B;font-size:11px;margin-top:20px">Red Pepper Labs | support@redpep.shop</p>
    </div>"""
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _send_email, customer_email, subject_map[action], html)

    return {"success": True, "requestId": request_id, "action": action}


# Include router is at the end of file to capture all routes

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== PARTNER PORTAL ====================

PARTNER_JWT_SECRET = JWT_SECRET + "_partner"

def create_partner_token(partner_id: str, username: str):
    return jwt.encode(
        {"partner_id": partner_id, "username": username, "exp": datetime.now(timezone.utc) + timedelta(days=7)},
        PARTNER_JWT_SECRET, algorithm="HS256"
    )

async def verify_partner_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, PARTNER_JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Partner token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid partner token")


def get_pay_period(dt=None):
    """Returns (start_date_str, end_date_str, label) for the current pay period."""
    dt = dt or datetime.now(timezone.utc)
    if dt.day <= 15:
        start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = dt.replace(day=15, hour=23, minute=59, second=59, microsecond=0)
        label = f"{dt.strftime('%b')} 1-15"
    else:
        import calendar
        last_day = calendar.monthrange(dt.year, dt.month)[1]
        start = dt.replace(day=16, hour=0, minute=0, second=0, microsecond=0)
        end = dt.replace(day=last_day, hour=23, minute=59, second=59, microsecond=0)
        label = f"{dt.strftime('%b')} 16-{last_day}"
    return start.isoformat(), end.isoformat(), label


# --- Partner Auth ---

@api_router.post("/partners/login")
async def partner_login(body: dict):
    username = body.get("username", "").strip()
    password = body.get("password", "")
    partner = await db.partners.find_one({"username": username, "isActive": True}, {"_id": 0})
    if not partner:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    from passlib.hash import bcrypt
    if not bcrypt.verify(password, partner["passwordHash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_partner_token(partner["partnerId"], partner["username"])
    return {
        "token": token,
        "partner": {
            "partnerId": partner["partnerId"],
            "username": partner["username"],
            "name": partner["name"],
            "promoCode": partner["promoCode"],
            "commissionRate": partner.get("commissionRate", 0.20),
        }
    }


# --- Partner Dashboard ---

@api_router.get("/partners/dashboard")
async def partner_dashboard(partner=Depends(verify_partner_token)):
    pid = partner["partner_id"]
    p = await db.partners.find_one({"partnerId": pid}, {"_id": 0})
    if not p:
        raise HTTPException(status_code=404, detail="Partner not found")

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    period_start, period_end, period_label = get_pay_period(now)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()

    # Commission stats
    all_commissions = await db.partner_commissions.find({"partnerId": pid}, {"_id": 0}).to_list(10000)
    total_revenue = sum(c.get("commissionableAmount", 0) for c in all_commissions)
    total_commission = sum(c.get("commissionEarned", 0) for c in all_commissions)
    total_orders = len(all_commissions)

    daily_commissions = [c for c in all_commissions if c.get("createdAt", "") >= today_start]
    daily_revenue = sum(c.get("commissionableAmount", 0) for c in daily_commissions)
    daily_commission = sum(c.get("commissionEarned", 0) for c in daily_commissions)

    period_commissions = [c for c in all_commissions if period_start <= c.get("createdAt", "") <= period_end]
    period_revenue = sum(c.get("commissionableAmount", 0) for c in period_commissions)
    period_commission = sum(c.get("commissionEarned", 0) for c in period_commissions)

    monthly_commissions = [c for c in all_commissions if c.get("createdAt", "") >= month_start]
    monthly_revenue = sum(c.get("commissionableAmount", 0) for c in monthly_commissions)
    monthly_commission = sum(c.get("commissionEarned", 0) for c in monthly_commissions)

    # Click stats
    total_clicks = await db.partner_clicks.count_documents({"partnerId": pid})
    daily_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": today_start}})
    period_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": period_start, "$lte": period_end}})
    monthly_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": month_start}})

    # Payout history
    payouts = await db.partner_payouts.find({"partnerId": pid}, {"_id": 0}).sort("createdAt", -1).to_list(20)

    return {
        "partner": {
            "name": p["name"],
            "username": p["username"],
            "promoCode": p["promoCode"],
            "commissionRate": p.get("commissionRate", 0.20),
            "paymentMethod": p.get("paymentMethod"),
            "paymentHandle": p.get("paymentHandle"),
        },
        "stats": {
            "totalRevenue": round(total_revenue, 2),
            "totalCommission": round(total_commission, 2),
            "totalOrders": total_orders,
            "totalClicks": total_clicks,
            "daily": {"revenue": round(daily_revenue, 2), "commission": round(daily_commission, 2), "orders": len(daily_commissions), "clicks": daily_clicks},
            "payPeriod": {"revenue": round(period_revenue, 2), "commission": round(period_commission, 2), "orders": len(period_commissions), "clicks": period_clicks, "label": period_label},
            "monthly": {"revenue": round(monthly_revenue, 2), "commission": round(monthly_commission, 2), "orders": len(monthly_commissions), "clicks": monthly_clicks},
        },
        "payouts": payouts,
    }


@api_router.get("/partners/buyers")
async def partner_buyers(partner=Depends(verify_partner_token)):
    pid = partner["partner_id"]
    p = await db.partners.find_one({"partnerId": pid}, {"_id": 0})
    if not p:
        raise HTTPException(status_code=404, detail="Partner not found")

    commissions = await db.partner_commissions.find({"partnerId": pid}, {"_id": 0}).sort("createdAt", -1).to_list(500)

    buyers = {}
    for c in commissions:
        email = c.get("customerEmail", "")
        if email not in buyers:
            customer = await db.customers.find_one({"email": email}, {"_id": 0, "email": 1, "firstName": 1, "lastName": 1, "loyaltyPoints": 1, "lifetimePoints": 1})
            if customer:
                config = await get_loyalty_settings()
                tiers = config.get("tiers", DEFAULT_TIERS)
                tier = tiers[0]
                for t in tiers:
                    if customer.get("lifetimePoints", 0) >= t.get("minPoints", 0):
                        tier = t
                buyers[email] = {
                    "email": email,
                    "name": f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip(),
                    "loyaltyPoints": customer.get("loyaltyPoints", 0),
                    "lifetimePoints": customer.get("lifetimePoints", 0),
                    "tier": tier["name"],
                    "tierColor": tier["color"],
                    "totalSpent": 0,
                    "orders": 0,
                }
        if email in buyers:
            buyers[email]["totalSpent"] += c.get("commissionableAmount", 0)
            buyers[email]["orders"] += 1

    return {"buyers": list(buyers.values())}


@api_router.put("/partners/payment-method")
async def partner_update_payment(body: dict, partner=Depends(verify_partner_token)):
    pid = partner["partner_id"]
    method = body.get("paymentMethod", "")
    handle = body.get("paymentHandle", "")
    if method not in ("cashapp", "paypal", "zelle"):
        raise HTTPException(status_code=400, detail="Invalid payment method. Choose cashapp, paypal, or zelle.")
    await db.partners.update_one(
        {"partnerId": pid},
        {"$set": {"paymentMethod": method, "paymentHandle": handle, "updatedAt": datetime.now(timezone.utc).isoformat()}}
    )
    return {"success": True, "paymentMethod": method, "paymentHandle": handle}


@api_router.post("/partners/support-email")
async def partner_support_email(body: dict, partner=Depends(verify_partner_token)):
    pid = partner["partner_id"]
    p = await db.partners.find_one({"partnerId": pid}, {"_id": 0})
    subject = body.get("subject", "Partner Support Request")
    message = body.get("message", "")
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")

    html = f"""<div style="font-family:monospace;background:#0A0A0A;color:#fff;padding:20px;max-width:500px">
        <h2 style="color:#FF3B30">Partner Support Request</h2>
        <p style="color:#A1A1AA;font-size:12px">From: <strong style="color:#fff">{p.get('name')} ({p.get('username')})</strong></p>
        <p style="color:#A1A1AA;font-size:12px">Promo Code: <strong style="color:#FFD700">{p.get('promoCode')}</strong></p>
        <p style="color:#A1A1AA;font-size:12px">Subject: {subject}</p>
        <div style="background:#111;padding:12px;margin:12px 0;border:1px solid #333;color:#fff;font-size:13px">{message}</div>
    </div>"""
    try:
        _send_email("support@redpep.shop", f"[Partner] {subject} - {p.get('name')}", html)
        return {"success": True, "message": "Support email sent"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- Partner Click Tracking ---

@api_router.post("/partners/track-click")
async def track_partner_click(body: dict, request: Request):
    """Track when a partner's promo code is applied."""
    promo_code = body.get("promoCode", "").upper()
    partner = await db.partners.find_one({"promoCode": promo_code, "isActive": True}, {"_id": 0})
    if not partner:
        return {"tracked": False}
    client_ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()
    await db.partner_clicks.insert_one({
        "partnerId": partner["partnerId"],
        "promoCode": promo_code,
        "ip_address": client_ip,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })
    return {"tracked": True}


# --- Admin Partner Management ---

@api_router.get("/admin/partners")
async def admin_list_partners(username: str = Depends(verify_token)):
    partners = await db.partners.find({}, {"_id": 0, "passwordHash": 0}).sort("createdAt", -1).to_list(200)
    for p in partners:
        p["totalCommission"] = 0
        p["totalOrders"] = 0
        commissions = await db.partner_commissions.find({"partnerId": p["partnerId"]}, {"_id": 0, "commissionEarned": 1}).to_list(10000)
        p["totalCommission"] = round(sum(c.get("commissionEarned", 0) for c in commissions), 2)
        p["totalOrders"] = len(commissions)
    return {"partners": partners}


@api_router.post("/admin/partners")
async def admin_create_partner(body: dict, username: str = Depends(verify_token)):
    from passlib.hash import bcrypt
    partner_username = body.get("username", "").strip().lower()
    password = body.get("password", "")
    name = body.get("name", "").strip()
    promo_code = body.get("promoCode", "").strip().upper()
    commission_rate = body.get("commissionRate", 0.20)

    if not all([partner_username, password, name, promo_code]):
        raise HTTPException(status_code=400, detail="All fields required: username, password, name, promoCode")

    existing = await db.partners.find_one({"$or": [{"username": partner_username}, {"promoCode": promo_code}]})
    if existing:
        raise HTTPException(status_code=400, detail="Username or promo code already exists")

    partner_id = str(uuid.uuid4())[:12]
    await db.partners.insert_one({
        "partnerId": partner_id,
        "username": partner_username,
        "passwordHash": bcrypt.hash(password),
        "name": name,
        "promoCode": promo_code,
        "commissionRate": commission_rate,
        "isActive": True,
        "paymentMethod": None,
        "paymentHandle": None,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    # Auto-create a promo code in the system if it doesn't exist
    existing_promo = await db.promo_codes.find_one({"code": promo_code})
    if not existing_promo:
        await db.promo_codes.insert_one({
            "code": promo_code,
            "discountType": "percentage",
            "discountValue": 0,
            "minOrder": 0,
            "maxUses": 0,
            "usedCount": 0,
            "isActive": True,
            "isPartnerCode": True,
            "partnerId": partner_id,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })

    return {"success": True, "partnerId": partner_id, "promoCode": promo_code}


@api_router.put("/admin/partners/{partner_id}")
async def admin_update_partner(partner_id: str, body: dict, username: str = Depends(verify_token)):
    update = {}
    if "name" in body: update["name"] = body["name"]
    if "commissionRate" in body: update["commissionRate"] = body["commissionRate"]
    if "isActive" in body: update["isActive"] = body["isActive"]
    if "password" in body and body["password"]:
        from passlib.hash import bcrypt
        update["passwordHash"] = bcrypt.hash(body["password"])
    update["updatedAt"] = datetime.now(timezone.utc).isoformat()
    await db.partners.update_one({"partnerId": partner_id}, {"$set": update})
    return {"success": True}


@api_router.delete("/admin/partners/{partner_id}")
async def admin_delete_partner(partner_id: str, username: str = Depends(verify_token)):
    partner = await db.partners.find_one({"partnerId": partner_id}, {"_id": 0})
    if partner:
        await db.partners.delete_one({"partnerId": partner_id})
        await db.promo_codes.delete_one({"code": partner["promoCode"], "isPartnerCode": True})
    return {"success": True}


@api_router.post("/admin/partners/{partner_id}/mark-paid")
async def admin_mark_partner_paid(partner_id: str, body: dict, username: str = Depends(verify_token)):
    period_label = body.get("periodLabel", "")
    period_start = body.get("periodStart", "")
    period_end = body.get("periodEnd", "")
    amount = body.get("amount", 0)
    await db.partner_payouts.insert_one({
        "partnerId": partner_id,
        "periodLabel": period_label,
        "periodStart": period_start,
        "periodEnd": period_end,
        "amount": round(amount, 2),
        "status": "paid",
        "paidBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })
    return {"success": True}


@api_router.get("/admin/partners/{partner_id}/detail")
async def admin_partner_detail(partner_id: str, username: str = Depends(verify_token)):
    p = await db.partners.find_one({"partnerId": partner_id}, {"_id": 0, "passwordHash": 0})
    if not p:
        raise HTTPException(status_code=404, detail="Partner not found")

    commissions = await db.partner_commissions.find({"partnerId": partner_id}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    payouts = await db.partner_payouts.find({"partnerId": partner_id}, {"_id": 0}).sort("createdAt", -1).to_list(50)

    now = datetime.now(timezone.utc)
    period_start, period_end, period_label = get_pay_period(now)
    period_commissions = [c for c in commissions if period_start <= c.get("createdAt", "") <= period_end]
    period_total = round(sum(c.get("commissionEarned", 0) for c in period_commissions), 2)

    return {
        "partner": p,
        "commissions": commissions[:100],
        "payouts": payouts,
        "currentPeriod": {"label": period_label, "start": period_start, "end": period_end, "commission": period_total},
    }



# Include router (must be after ALL route definitions)
app.include_router(api_router)


@app.on_event("startup")
async def startup_tasks():
    # Process pending referral rewards on startup
    try:
        issued = await check_and_issue_rewards(db)
        if issued:
            logger.info(f"Issued {issued} referral rewards on startup")
    except Exception as e:
        logger.error(f"Error processing referral rewards: {e}")


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
