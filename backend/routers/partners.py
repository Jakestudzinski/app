from fastapi import APIRouter, HTTPException, Depends, Request
from database import db
from auth import verify_token, verify_partner_token, create_partner_token
from helpers import get_loyalty_settings, get_customer_tier, get_pay_period, DEFAULT_TIERS
from email_service import _send_email
from seed_export import export_seed_data
from datetime import datetime, timezone
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


# --- Partner Auth ---

@router.post("/partners/login")
async def partner_login(body: dict):
    username = body.get("username", "").strip()
    password = body.get("password", "")
    partner = await db.partners.find_one({"username": username, "isActive": True}, {"_id": 0})
    if not partner:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    pw_hash = partner.get("passwordHash")
    if not pw_hash:
        raise HTTPException(status_code=401, detail="Account not configured. Contact admin.")
    from passlib.hash import bcrypt
    if not bcrypt.verify(password, pw_hash):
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

@router.get("/partners/dashboard")
async def partner_dashboard(partner=Depends(verify_partner_token)):
    pid = partner["partner_id"]
    p = await db.partners.find_one({"partnerId": pid}, {"_id": 0})
    if not p:
        raise HTTPException(status_code=404, detail="Partner not found")

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    period_start, period_end, period_label = get_pay_period(now)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()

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

    total_clicks = await db.partner_clicks.count_documents({"partnerId": pid})
    daily_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": today_start}})
    period_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": period_start, "$lte": period_end}})
    monthly_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": month_start}})

    payouts = await db.partner_payouts.find({"partnerId": pid}, {"_id": 0}).sort("createdAt", -1).to_list(20)

    promo = await db.promo_codes.find_one({"code": p["promoCode"], "isPartnerCode": True}, {"_id": 0})
    promo_discount = promo.get("discountValue", 0) if promo else 0
    promo_discount_type = promo.get("discountType", "percentage") if promo else "percentage"

    # Build partner referral URL
    partner_url = f"https://redpep.shop/shop?code={p['promoCode']}"

    return {
        "partner": {
            "name": p["name"],
            "username": p["username"],
            "promoCode": p["promoCode"],
            "commissionRate": p.get("commissionRate", 0.20),
            "compensationType": p.get("compensationType", "revenue_share"),
            "rewardPointsPerPeriod": p.get("rewardPointsPerPeriod", 0),
            "paymentMethod": p.get("paymentMethod"),
            "paymentHandle": p.get("paymentHandle"),
            "promoDiscount": promo_discount,
            "promoDiscountType": promo_discount_type,
            "partnerUrl": partner_url,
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


@router.get("/partners/buyers")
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


@router.put("/partners/payment-method")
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


@router.put("/partners/change-password")
async def partner_change_password(body: dict, partner=Depends(verify_partner_token)):
    """Allow a partner to change their own password."""
    pid = partner["partner_id"]
    current_password = body.get("currentPassword", "")
    new_password = body.get("newPassword", "")
    if not current_password or not new_password:
        raise HTTPException(status_code=400, detail="Both current and new password are required.")
    if len(new_password) < 4:
        raise HTTPException(status_code=400, detail="New password must be at least 4 characters.")
    p = await db.partners.find_one({"partnerId": pid}, {"_id": 0, "passwordHash": 1})
    if not p or not p.get("passwordHash"):
        raise HTTPException(status_code=401, detail="Account not configured.")
    from passlib.hash import bcrypt
    if not bcrypt.verify(current_password, p["passwordHash"]):
        raise HTTPException(status_code=401, detail="Current password is incorrect.")
    new_hash = bcrypt.hash(new_password)
    await db.partners.update_one({"partnerId": pid}, {"$set": {"passwordHash": new_hash, "updatedAt": datetime.now(timezone.utc).isoformat()}})
    await export_seed_data(db)
    return {"success": True}


@router.post("/partners/support-email")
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

@router.post("/partners/track-click")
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

@router.get("/admin/partners")
async def admin_list_partners(username: str = Depends(verify_token)):
    now = datetime.now(timezone.utc)
    period_start, period_end, period_label = get_pay_period(now)

    partners = await db.partners.find({}, {"_id": 0, "passwordHash": 0}).sort("createdAt", -1).to_list(200)
    for p in partners:
        pid = p["partnerId"]
        all_commissions = await db.partner_commissions.find({"partnerId": pid}, {"_id": 0, "commissionEarned": 1, "createdAt": 1}).to_list(10000)
        p["totalCommission"] = round(sum(c.get("commissionEarned", 0) for c in all_commissions), 2)
        p["totalOrders"] = len(all_commissions)

        period_commissions = [c for c in all_commissions if period_start <= c.get("createdAt", "") <= period_end]
        p["periodOrders"] = len(period_commissions)
        p["periodCommission"] = round(sum(c.get("commissionEarned", 0) for c in period_commissions), 2)

        period_clicks = await db.partner_clicks.count_documents({"partnerId": pid, "createdAt": {"$gte": period_start, "$lte": period_end}})
        p["periodClicks"] = period_clicks
        p["periodConversion"] = round((len(period_commissions) / period_clicks * 100), 1) if period_clicks > 0 else 0
        total_clicks = await db.partner_clicks.count_documents({"partnerId": pid})
        p["totalClicks"] = total_clicks
        promo = await db.promo_codes.find_one({"code": p.get("promoCode"), "isPartnerCode": True}, {"_id": 0, "discountValue": 1})
        p["promoDiscount"] = promo.get("discountValue", 0) if promo else 0

    return {"partners": partners, "currentPayPeriod": {"label": period_label, "start": period_start, "end": period_end}}


@router.post("/admin/partners")
async def admin_create_partner(body: dict, username: str = Depends(verify_token)):
    from passlib.hash import bcrypt
    partner_username = body.get("username", "").strip().lower()
    password = body.get("password", "")
    name = body.get("name", "").strip()
    promo_code = body.get("promoCode", "").strip().upper()
    commission_rate = body.get("commissionRate", 0.20)
    promo_discount = body.get("promoDiscount", 0)
    compensation_type = body.get("compensationType", "revenue_share")
    reward_points_per_period = body.get("rewardPointsPerPeriod", 0)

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
        "compensationType": compensation_type,
        "rewardPointsPerPeriod": reward_points_per_period,
        "isActive": True,
        "paymentMethod": None,
        "paymentHandle": None,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    existing_promo = await db.promo_codes.find_one({"code": promo_code})
    if not existing_promo:
        await db.promo_codes.insert_one({
            "code": promo_code,
            "discountType": "percentage",
            "discountValue": promo_discount,
            "minOrder": 0,
            "maxUses": 0,
            "usedCount": 0,
            "isActive": True,
            "isPartnerCode": True,
            "partnerId": partner_id,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })

    await export_seed_data(db)
    return {"success": True, "partnerId": partner_id, "promoCode": promo_code}


@router.put("/admin/partners/{partner_id}")
async def admin_update_partner(partner_id: str, body: dict, username: str = Depends(verify_token)):
    update = {}
    if "name" in body: update["name"] = body["name"]
    if "commissionRate" in body: update["commissionRate"] = body["commissionRate"]
    if "isActive" in body: update["isActive"] = body["isActive"]
    if "compensationType" in body: update["compensationType"] = body["compensationType"]
    if "rewardPointsPerPeriod" in body: update["rewardPointsPerPeriod"] = body["rewardPointsPerPeriod"]
    if "password" in body and body["password"]:
        from passlib.hash import bcrypt
        update["passwordHash"] = bcrypt.hash(body["password"])
    update["updatedAt"] = datetime.now(timezone.utc).isoformat()
    await db.partners.update_one({"partnerId": partner_id}, {"$set": update})
    if "promoDiscount" in body:
        partner = await db.partners.find_one({"partnerId": partner_id}, {"_id": 0, "promoCode": 1})
        if partner:
            await db.promo_codes.update_one(
                {"code": partner["promoCode"], "isPartnerCode": True},
                {"$set": {"discountValue": float(body["promoDiscount"])}}
            )
    await export_seed_data(db)
    return {"success": True}


@router.delete("/admin/partners/{partner_id}")
async def admin_delete_partner(partner_id: str, username: str = Depends(verify_token)):
    partner = await db.partners.find_one({"partnerId": partner_id}, {"_id": 0})
    if partner:
        await db.partners.delete_one({"partnerId": partner_id})
        await db.promo_codes.delete_one({"code": partner["promoCode"], "isPartnerCode": True})
    await export_seed_data(db)
    return {"success": True}


@router.post("/admin/partners/{partner_id}/mark-paid")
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
    await export_seed_data(db)
    return {"success": True}


@router.post("/admin/partners/{partner_id}/log-payment")
async def admin_log_partner_payment(partner_id: str, body: dict, username: str = Depends(verify_token)):
    """Log a custom payment to a partner with amount, method, and note."""
    p = await db.partners.find_one({"partnerId": partner_id}, {"_id": 0})
    if not p:
        raise HTTPException(status_code=404, detail="Partner not found")

    amount = round(float(body.get("amount", 0)), 2)
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")

    payout = {
        "partnerId": partner_id,
        "periodLabel": body.get("periodLabel", "Manual Payment"),
        "amount": amount,
        "method": body.get("method", ""),
        "note": body.get("note", ""),
        "status": "paid",
        "paidBy": username,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.partner_payouts.insert_one(payout)
    await export_seed_data(db)
    return {"success": True}


@router.get("/admin/partners/{partner_id}/detail")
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
