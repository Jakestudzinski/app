from fastapi import APIRouter, HTTPException, Depends, Query
from database import db
from auth import verify_token, create_token, ADMIN_USERNAME, ADMIN_PASSWORD, hash_password, generate_2fa_code, store_2fa_code, verify_2fa_code, ADMIN_2FA_EMAIL
from models import (
    AdminLoginRequest, TrackingRequest, OrderStatusUpdate, AdminNoteRequest,
    EmailBlastRequest, EmailTemplateRequest, PromoCodeRequest, BanIPRequest,
    LoyaltySettingsRequest, LoyaltyAdjustRequest, GenerateWinnerCodeRequest,
)
from helpers import (
    get_loyalty_settings, get_customer_tier, get_current_contest_cycle,
    get_pay_period, DEFAULT_TIERS,
)
from email_service import (
    send_order_confirmation, send_tracking_email, send_blast_email,
    send_abandoned_cart_email, _send_email, send_refund_email,
)
from referral_service import (
    check_and_issue_rewards, send_referral_program_notification,
)
from seed_export import export_seed_data
from datetime import datetime, timezone, timedelta
import uuid
import asyncio
import os
import logging
import pymongo

logger = logging.getLogger(__name__)
router = APIRouter()


# --- Admin Auth ---

@router.post("/admin/login")
async def admin_login(request: AdminLoginRequest):
    """Step 1: Verify username + password, then send 2FA code to admin email."""
    # Check password from DB first, fallback to .env
    admin_creds = await db.app_settings.find_one({"key": "admin_credentials"}, {"_id": 0})
    if admin_creds:
        stored_hash = admin_creds.get("passwordHash", "")
        valid = request.username == ADMIN_USERNAME and hash_password(request.password) == stored_hash
    else:
        valid = request.username == ADMIN_USERNAME and request.password == ADMIN_PASSWORD

    if not valid:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Generate and send 2FA code
    code = generate_2fa_code()
    store_2fa_code(request.username, code)

    from email_service import _send_email
    _send_email(ADMIN_2FA_EMAIL, f"Red Pepper Labs Admin Login Code: {code}",
        f"""<div style="font-family:Arial,sans-serif;max-width:400px;margin:0 auto;background:#0A0A0A;color:#fff;padding:32px;">
            <h2 style="color:#FF3B30;margin:0 0 16px;">Admin Login Code</h2>
            <div style="background:#111;border:2px solid #FF3B30;padding:24px;text-align:center;margin-bottom:16px;">
                <p style="font-size:36px;font-weight:bold;letter-spacing:8px;margin:0;color:#fff;">{code}</p>
            </div>
            <p style="color:#A1A1AA;font-size:12px;margin:0;">This code expires in 10 minutes. If you didn't request this, ignore this email.</p>
        </div>""")

    return {"success": True, "requires2FA": True, "message": "Verification code sent to admin email"}


@router.post("/admin/verify-2fa")
async def admin_verify_2fa(body: dict):
    """Step 2: Verify 2FA code and return JWT token."""
    code = body.get("code", "").strip()
    username = verify_2fa_code(code)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired code")
    token = create_token(username)
    return {"success": True, "token": token}


@router.get("/admin/verify")
async def verify_admin(username: str = Depends(verify_token)):
    return {"success": True, "username": username}


@router.post("/admin/change-password")
async def admin_change_password(body: dict, username: str = Depends(verify_token)):
    """Change admin password. Requires current password verification."""
    current_pw = body.get("currentPassword", "")
    new_pw = body.get("newPassword", "")
    if not current_pw or not new_pw:
        raise HTTPException(status_code=400, detail="Current and new password required")
    if len(new_pw) < 8:
        raise HTTPException(status_code=400, detail="New password must be at least 8 characters")

    # Verify current password
    admin_creds = await db.app_settings.find_one({"key": "admin_credentials"}, {"_id": 0})
    if admin_creds:
        if hash_password(current_pw) != admin_creds.get("passwordHash"):
            raise HTTPException(status_code=401, detail="Current password is incorrect")
    else:
        if current_pw != ADMIN_PASSWORD:
            raise HTTPException(status_code=401, detail="Current password is incorrect")

    # Save new password hash to DB
    await db.app_settings.update_one(
        {"key": "admin_credentials"},
        {"$set": {
            "key": "admin_credentials",
            "passwordHash": hash_password(new_pw),
            "updatedAt": datetime.now(timezone.utc).isoformat(),
        }},
        upsert=True,
    )
    from seed_export import export_seed_data
    await export_seed_data(db)
    return {"success": True, "message": "Password updated successfully"}


@router.post("/admin/wc-config")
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


@router.get("/admin/wc-status")
async def admin_wc_status(username: str = Depends(verify_token)):
    """Diagnostic: check WooCommerce API connectivity with both credential sets."""
    import asyncio
    from woocommerce_service import check_wc_connection
    wc_settings = await db.app_settings.find_one({"key": "wc_config"}, {"_id": 0})
    wc_db_config = wc_settings.get("config") if wc_settings else None
    result = await asyncio.get_event_loop().run_in_executor(None, check_wc_connection, wc_db_config)
    return {"success": True, "credentials": result}


@router.post("/admin/export-data")
async def admin_export_data(username: str = Depends(verify_token)):
    """Manually trigger a full data export to seed_data.json. Run this BEFORE every deployment."""
    await export_seed_data(db)
    # Count what was exported
    import json
    with open("/app/backend/seed_data.json") as f:
        seed = json.load(f)
    summary = {k: len(v) for k, v in seed.items() if isinstance(v, list)}
    return {"success": True, "message": "All data exported to seed_data.json", "collections": summary}



# --- Admin: Visitors ---

@router.get("/admin/visitors")
async def admin_get_visitors(username: str = Depends(verify_token)):
    """Visitor analytics: total unique, today, this week, this month, with comparisons."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    yesterday = (now - timedelta(days=1)).strftime("%Y-%m-%d")

    week_start = (now - timedelta(days=now.weekday())).strftime("%Y-%m-%d")
    prev_week_start = (now - timedelta(days=now.weekday() + 7)).strftime("%Y-%m-%d")
    prev_week_end = (now - timedelta(days=now.weekday() + 1)).strftime("%Y-%m-%d")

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

    async def top_state(date_filter):
        pipeline = [
            {"$match": {**date_filter, "geo.region": {"$exists": True, "$ne": ""}}},
            {"$group": {"_id": "$geo.region", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 1},
        ]
        result = await db.visitor_logs.aggregate(pipeline).to_list(1)
        return result[0]["_id"] if result else None

    top_state_today = await top_state({"date": today})
    top_state_week = await top_state({"date": {"$gte": week_start}})
    top_state_month = await top_state({"date": {"$gte": month_start}})

    return {
        "totalUnique": total_unique, "totalHits": total_hits,
        "today": today_count, "todayHits": today_hits,
        "yesterday": yesterday_count, "yesterdayHits": yesterday_hits,
        "thisWeek": week_count, "thisWeekHits": week_hits,
        "prevWeek": prev_week_count, "prevWeekHits": prev_week_hits,
        "thisMonth": month_count, "thisMonthHits": month_hits,
        "prevMonth": prev_month_count, "prevMonthHits": prev_month_hits,
        "topStateToday": top_state_today,
        "topStateWeek": top_state_week,
        "topStateMonth": top_state_month,
    }


@router.get("/admin/visitor-log")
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


HIDDEN_IPS = {"70.126.21.249"}


@router.get("/admin/visitor-ips")
async def admin_get_visitor_ips(username: str = Depends(verify_token)):
    """Get individual visitor IPs with geolocation, hit counts, timestamps."""
    pipeline = [
        {"$match": {"ip": {"$nin": list(HIDDEN_IPS)}}},
        {"$sort": {"lastVisit": -1}},
        {"$group": {
            "_id": "$ip",
            "totalHits": {"$sum": "$hits"},
            "firstSeen": {"$min": "$date"},
            "lastSeen": {"$max": "$date"},
            "lastVisit": {"$max": "$lastVisit"},
            "daysActive": {"$addToSet": "$date"},
            "geo": {"$first": "$geo"},
            "allDobs": {"$push": "$dob"},
        }},
        {"$project": {
            "_id": 0,
            "ip": "$_id",
            "totalHits": 1,
            "firstSeen": 1,
            "lastSeen": 1,
            "lastVisit": 1,
            "daysActive": {"$size": "$daysActive"},
            "geo": 1,
            "dob": {
                "$arrayElemAt": [
                    {"$filter": {"input": "$allDobs", "cond": {"$and": [{"$ne": ["$$this", None]}, {"$ne": ["$$this", ""]}]}}},
                    0
                ]
            },
        }},
        {"$sort": {"lastVisit": -1}},
        {"$limit": 200},
    ]
    visitors = await db.visitor_logs.aggregate(pipeline).to_list(200)

    # Calculate average age from visitors with DOB
    ages = []
    now = datetime.now(timezone.utc)
    for v in visitors:
        dob = v.get("dob")
        if dob:
            try:
                birth = datetime.fromisoformat(dob).replace(tzinfo=timezone.utc)
                age = (now - birth).days // 365
                if 0 < age < 120:
                    ages.append(age)
            except Exception:
                pass
    avg_age = round(sum(ages) / len(ages), 1) if ages else None

    return {"visitors": visitors, "averageAge": avg_age, "ageCount": len(ages)}


@router.delete("/admin/orders/{order_id}")
async def admin_delete_order(order_id: str, username: str = Depends(verify_token)):
    """Delete an order (typically pending/unpaid orders)."""
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    # Delete the order
    await db.orders.delete_one({"orderId": order_id})
    # Clean up related partner commission if pending
    if order.get("partnerCommissionPending"):
        await db.partner_commissions.delete_many({"orderId": order_id})
    return {"success": True}


# --- Admin: Stock & Inventory ---

@router.get("/admin/stock")
async def admin_get_stock(username: str = Depends(verify_token)):
    items = await db.product_stock.find({}, {"_id": 0}).to_list(100)
    stock = {}
    low_stock = {}
    quantities = {}
    restock_dates = {}
    variant_stock = {}
    for item in items:
        pid = item["productId"]
        stock[pid] = item["inStock"]
        low_stock[pid] = item.get("lowStock", False)
        if "quantity" in item:
            quantities[pid] = item["quantity"]
        if item.get("restockDate"):
            restock_dates[pid] = item["restockDate"]
        vs = {}
        if "individualInStock" in item:
            vs["individualInStock"] = item["individualInStock"]
        if "bulkInStock" in item:
            vs["bulkInStock"] = item["bulkInStock"]
        if vs:
            variant_stock[pid] = vs
    return {"stock": stock, "lowStock": low_stock, "quantities": quantities, "restockDates": restock_dates, "variantStock": variant_stock}


@router.get("/admin/pricing")
async def admin_get_pricing(username: str = Depends(verify_token)):
    items = await db.product_pricing.find({}, {"_id": 0}).to_list(200)
    return {"pricing": {item["productId"]: item for item in items}}


@router.post("/admin/pricing/{product_id}")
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
    await export_seed_data(db)
    return {"success": True, "productId": product_id}


@router.post("/admin/stock/{product_id}")
async def admin_toggle_stock(product_id: str, body: dict, username: str = Depends(verify_token)):
    in_stock = body.get("inStock", True)
    low_stock = body.get("lowStock", False)
    update_fields = {
        "inStock": in_stock,
        "lowStock": low_stock,
        "updatedAt": datetime.now(timezone.utc).isoformat(),
    }
    # Per-variant stock: individualInStock / bulkInStock
    if "individualInStock" in body:
        update_fields["individualInStock"] = body["individualInStock"]
    if "bulkInStock" in body:
        update_fields["bulkInStock"] = body["bulkInStock"]
    if "quantity" in body:
        update_fields["quantity"] = body["quantity"]
    if "restockDate" in body:
        update_fields["restockDate"] = body["restockDate"]
    elif not in_stock and "restockDate" not in body:
        pass
    await db.product_stock.update_one(
        {"productId": product_id},
        {"$set": update_fields},
        upsert=True,
    )
    await export_seed_data(db)
    return {"success": True, "productId": product_id, "inStock": in_stock, "lowStock": low_stock}


@router.get("/admin/inventory/projections")
async def admin_inventory_projections(username: str = Depends(verify_token)):
    now = datetime.now(timezone.utc)
    thirty_days_ago = (now - timedelta(days=30)).isoformat()

    orders = await db.orders.find(
        {"createdAt": {"$gte": thirty_days_ago}},
        {"_id": 0, "items": 1, "createdAt": 1}
    ).to_list(1000)

    sales = {}
    for order in orders:
        for item in (order.get("items") or []):
            pid = item.get("id") or item.get("productId", "")
            qty = item.get("quantity", 1)
            if item.get("isBulk"):
                qty = item.get("bulkQuantity", qty)
            sales[pid] = sales.get(pid, 0) + qty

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


@router.post("/admin/inventory/{product_id}")
async def admin_update_inventory(product_id: str, body: dict, username: str = Depends(verify_token)):
    quantity = body.get("quantity", 0)
    await db.product_stock.update_one(
        {"productId": product_id},
        {"$set": {"quantity": quantity, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "productId": product_id, "quantity": quantity}


# --- Admin: Products CRUD ---

@router.get("/admin/products")
async def admin_get_products(username: str = Depends(verify_token)):
    products = await db.custom_products.find({}, {"_id": 0}).to_list(200)
    return {"products": products}


@router.post("/admin/products")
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
    await export_seed_data(db)
    return {"success": True, "product": {k: v for k, v in product.items() if k != "_id"}}


@router.put("/admin/products/{product_id}")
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
    await export_seed_data(db)
    return {"success": True, "productId": product_id}


@router.delete("/admin/products/{product_id}")
async def admin_delete_product(product_id: str, username: str = Depends(verify_token)):
    result = await db.custom_products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    await export_seed_data(db)
    return {"success": True, "productId": product_id}


# --- Admin: Orders ---

@router.get("/admin/orders")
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



@router.get("/admin/google-clicks")
async def admin_google_clicks(username: str = Depends(verify_token)):
    """Get Google click stats for today and this month."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    month_start = now.strftime("%Y-%m-01")

    today_clicks = await db.google_clicks.count_documents({"date": today})
    month_pipeline = [
        {"$match": {"date": {"$gte": month_start}}},
        {"$group": {"_id": None, "total": {"$sum": "$count"}}},
    ]
    month_result = await db.google_clicks.aggregate(month_pipeline).to_list(1)
    month_clicks = month_result[0]["total"] if month_result else 0

    # Also count unique daily entries this month
    daily_pipeline = [
        {"$match": {"date": {"$gte": month_start}}},
        {"$group": {"_id": "$date", "clicks": {"$sum": "$count"}}},
        {"$sort": {"_id": -1}},
        {"$limit": 30},
    ]
    daily = await db.google_clicks.aggregate(daily_pipeline).to_list(30)

    return {
        "today": today_clicks,
        "month": month_clicks,
        "daily": [{"date": d["_id"], "clicks": d["clicks"]} for d in daily],
    }


@router.get("/admin/orders/{order_id}")
async def admin_get_order(order_id: str, username: str = Depends(verify_token)):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch("/admin/orders/{order_id}/status")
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

    # If marking as paid, also process partner commission if pending + send BTC confirmation email
    if body.paymentStatus == "paid":
        order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
        if order:
            # Send BTC payment confirmed email
            from email_service import send_btc_confirmed_email
            asyncio.get_event_loop().run_in_executor(None, send_btc_confirmed_email, order)

            # Process partner commission
            if order.get("partnerCommissionPending") and order.get("partnerId"):
                commissionable_amount = round(order.get("total", 0) + order.get("loyaltyDiscount", 0), 2)
                commission_rate = order.get("partnerCommissionRate", 0.20)
                commission_earned = round(commissionable_amount * commission_rate, 2)
                customer_email = order.get("customer", {}).get("email", "").lower()
                await db.partner_commissions.insert_one({
                    "partnerId": order["partnerId"],
                    "orderId": order["orderId"],
                    "customerEmail": customer_email,
                    "orderTotal": round(order.get("total", 0), 2),
                    "loyaltyPointsValue": order.get("loyaltyDiscount", 0),
                    "commissionableAmount": commissionable_amount,
                    "commissionRate": commission_rate,
                    "commissionEarned": commission_earned,
                    "createdAt": datetime.now(timezone.utc).isoformat(),
                })
                await db.orders.update_one(
                    {"orderId": order_id},
                    {"$set": {
                        "partnerCommission": commission_earned,
                        "partnerCommissionPending": False,
                    }}
                )

    await export_seed_data(db)
    return {"success": True}


@router.post("/admin/orders/{order_id}/tracking")
async def admin_add_tracking(order_id: str, body: dict, username: str = Depends(verify_token)):
    """Add a shipment (full or partial) with tracking info and send email."""
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    carrier = body.get("carrier", "USPS")
    tracking_number = body.get("trackingNumber", "")
    shipped_items = body.get("items", [])  # list of {productId, name, dosage, quantity}

    if not carrier or not tracking_number:
        raise HTTPException(status_code=400, detail="Carrier and tracking number required")

    # Build shipment record
    shipments = order.get("shipments", [])
    shipment_num = len(shipments) + 1
    shipment = {
        "id": f"SH-{shipment_num}",
        "carrier": carrier,
        "trackingNumber": tracking_number,
        "items": shipped_items,
        "shippedAt": datetime.now(timezone.utc).isoformat(),
        "shippedBy": username,
    }
    shipments.append(shipment)

    # Check if all items have been shipped
    all_order_items = order.get("items", [])
    total_order_qty = sum(i.get("quantity", 1) for i in all_order_items)
    total_shipped_qty = sum(
        sum(i.get("quantity", 1) for i in s.get("items", []))
        for s in shipments
    )
    # If no items specified in any shipment, treat the first shipment as full
    if total_shipped_qty == 0 and len(shipments) == 1:
        new_status = "shipped"
    elif total_shipped_qty >= total_order_qty:
        new_status = "shipped"
    else:
        new_status = "partially_shipped"

    update = {
        "shipments": shipments,
        "trackingNumber": tracking_number,
        "carrier": carrier,
        "status": new_status,
    }
    await db.orders.update_one({"orderId": order_id}, {"$set": update})

    # Send tracking email
    shipment_label = f"{shipment_num} of {len(all_order_items)}" if shipped_items else ""
    order["trackingNumber"] = tracking_number
    order["carrier"] = carrier
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, send_tracking_email, order, tracking_number, carrier, shipped_items, shipment_label)

    return {"success": True, "message": f"Shipment #{shipment_num} added and email sent", "shipment": shipment, "orderStatus": new_status}


@router.post("/admin/orders/{order_id}/resend-confirmation")
async def admin_resend_confirmation(order_id: str, username: str = Depends(verify_token)):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, send_order_confirmation, order)

    if result:
        return {"success": True, "message": "Confirmation email resent"}
    raise HTTPException(status_code=500, detail="Failed to send email")


@router.post("/admin/orders/{order_id}/notes")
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


@router.post("/admin/orders/{order_id}/refund")
async def admin_issue_refund(order_id: str, body: dict, username: str = Depends(verify_token)):
    """Issue a partial or full refund through WooCommerce."""
    from woocommerce_service import create_wc_refund

    amount = body.get("amount")
    refund_type = body.get("type", "full")  # "full" or "partial"
    reason = body.get("reason", "")

    if not amount or float(amount) <= 0:
        raise HTTPException(status_code=400, detail="Invalid refund amount")

    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    amount = float(amount)
    if amount > order.get("total", 0):
        raise HTTPException(status_code=400, detail="Refund amount exceeds order total")

    # Check for existing refunds
    existing_refunds = order.get("refunds", [])
    total_refunded = sum(r.get("amount", 0) for r in existing_refunds)
    if total_refunded + amount > order.get("total", 0):
        raise HTTPException(status_code=400, detail=f"Total refunds (${total_refunded + amount:.2f}) would exceed order total (${order['total']:.2f})")

    # Attempt WooCommerce refund if WC order ID exists
    wc_result = None
    wc_order_id = order.get("wcOrderId")
    if wc_order_id:
        wc_config = await db.settings.find_one({"key": "woocommerce"}, {"_id": 0})
        wc_result = create_wc_refund(wc_order_id, amount, reason, wc_config)

    refund_record = {
        "id": str(uuid.uuid4()),
        "amount": amount,
        "type": refund_type,
        "reason": reason,
        "issuedBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "wcRefundId": wc_result.get("refund_id") if wc_result and "refund_id" in wc_result else None,
        "wcError": wc_result.get("error") if wc_result and "error" in wc_result else None,
        "status": "completed" if (wc_result and "refund_id" in wc_result) else ("failed_wc" if wc_result and "error" in wc_result else "recorded"),
    }

    # Update order
    new_total_refunded = total_refunded + amount
    payment_status = "refunded" if new_total_refunded >= order.get("total", 0) else "partial_refund"

    await db.orders.update_one(
        {"orderId": order_id},
        {
            "$push": {"refunds": refund_record},
            "$set": {
                "paymentStatus": payment_status,
                "totalRefunded": new_total_refunded,
                "updatedAt": datetime.now(timezone.utc).isoformat(),
            },
        }
    )

    # Send refund notification email to customer
    try:
        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, send_refund_email, order, amount, reason)
    except Exception as e:
        logger.error(f"Failed to send refund email for order {order_id}: {e}")

    return {
        "success": True,
        "refund": refund_record,
        "totalRefunded": new_total_refunded,
        "paymentStatus": payment_status,
    }


@router.get("/admin/woocommerce/balance")
async def admin_woocommerce_balance(username: str = Depends(verify_token)):
    """Get WooCommerce payments overview: total collected, refunds, net balance."""
    # Total revenue from paid orders
    revenue_pipeline = [
        {"$match": {"paymentStatus": "paid"}},
        {"$group": {"_id": None, "total": {"$sum": "$total"}, "count": {"$sum": 1}}},
    ]
    revenue_result = await db.orders.aggregate(revenue_pipeline).to_list(1)
    total_collected = revenue_result[0]["total"] if revenue_result else 0
    paid_order_count = revenue_result[0]["count"] if revenue_result else 0

    # Total refunds
    refund_pipeline = [
        {"$match": {"refunds": {"$exists": True, "$ne": []}}},
        {"$unwind": "$refunds"},
        {"$group": {"_id": None, "total": {"$sum": "$refunds.amount"}, "count": {"$sum": 1}}},
    ]
    refund_result = await db.orders.aggregate(refund_pipeline).to_list(1)
    total_refunded = refund_result[0]["total"] if refund_result else 0
    refund_count = refund_result[0]["count"] if refund_result else 0

    # Pending orders (unpaid)
    pending_pipeline = [
        {"$match": {"paymentStatus": {"$in": ["unpaid", "pending"]}}},
        {"$group": {"_id": None, "total": {"$sum": "$total"}, "count": {"$sum": 1}}},
    ]
    pending_result = await db.orders.aggregate(pending_pipeline).to_list(1)
    total_pending = pending_result[0]["total"] if pending_result else 0
    pending_count = pending_result[0]["count"] if pending_result else 0

    net_balance = round(total_collected - total_refunded, 2)

    return {
        "totalCollected": round(total_collected, 2),
        "paidOrders": paid_order_count,
        "totalRefunded": round(total_refunded, 2),
        "refundCount": refund_count,
        "netBalance": net_balance,
        "pendingTotal": round(total_pending, 2),
        "pendingCount": pending_count,
    }


@router.get("/admin/refunds/stats")
async def admin_refund_stats(username: str = Depends(verify_token)):
    """Get refund statistics."""
    pipeline = [
        {"$match": {"refunds": {"$exists": True, "$ne": []}}},
        {"$unwind": "$refunds"},
        {"$group": {
            "_id": None,
            "totalRefunds": {"$sum": 1},
            "totalAmount": {"$sum": "$refunds.amount"},
        }},
    ]
    result = await db.orders.aggregate(pipeline).to_list(1)
    stats = result[0] if result else {"totalRefunds": 0, "totalAmount": 0}
    return {
        "totalRefunds": stats.get("totalRefunds", 0),
        "totalAmount": round(stats.get("totalAmount", 0), 2),
    }


# --- Admin: Newsletter ---

@router.get("/admin/subscribers")
async def admin_get_subscribers(username: str = Depends(verify_token)):
    subscribers = await db.newsletter_subscribers.find({}, {"_id": 0}).sort("subscribed_at", -1).to_list(10000)
    active = [s for s in subscribers if s.get("is_active")]
    return {"total": len(subscribers), "active": len(active), "subscribers": subscribers}


# --- Admin: Contact messages ---

@router.get("/admin/messages")
async def admin_get_messages(username: str = Depends(verify_token)):
    messages = await db.contact_messages.find({}, {"_id": 0}).sort("createdAt", -1).to_list(1000)
    return {"count": len(messages), "messages": messages}


@router.delete("/admin/messages/{msg_id}")
async def admin_delete_message(msg_id: str, username: str = Depends(verify_token)):
    result = await db.contact_messages.delete_one({"id": msg_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"success": True}


@router.get("/admin/banned-ips")
async def admin_get_banned_ips(username: str = Depends(verify_token)):
    ips = await db.banned_ips.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    return {"bannedIps": ips}


@router.post("/admin/ban-ip")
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


@router.delete("/admin/banned-ips/{ban_id}")
async def admin_unban_ip(ban_id: str, username: str = Depends(verify_token)):
    result = await db.banned_ips.delete_one({"id": ban_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ban record not found")
    return {"success": True}


# --- Admin: Dashboard stats ---

@router.get("/admin/stats")
async def admin_get_stats(username: str = Depends(verify_token)):
    total_orders = await db.orders.count_documents({})
    pending_orders = await db.orders.count_documents({"status": "pending"})
    shipped_orders = await db.orders.count_documents({"status": "shipped"})
    completed_orders = await db.orders.count_documents({"status": "completed"})
    total_subscribers = await db.newsletter_subscribers.count_documents({"is_active": True})
    total_messages = await db.contact_messages.count_documents({"status": "new"})
    abandoned_carts = await db.abandoned_carts.count_documents({"status": "abandoned"})

    pipeline = [{"$match": {"paymentStatus": "paid"}}, {"$group": {"_id": None, "total": {"$sum": "$total"}}}]
    revenue_result = await db.orders.aggregate(pipeline).to_list(1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0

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

    total_loyalty_customers = await db.customers.count_documents({"loyaltyPoints": {"$gt": 0}})
    loyalty_pipeline = [{"$match": {"loyaltyPoints": {"$gt": 0}}}, {"$group": {"_id": None, "total": {"$sum": "$loyaltyPoints"}}}]
    loyalty_result = await db.customers.aggregate(loyalty_pipeline).to_list(1)
    total_loyalty_points = loyalty_result[0]["total"] if loyalty_result else 0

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

@router.get("/admin/analytics")
async def admin_get_analytics(username: str = Depends(verify_token)):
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

@router.post("/admin/email-blast")
async def admin_send_blast(body: EmailBlastRequest, username: str = Depends(verify_token)):
    subscribers = await db.newsletter_subscribers.find({"is_active": True}, {"_id": 0}).to_list(10000)
    emails = [s["email"] for s in subscribers]

    if not emails:
        raise HTTPException(status_code=400, detail="No active subscribers")

    blast_doc = {
        "id": str(uuid.uuid4()),
        "subject": body.subject,
        "recipientCount": len(emails),
        "sentBy": username,
        "sentAt": datetime.now(timezone.utc).isoformat(),
        "status": "sending",
    }
    await db.email_blasts.insert_one(blast_doc)

    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _send_blast_background, emails, body.subject, body.htmlBody, blast_doc["id"])

    return {"success": True, "recipientCount": len(emails), "message": f"Sending to {len(emails)} subscribers"}


def _send_blast_background(emails, subject, html_body, blast_id):
    sent = 0
    for email in emails:
        if send_blast_email(email, subject, html_body):
            sent += 1
    sync_client = pymongo.MongoClient(os.environ['MONGO_URL'])
    sync_db = sync_client[os.environ['DB_NAME']]
    sync_db.email_blasts.update_one({"id": blast_id}, {"$set": {"status": "sent", "sentCount": sent}})
    sync_client.close()


@router.get("/admin/email-blasts")
async def admin_get_blasts(username: str = Depends(verify_token)):
    blasts = await db.email_blasts.find({}, {"_id": 0}).sort("sentAt", -1).to_list(100)
    return {"blasts": blasts}


# --- Admin: Email templates ---

@router.get("/admin/email-templates")
async def admin_get_templates(username: str = Depends(verify_token)):
    templates = await db.email_templates.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    return {"templates": templates}


@router.post("/admin/email-templates")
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


@router.delete("/admin/email-templates/{template_id}")
async def admin_delete_template(template_id: str, username: str = Depends(verify_token)):
    result = await db.email_templates.delete_one({"id": template_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Template not found")
    return {"success": True}


# --- Admin: Promo codes ---

@router.get("/admin/promo-codes")
async def admin_get_promo_codes(username: str = Depends(verify_token)):
    codes = await db.promo_codes.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    for code in codes:
        orders = await db.orders.find(
            {"promoCode": code["code"], "paymentStatus": "paid"},
            {"_id": 0, "total": 1, "discount": 1, "orderId": 1}
        ).to_list(10000)
        code["salesCount"] = len(orders)
        code["totalRevenue"] = round(sum(o.get("total", 0) for o in orders), 2)
        code["totalDiscountGiven"] = round(sum(o.get("discount", 0) for o in orders), 2)
    return {"codes": codes}


@router.post("/admin/promo-codes")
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
    await export_seed_data(db)
    return {"success": True, "id": doc["id"]}


@router.delete("/admin/promo-codes/{code_id}")
async def admin_delete_promo_code(code_id: str, username: str = Depends(verify_token)):
    result = await db.promo_codes.delete_one({"id": code_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Promo code not found")
    await export_seed_data(db)
    return {"success": True}


@router.put("/admin/promo-codes/{code_id}")
async def admin_update_promo_code(code_id: str, body: dict, username: str = Depends(verify_token)):
    update = {}
    if "discountValue" in body:
        update["discountValue"] = body["discountValue"]
    if "discountType" in body:
        update["discountType"] = body["discountType"]
    if "minOrder" in body:
        update["minOrder"] = body["minOrder"]
    if "maxUses" in body:
        update["maxUses"] = body["maxUses"]
    if "expiresAt" in body:
        update["expiresAt"] = body["expiresAt"]
    if "isActive" in body:
        update["isActive"] = body["isActive"]
    if not update:
        raise HTTPException(status_code=400, detail="No fields to update")
    update["updatedAt"] = datetime.now(timezone.utc).isoformat()
    result = await db.promo_codes.update_one({"id": code_id}, {"$set": update})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Promo code not found")
    await export_seed_data(db)
    return {"success": True}



# --- Admin: Abandoned Carts ---

@router.get("/admin/abandoned-carts")
async def admin_get_abandoned_carts(username: str = Depends(verify_token)):
    carts = await db.abandoned_carts.find(
        {"status": "abandoned"},
        {"_id": 0}
    ).sort("updatedAt", -1).to_list(500)
    total_value = sum(c.get("subtotal", 0) for c in carts)
    return {"count": len(carts), "totalValue": round(total_value, 2), "carts": carts}


@router.post("/admin/abandoned-carts/{cart_id}/send-reminder")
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


@router.post("/admin/abandoned-carts/send-all-reminders")
async def admin_send_all_reminders(username: str = Depends(verify_token)):
    one_hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    one_day_ago = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    carts = await db.abandoned_carts.find({
        "status": "abandoned",
        "updatedAt": {"$lte": one_hour_ago},
        "$or": [
            {"lastReminderAt": {"$exists": False}},
            {"lastReminderAt": {"$lte": one_day_ago}},
        ],
        "reminderCount": {"$lt": 3},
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


@router.delete("/admin/abandoned-carts/{cart_id}")
async def admin_delete_abandoned_cart(cart_id: str, username: str = Depends(verify_token)):
    result = await db.abandoned_carts.delete_one({"id": cart_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Cart not found")
    return {"success": True}


# --- Admin: Reviews ---

@router.get("/admin/reviews")
async def admin_get_reviews(username: str = Depends(verify_token)):
    reviews = await db.reviews.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    settings = await db.app_settings.find_one({"key": "reviews_display"}, {"_id": 0})
    display_enabled = settings.get("enabled", True) if settings else True
    all_active = [r for r in reviews if r.get("status") == "active" and r.get("rating", 0) >= 3]
    ratings = [r["rating"] for r in all_active]
    avg = round(sum(ratings) / len(ratings), 1) if ratings else 0
    return {"reviews": reviews, "displayEnabled": display_enabled, "averageRating": avg}


@router.patch("/admin/reviews/{review_id}/toggle")
async def admin_toggle_review(review_id: str, username: str = Depends(verify_token)):
    review = await db.reviews.find_one({"id": review_id}, {"_id": 0})
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    new_status = "paused" if review["status"] == "active" else "active"
    await db.reviews.update_one({"id": review_id}, {"$set": {"status": new_status}})
    return {"success": True, "status": new_status}


@router.delete("/admin/reviews/{review_id}")
async def admin_delete_review(review_id: str, username: str = Depends(verify_token)):
    result = await db.reviews.delete_one({"id": review_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"success": True}


@router.patch("/admin/reviews/{review_id}/censor")
async def admin_censor_review(review_id: str, body: dict, username: str = Depends(verify_token)):
    """Censor a review's text (replace with admin-provided text or '[Censored]')."""
    new_text = body.get("text", "[Review removed for inappropriate content]")
    result = await db.reviews.update_one(
        {"id": review_id},
        {"$set": {"text": new_text, "censored": True, "censoredBy": username, "censoredAt": datetime.now(timezone.utc).isoformat()}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"success": True}



@router.post("/admin/reviews/toggle-display")
async def admin_toggle_reviews_display(body: dict, username: str = Depends(verify_token)):
    enabled = body.get("enabled", True)
    await db.app_settings.update_one(
        {"key": "reviews_display"},
        {"$set": {"enabled": enabled, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "enabled": enabled}


# --- Admin: Referral Program ---

@router.post("/admin/referral-program/toggle")
async def admin_toggle_referral_program(body: dict, username: str = Depends(verify_token)):
    enabled = body.get("enabled", False)
    await db.app_settings.update_one(
        {"key": "referral_program"},
        {"$set": {"enabled": enabled, "updatedAt": datetime.now(timezone.utc).isoformat(), "updatedBy": username}},
        upsert=True,
    )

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


@router.get("/admin/referrals")
async def admin_get_referrals(username: str = Depends(verify_token)):
    referrals = await db.referrals.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    return {"count": len(referrals), "referrals": referrals}


@router.get("/admin/referral-logs")
async def admin_get_referral_logs(username: str = Depends(verify_token)):
    logs = await db.referral_logs.find({}, {"_id": 0}).sort("createdAt", -1).to_list(200)
    return {"logs": logs}


@router.post("/admin/referrals/process-rewards")
async def admin_process_rewards(username: str = Depends(verify_token)):
    issued = await check_and_issue_rewards(db)
    return {"success": True, "issued": issued}


# --- Admin: Loyalty ---

@router.get("/admin/loyalty/settings")
async def admin_get_loyalty_settings(username: str = Depends(verify_token)):
    config = await get_loyalty_settings()
    return config


@router.post("/admin/loyalty/settings")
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


@router.get("/admin/loyalty/customers")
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


@router.post("/admin/loyalty/adjust")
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

    action = "added to" if body.points > 0 else "deducted from"
    abs_points = abs(body.points)
    note = body.note or "Adjusted by admin"
    _send_loyalty_adjustment_email(body.email.lower(), abs_points, action, new_balance, note)

    await export_seed_data(db)
    return {"success": True, "newBalance": new_balance}


# --- Admin: Referral Analytics & Contest ---

@router.get("/admin/referral-analytics")
async def admin_referral_analytics(username: str = Depends(verify_token)):
    cycle = get_current_contest_cycle()

    total_claims = await db.social_referral_claims.count_documents({})
    pending_claims = await db.social_referral_claims.count_documents({"status": "pending"})
    approved_claims = await db.social_referral_claims.count_documents({"status": "approved"})
    cycle_claims = await db.social_referral_claims.count_documents({"contestCycleId": cycle["cycleId"]})

    cycle_pipeline = [
        {"$match": {"contestCycleId": cycle["cycleId"], "status": "approved"}},
        {"$group": {"_id": None, "totalBuys": {"$sum": "$referredBuys"}}},
    ]
    buys_result = await db.social_referral_claims.aggregate(cycle_pipeline).to_list(1)
    total_buys = buys_result[0]["totalBuys"] if buys_result else 0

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


@router.get("/admin/referral-contest")
async def admin_referral_contest(username: str = Depends(verify_token)):
    cycle = get_current_contest_cycle()

    standings = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"], "status": "approved"},
        {"_id": 0}
    ).sort("referredBuys", -1).to_list(50)

    all_claims = await db.social_referral_claims.find(
        {"contestCycleId": cycle["cycleId"]},
        {"_id": 0}
    ).sort("createdAt", -1).to_list(100)

    return {
        "currentCycle": cycle,
        "standings": standings,
        "allClaims": all_claims,
    }


@router.get("/admin/referral-contest/winners")
async def admin_get_contest_winners(username: str = Depends(verify_token)):
    winners = await db.contest_winners.find(
        {}, {"_id": 0}
    ).sort("awardedAt", -1).to_list(50)
    return {"winners": winners}


@router.post("/admin/referral-contest/generate-winner-code")
async def admin_generate_winner_code(body: GenerateWinnerCodeRequest, username: str = Depends(verify_token)):
    config = await get_loyalty_settings()
    redemption_rate = config.get("redemptionRate", 100.0)
    points_to_award = int(200 * redemption_rate)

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

    _send_contest_winner_email(body.email, points_to_award)

    return {"success": True, "pointsAwarded": points_to_award, "winner": body.email}


@router.post("/admin/social-referral-claims/{claim_id}/approve")
async def admin_approve_claim(claim_id: str, username: str = Depends(verify_token)):
    claim = await db.social_referral_claims.find_one({"id": claim_id}, {"_id": 0})
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    if claim.get("status") == "approved":
        raise HTTPException(status_code=400, detail="Already approved")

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

    _send_social_referral_approved_email(claim.get("email", ""), code, claim.get("platform", ""))

    return {"success": True, "promoCode": code}


@router.post("/admin/social-referral-claims/{claim_id}/reject")
async def admin_reject_claim(claim_id: str, username: str = Depends(verify_token)):
    await db.social_referral_claims.update_one(
        {"id": claim_id},
        {"$set": {"status": "rejected", "rejectedAt": datetime.now(timezone.utc).isoformat()}}
    )
    return {"success": True}


@router.post("/admin/social-referral-claims/{claim_id}/add-buy")
async def admin_add_referral_buy(claim_id: str, username: str = Depends(verify_token)):
    await db.social_referral_claims.update_one(
        {"id": claim_id},
        {"$inc": {"referredBuys": 1}}
    )
    return {"success": True}


# --- Email helpers ---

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



# --- Customer Analytics ---

@router.get("/admin/customer-analytics")
async def admin_customer_analytics(username: str = Depends(verify_token)):
    """Comprehensive customer analytics: CLV, tier distribution, top customers, trends."""
    now = datetime.now(timezone.utc)
    thirty_days_ago = (now - timedelta(days=30)).isoformat()
    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    redemption_rate = config.get("redemptionRate", 100.0)

    # All customers
    all_customers = await db.customers.find(
        {}, {"_id": 0, "passwordHash": 0}
    ).to_list(10000)
    total_customers = len(all_customers)

    # Tier distribution
    tier_dist = {}
    for t in tiers:
        tier_dist[t["name"]] = {"count": 0, "color": t["color"], "minPoints": t["minPoints"]}
    for c in all_customers:
        lifetime = c.get("lifetimePoints", c.get("loyaltyPoints", 0))
        t = get_customer_tier(lifetime, tiers)
        if t["name"] in tier_dist:
            tier_dist[t["name"]]["count"] += 1

    # All paid orders
    paid_orders = await db.orders.find(
        {"paymentStatus": "paid"},
        {"_id": 0, "customer": 1, "total": 1, "createdAt": 1, "items": 1}
    ).to_list(10000)

    # Customer spending data
    customer_data = {}
    for o in paid_orders:
        email = o.get("customer", {}).get("email", "").lower()
        if not email:
            continue
        if email not in customer_data:
            customer_data[email] = {
                "email": email,
                "name": f"{o.get('customer', {}).get('firstName', '')} {o.get('customer', {}).get('lastName', '')}".strip(),
                "totalSpent": 0,
                "orderCount": 0,
                "firstOrder": o.get("createdAt", ""),
                "lastOrder": o.get("createdAt", ""),
            }
        customer_data[email]["totalSpent"] += o.get("total", 0)
        customer_data[email]["orderCount"] += 1
        if o.get("createdAt", "") > customer_data[email]["lastOrder"]:
            customer_data[email]["lastOrder"] = o.get("createdAt", "")
        if o.get("createdAt", "") < customer_data[email]["firstOrder"]:
            customer_data[email]["firstOrder"] = o.get("createdAt", "")

    # Enrich with loyalty data
    for email, cd in customer_data.items():
        cust = next((c for c in all_customers if c.get("email", "").lower() == email), None)
        if cust:
            lifetime = cust.get("lifetimePoints", cust.get("loyaltyPoints", 0))
            t = get_customer_tier(lifetime, tiers)
            cd["tier"] = t["name"]
            cd["tierColor"] = t["color"]
            cd["loyaltyPoints"] = cust.get("loyaltyPoints", 0)
            cd["lifetimePoints"] = lifetime
        else:
            cd["tier"] = "Bronze"
            cd["tierColor"] = "#CD7F32"
            cd["loyaltyPoints"] = 0
            cd["lifetimePoints"] = 0

    # Top customers by revenue
    top_by_revenue = sorted(customer_data.values(), key=lambda x: x["totalSpent"], reverse=True)[:15]
    for c in top_by_revenue:
        c["totalSpent"] = round(c["totalSpent"], 2)
        c["clv"] = round(c["totalSpent"], 2)

    # KPIs
    all_spends = [cd["totalSpent"] for cd in customer_data.values()]
    avg_clv = round(sum(all_spends) / len(all_spends), 2) if all_spends else 0
    total_revenue = round(sum(all_spends), 2)

    all_order_totals = [o.get("total", 0) for o in paid_orders]
    avg_aov = round(sum(all_order_totals) / len(all_order_totals), 2) if all_order_totals else 0

    # New vs returning (last 30 days)
    recent_orders = [o for o in paid_orders if o.get("createdAt", "") >= thirty_days_ago]
    recent_emails = set()
    new_customers_30d = 0
    returning_customers_30d = 0
    for o in recent_orders:
        email = o.get("customer", {}).get("email", "").lower()
        if email and email not in recent_emails:
            recent_emails.add(email)
            cd = customer_data.get(email, {})
            if cd.get("firstOrder", "") >= thirty_days_ago:
                new_customers_30d += 1
            else:
                returning_customers_30d += 1

    # New customers per day (last 30 days)
    daily_new = {}
    for cd in customer_data.values():
        first = cd.get("firstOrder", "")[:10]
        if first >= thirty_days_ago[:10]:
            daily_new[first] = daily_new.get(first, 0) + 1

    daily_new_list = sorted([{"date": d, "count": c} for d, c in daily_new.items()], key=lambda x: x["date"])

    # Repeat purchase rate
    repeat_customers = sum(1 for cd in customer_data.values() if cd["orderCount"] > 1)
    repeat_rate = round((repeat_customers / len(customer_data) * 100), 1) if customer_data else 0

    return {
        "totalCustomers": total_customers,
        "customersWithOrders": len(customer_data),
        "avgCLV": avg_clv,
        "avgAOV": avg_aov,
        "totalRevenue": total_revenue,
        "repeatRate": repeat_rate,
        "newCustomers30d": new_customers_30d,
        "returningCustomers30d": returning_customers_30d,
        "tierDistribution": tier_dist,
        "topCustomers": top_by_revenue,
        "dailyNewCustomers": daily_new_list,
        "redemptionRate": redemption_rate,
    }



@router.get("/admin/seo")
async def get_seo_info(user=Depends(verify_token)):
    """Get SEO configuration info for admin dashboard."""
    domain = "https://redpep.shop"
    verification = "DBE7OF8QnS_ublRFWHPs3C1siM2qM69YDNvuDfY5Tyo"

    pages = [
        {"path": "/", "title": "Red Pepper Labs | Premium Research Peptides — BPC-157, GHK-Cu, GLP, Retatrutide", "priority": "1.0", "changefreq": "weekly", "status": "active"},
        {"path": "/shop", "title": "Shop Research Peptides | BPC-157, GHK-Cu, GLP, Retatrutide & More", "priority": "0.9", "changefreq": "daily", "status": "active"},
        {"path": "/coa", "title": "Certificates of Analysis (COA) | Third-Party Tested Peptides", "priority": "0.7", "changefreq": "monthly", "status": "active"},
        {"path": "/about", "title": "About Red Pepper Labs | Trusted Peptide Research Supplier", "priority": "0.6", "changefreq": "monthly", "status": "active"},
        {"path": "/contact", "title": "Contact Red Pepper Labs | Peptide Research Support", "priority": "0.5", "changefreq": "monthly", "status": "active"},
        {"path": "/rewards", "title": "Loyalty Rewards Program | Earn Points on Peptide Purchases", "priority": "0.6", "changefreq": "weekly", "status": "active"},
        {"path": "/auth", "title": "Sign In or Register | Red Pepper Labs", "priority": "0.3", "changefreq": "monthly", "status": "active"},
        {"path": "/terms", "title": "Terms of Service | Red Pepper Labs", "priority": "0.2", "changefreq": "yearly", "status": "active"},
        {"path": "/privacy", "title": "Privacy Policy | Red Pepper Labs", "priority": "0.2", "changefreq": "yearly", "status": "active"},
        {"path": "/track-order", "title": "Track Your Order | Red Pepper Labs", "priority": "0.4", "changefreq": "monthly", "status": "active"},
    ]

    # Count reviews with ratings for rich snippets
    products_with_reviews = await db.reviews.aggregate([
        {"$match": {"status": "active", "productId": {"$ne": None}}},
        {"$group": {"_id": "$productId", "count": {"$sum": 1}, "avg": {"$avg": "$rating"}}},
    ]).to_list(100)

    # Schemas active
    schemas = [
        {"type": "Organization", "scope": "Global", "status": "active"},
        {"type": "WebSite + SearchAction", "scope": "Global", "status": "active"},
        {"type": "BreadcrumbList", "scope": "Per Page", "status": "active"},
        {"type": "Product + AggregateRating", "scope": "Product Modal", "status": "active"},
        {"type": "ItemList (30 products)", "scope": "Shop Page", "status": "active"},
    ]

    # Get keywords from DB or use defaults
    default_keywords = [
        "research peptides", "buy peptides", "BPC-157", "GHK-Cu", "GLP-1",
        "retatrutide", "reta", "biohacking", "TB-500", "MOTS-C", "peptide shop",
        "high purity peptides", "peptide supplier", "Red Pepper Labs",
        "bulk peptides", "NAD+", "AOD-9604", "ipamorelin", "tesamorelin",
    ]
    kw_doc = await db.seo_settings.find_one({"key": "keywords"}, {"_id": 0})
    keywords = kw_doc["keywords"] if kw_doc else default_keywords

    return {
        "domain": domain,
        "sitemapUrl": f"{domain}/api/sitemap.xml",
        "robotsUrl": f"{domain}/api/robots.txt",
        "googleVerification": verification,
        "indexedPages": len(pages),
        "pages": pages,
        "schemas": schemas,
        "productsWithReviews": len(products_with_reviews),
        "richSnippets": [
            {"productId": p["_id"], "reviewCount": p["count"], "avgRating": round(p["avg"], 1)}
            for p in products_with_reviews
        ],
        "keywords": keywords,
    }


@router.put("/admin/seo/keywords")
async def update_seo_keywords(body: dict, user=Depends(verify_token)):
    """Update SEO target keywords."""
    keywords = body.get("keywords", [])
    await db.seo_settings.update_one(
        {"key": "keywords"},
        {"$set": {"key": "keywords", "keywords": keywords, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "keywords": keywords}



# ── Partner Broadcast Banner ──────────────────────────────────────────
@router.get("/admin/partner-banner")
async def get_partner_banner(username: str = Depends(verify_token)):
    """Get current partner broadcast banner."""
    banner = await db.app_settings.find_one({"key": "partner_banner"}, {"_id": 0})
    if not banner:
        return {"enabled": False, "message": "", "type": "info"}
    return {
        "enabled": banner.get("enabled", False),
        "message": banner.get("message", ""),
        "type": banner.get("type", "info"),
        "updatedAt": banner.get("updatedAt", ""),
    }


@router.post("/admin/partner-banner")
async def update_partner_banner(body: dict, username: str = Depends(verify_token)):
    """Update partner broadcast banner."""
    await db.app_settings.update_one(
        {"key": "partner_banner"},
        {"$set": {
            "key": "partner_banner",
            "enabled": body.get("enabled", False),
            "message": body.get("message", ""),
            "type": body.get("type", "info"),
            "updatedAt": datetime.now(timezone.utc).isoformat(),
        }},
        upsert=True,
    )
    return {"success": True}


@router.get("/admin/customer-banner")
async def get_customer_banner(username: str = Depends(verify_token)):
    """Get current customer broadcast banner."""
    banner = await db.app_settings.find_one({"key": "customer_banner"}, {"_id": 0})
    if not banner:
        return {"enabled": False, "message": "", "type": "info"}
    return {
        "enabled": banner.get("enabled", False),
        "message": banner.get("message", ""),
        "type": banner.get("type", "info"),
        "updatedAt": banner.get("updatedAt", ""),
    }


@router.post("/admin/customer-banner")
async def update_customer_banner(body: dict, username: str = Depends(verify_token)):
    """Update customer broadcast banner."""
    await db.app_settings.update_one(
        {"key": "customer_banner"},
        {"$set": {
            "key": "customer_banner",
            "enabled": body.get("enabled", False),
            "message": body.get("message", ""),
            "type": body.get("type", "info"),
            "updatedAt": datetime.now(timezone.utc).isoformat(),
        }},
        upsert=True,
    )
    from seed_export import export_seed_data
    await export_seed_data(db)
    return {"success": True}



@router.get("/admin/access-code")
async def admin_get_access_code(username: str = Depends(verify_token)):
    setting = await db.app_settings.find_one({"key": "access_code"}, {"_id": 0})
    code = setting.get("code", "9876") if setting else "9876"
    enabled = setting.get("enabled", True) if setting else True
    return {"code": code, "enabled": enabled}


@router.put("/admin/access-code")
async def admin_update_access_code(body: dict, username: str = Depends(verify_token)):
    new_code = body.get("code", "").strip()
    enabled = body.get("enabled")
    if not new_code:
        raise HTTPException(status_code=400, detail="Access code cannot be empty")
    update = {"key": "access_code", "code": new_code, "updatedAt": datetime.now(timezone.utc).isoformat()}
    if enabled is not None:
        update["enabled"] = bool(enabled)
    await db.app_settings.update_one(
        {"key": "access_code"},
        {"$set": update},
        upsert=True,
    )
    await export_seed_data(db)
    return {"success": True, "code": new_code, "enabled": update.get("enabled", True)}


# --- Ban Management ---

@router.get("/admin/bans")
async def admin_get_bans(username: str = Depends(verify_token)):
    bans = await db.banned_entities.find({}, {"_id": 0}).sort("createdAt", -1).to_list(500)
    return {"bans": bans}


@router.post("/admin/bans")
async def admin_create_ban(body: dict, username: str = Depends(verify_token)):
    ban_type = body.get("type", "").strip().lower()
    ban_value = body.get("value", "").strip()
    reason = body.get("reason", "").strip()
    if ban_type not in ("ip", "email", "name", "state", "zip"):
        raise HTTPException(status_code=400, detail="Invalid ban type. Choose: ip, email, name, state, zip")
    if not ban_value:
        raise HTTPException(status_code=400, detail="Ban value is required")
    existing = await db.banned_entities.find_one({"type": ban_type, "value": ban_value.lower()}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=409, detail=f"This {ban_type} is already banned")
    ban = {
        "id": str(uuid.uuid4()),
        "type": ban_type,
        "value": ban_value.lower(),
        "displayValue": ban_value,
        "reason": reason,
        "active": True,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "createdBy": username,
    }
    await db.banned_entities.insert_one(ban)
    await export_seed_data(db)
    return {"success": True, "ban": {k: v for k, v in ban.items() if k != "_id"}}


@router.delete("/admin/bans/{ban_id}")
async def admin_delete_ban(ban_id: str, username: str = Depends(verify_token)):
    result = await db.banned_entities.delete_one({"id": ban_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ban not found")
    await export_seed_data(db)
    return {"success": True}
