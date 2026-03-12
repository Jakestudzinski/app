from fastapi import APIRouter, HTTPException, Request, Depends
from database import db
from auth import verify_customer_token
from models import OrderLookupRequest
from helpers import FREE_SHIPPING_THRESHOLD, get_loyalty_settings, award_loyalty_points
from email_service import send_order_confirmation, send_abandoned_cart_email
from woocommerce_service import create_wc_order
from btc_service import create_btc_payment, get_btc_price_usd, BTC_ADDRESS
from referral_service import create_referral, track_referral_purchase, process_wc_webhook, send_referral_email
from seed_export import export_seed_data
from datetime import datetime, timezone
import uuid
import asyncio
import os
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


def get_client_ip(req: Request) -> str:
    """Extract real client IP from proxy headers."""
    forwarded = req.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip = req.headers.get("x-real-ip", "")
    if real_ip:
        return real_ip
    return req.client.host if req.client else "unknown"


async def check_ban(ip: str, customer: dict, shipping: dict):
    """Check if the order should be blocked by any ban rule."""
    bans = await db.banned_entities.find({"active": True}, {"_id": 0}).to_list(500)
    email = customer.get("email", "").lower().strip()
    name = f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip().lower()
    first_name = customer.get("firstName", "").strip().lower()
    last_name = customer.get("lastName", "").strip().lower()
    state = (shipping.get("state", "") or "").strip().lower()
    zip_code = (shipping.get("zip", "") or shipping.get("zipCode", "") or shipping.get("postalCode", "")).strip()

    for ban in bans:
        ban_type = ban.get("type", "")
        ban_value = ban.get("value", "").strip().lower()
        if not ban_value:
            continue
        if ban_type == "ip" and ip.lower() == ban_value:
            return f"Order blocked: IP address banned"
        if ban_type == "email" and email == ban_value:
            return f"Order blocked: email banned"
        if ban_type == "name" and (ban_value in name or ban_value == first_name or ban_value == last_name):
            return f"Order blocked: name banned"
        if ban_type == "state" and state == ban_value:
            return f"Order blocked: state banned"
        if ban_type == "zip" and zip_code == ban_value:
            return f"Order blocked: zip code banned"
    return None


@router.post("/orders")
async def create_order(req: Request):
    try:
        request = await req.json()
        client_ip = get_client_ip(req)
        customer = request.get("customer", {})
        shipping = request.get("shippingAddress") or request.get("shipping") or {}

        # Check bans
        ban_msg = await check_ban(client_ip, customer, shipping)
        if ban_msg:
            raise HTTPException(status_code=403, detail=ban_msg)

        order_id = f"RPL-{uuid.uuid4().hex[:8].upper()}"
        customer_email = customer.get("email", "").lower().strip()

        # SERVER-SIDE PRICE RESOLUTION: Always use the authoritative price from the DB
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

        # Calculate promo discount against the server-resolved total (subtotal + shipping)
        discount = 0
        promo_code = request.get("promoCode")
        shipping_cost = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else 15
        total_with_shipping = subtotal + shipping_cost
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
                            discount = total_with_shipping * (promo["discountValue"] / 100)
                        else:
                            discount = min(promo["discountValue"], total_with_shipping)
                        await db.promo_codes.update_one(
                            {"code": promo_code.upper()},
                            {"$inc": {"usedCount": 1}}
                        )

        total = total_with_shipping - discount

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
                    await db.customers.update_one(
                        {"email": customer_email},
                        {"$inc": {"loyaltyPoints": -loyalty_points_used}}
                    )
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
            "clientIp": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        }
        await db.orders.insert_one(order_doc)

        # Store partner info on order for deferred commission tracking (only on payment)
        if promo_code:
            partner = await db.partners.find_one({"promoCode": promo_code.upper(), "isActive": True}, {"_id": 0})
            if partner:
                await db.orders.update_one(
                    {"orderId": order_id},
                    {"$set": {
                        "partnerId": partner["partnerId"],
                        "partnerPromoCode": promo_code.upper(),
                        "partnerCommissionRate": partner.get("commissionRate", 0.20),
                        "partnerCommissionPending": True,
                    }}
                )

        # Generate BTC payment info (skip for Stripe orders — handled by payment gateway)
        payment_method = request.get("paymentMethod", "btc")
        btc_payment = None
        if payment_method != "stripe":
            btc_payment = await asyncio.get_event_loop().run_in_executor(None, create_btc_payment, round(total, 2))
            if btc_payment:
                await db.orders.update_one(
                    {"orderId": order_id},
                    {"$set": {
                        "btcPayment": {
                            "address": btc_payment["address"],
                            "btcAmount": btc_payment["btcAmount"],
                            "btcPrice": btc_payment["btcPrice"],
                            "generatedAt": btc_payment["generatedAt"],
                        },
                        "paymentMethod": "btc",
                    }}
                )
            else:
                logger.error(f"BTC payment generation failed for {order_id}")
                await db.orders.update_one(
                    {"orderId": order_id},
                    {"$set": {"paymentMethod": "btc", "btcError": "Could not fetch BTC price"}}
                )
        else:
            await db.orders.update_one(
                {"orderId": order_id},
                {"$set": {"paymentMethod": "stripe", "paymentStatus": "unpaid"}}
            )

        # Track referral purchase if referral code was used
        ref_code = request.get("referralCode")
        if ref_code:
            await track_referral_purchase(db, ref_code, customer_email, order_id)

        # Generate referral link for this customer
        referral = await create_referral(db, customer_email, order_id)
        referral_code = referral.get("referralCode") if referral else None
        if referral_code:
            site_url = os.environ.get("REACT_APP_BACKEND_URL", "https://redpep.shop")
            asyncio.get_event_loop().run_in_executor(None, send_referral_email, customer_email, referral_code, site_url)

        # Award loyalty points
        points_earned = 0
        if customer_email:
            points_earned = await award_loyalty_points(customer_email, order_id, total)

        await export_seed_data(db)

        return {
            "success": True,
            "orderId": order_id,
            "items": [{k: v for k, v in item.items() if k != "_id"} for item in resolved_items],
            "subtotal": subtotal,
            "discount": round(discount, 2),
            "total": round(total, 2),
            "referralCode": referral_code,
            "btcPayment": btc_payment,
            "pointsEarned": points_earned,
            "message": "Order created successfully",
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating order: {e}")
        raise HTTPException(status_code=500, detail="Failed to create order")


@router.post("/orders/{order_id}/retry-payment")
async def retry_payment(order_id: str):
    """Refresh BTC payment info for an existing order."""
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    total = order.get("total", 0)
    btc_payment = await asyncio.get_event_loop().run_in_executor(None, create_btc_payment, round(total, 2))
    if btc_payment:
        await db.orders.update_one(
            {"orderId": order_id},
            {"$set": {
                "btcPayment": {
                    "address": btc_payment["address"],
                    "btcAmount": btc_payment["btcAmount"],
                    "btcPrice": btc_payment["btcPrice"],
                    "generatedAt": btc_payment["generatedAt"],
                },
            }}
        )
        return {"success": True, "btcPayment": btc_payment}
    raise HTTPException(status_code=502, detail="Could not fetch BTC price. Please try again.")


@router.get("/btc-price")
async def btc_price():
    """Get current BTC/USD price."""
    price = await asyncio.get_event_loop().run_in_executor(None, get_btc_price_usd)
    if not price:
        raise HTTPException(status_code=502, detail="Could not fetch BTC price")
    return {"btcPrice": price, "address": BTC_ADDRESS}



@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    order = await db.orders.find_one({"orderId": order_id}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("/orders/lookup")
async def lookup_order(body: OrderLookupRequest):
    order = await db.orders.find_one(
        {"orderId": body.orderId.upper(), "customer.email": body.email.lower()},
        {"_id": 0}
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found. Please check your order ID and email.")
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


@router.post("/promo-codes/validate")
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

    # Calculate discount against total (subtotal + shipping)
    shipping_cost = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else 15
    total_with_shipping = subtotal + shipping_cost

    if promo["discountType"] == "percentage":
        discount = total_with_shipping * (promo["discountValue"] / 100)
        label = f"{promo['discountValue']}% off"
    else:
        discount = min(promo["discountValue"], total_with_shipping)
        label = f"${promo['discountValue']:.2f} off"

    return {"valid": True, "discount": round(discount, 2), "label": label, "code": code}


# --- WooCommerce Webhook ---

@router.post("/webhooks/woocommerce")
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
            # Set both paymentStatus and status
            await db.orders.update_one(
                {"orderId": order["orderId"]},
                {"$set": {
                    "paymentStatus": "paid",
                    "status": "completed",
                    "paidAt": datetime.now(timezone.utc).isoformat(),
                }}
            )

            # Track partner commission now that payment is confirmed
            if order.get("partnerCommissionPending") and order.get("partnerId"):
                customer_email = order.get("customer", {}).get("email", "").lower()
                commissionable_amount = round(order.get("total", 0) + order.get("loyaltyDiscount", 0), 2)
                commission_rate = order.get("partnerCommissionRate", 0.20)
                commission_earned = round(commissionable_amount * commission_rate, 2)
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
                    {"orderId": order["orderId"]},
                    {"$set": {
                        "partnerCommission": commission_earned,
                        "partnerCommissionPending": False,
                    }}
                )

            # Send order confirmation email
            loop = asyncio.get_event_loop()
            loop.run_in_executor(None, send_order_confirmation, order)

            await export_seed_data(db)

    return {"success": True}


# --- Abandoned Cart ---

@router.post("/cart/abandon")
async def save_abandoned_cart(body: dict):
    email = body.get("email", "").lower().strip()
    items = body.get("items", [])
    if not email or not items:
        raise HTTPException(status_code=400, detail="Email and items required")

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


@router.post("/cart/convert")
async def convert_abandoned_cart(body: dict):
    email = body.get("email", "").lower().strip()
    if not email:
        return {"success": True}
    await db.abandoned_carts.update_many(
        {"email": email, "status": "abandoned"},
        {"$set": {"status": "converted", "convertedAt": datetime.now(timezone.utc).isoformat()}}
    )
    return {"success": True}
