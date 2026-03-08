from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import PlainTextResponse
from database import db
from auth import verify_token
from models import NewsletterSubscribeRequest, NewsletterResponse, ContactFormRequest
from helpers import get_loyalty_settings, get_current_contest_cycle, DEFAULT_TIERS
from email_service import send_contact_email
from seed_export import export_seed_data
from datetime import datetime, timezone, timedelta
import re
import uuid
import asyncio
import os
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

DOMAIN = os.environ.get('APP_URL', 'https://redpep.shop')


@router.get("/sitemap.xml", response_class=PlainTextResponse)
async def sitemap():
    pages = [
        {"loc": "/", "priority": "1.0", "changefreq": "weekly"},
        {"loc": "/shop", "priority": "0.9", "changefreq": "daily"},
        {"loc": "/coa", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/about", "priority": "0.6", "changefreq": "monthly"},
        {"loc": "/contact", "priority": "0.5", "changefreq": "monthly"},
        {"loc": "/rewards", "priority": "0.6", "changefreq": "weekly"},
        {"loc": "/auth", "priority": "0.3", "changefreq": "monthly"},
        {"loc": "/terms", "priority": "0.2", "changefreq": "yearly"},
        {"loc": "/privacy", "priority": "0.2", "changefreq": "yearly"},
        {"loc": "/track-order", "priority": "0.4", "changefreq": "monthly"},
    ]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = ""
    for p in pages:
        urls += f"""  <url>
    <loc>{DOMAIN}{p['loc']}</loc>
    <lastmod>{now}</lastmod>
    <changefreq>{p['changefreq']}</changefreq>
    <priority>{p['priority']}</priority>
  </url>\n"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}</urlset>"""
    return PlainTextResponse(content=xml, media_type="application/xml")


@router.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    txt = f"""User-agent: *
Allow: /
Allow: /shop
Allow: /coa
Allow: /about
Allow: /contact
Allow: /rewards
Allow: /terms
Allow: /privacy

Disallow: /admin
Disallow: /partners
Disallow: /account
Disallow: /checkout
Disallow: /cart
Disallow: /api/

Sitemap: {DOMAIN}/api/sitemap.xml
"""
    return PlainTextResponse(content=txt, media_type="text/plain")


@router.get("/")
async def root():
    return {"message": "Red Pepper Labs API"}


@router.get("/debug/wc-config")
async def debug_wc_config():
    db_config = await db.app_settings.find_one({"key": "wc_config"}, {"_id": 0})
    return {
        "env_url": os.environ.get("WC_STORE_URL", "NOT_SET")[:30],
        "env_key_set": bool(os.environ.get("WC_CONSUMER_KEY")),
        "db_config_set": bool(db_config),
    }


@router.post("/track-visit")
async def track_visit(req: Request):
    """Track unique visitors by IP with geolocation."""
    ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if ip and "," in ip:
        ip = ip.split(",")[0].strip()
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")

    # Parse optional DOB from body
    dob = None
    try:
        body = await req.json()
        dob = body.get("dob") if body else None
    except Exception:
        pass

    # Check if we already have geo for this IP
    existing = await db.visitor_logs.find_one({"ip": ip, "geo": {"$exists": True}}, {"_id": 0, "geo": 1})
    geo = existing.get("geo") if existing else None

    # Fetch geo if not cached (free API, no key needed)
    if not geo and ip not in ("unknown", "127.0.0.1", "localhost"):
        try:
            import httpx
            async with httpx.AsyncClient(timeout=3) as client:
                r = await client.get(f"http://ip-api.com/json/{ip}?fields=status,country,regionName,city,isp")
                if r.status_code == 200:
                    data = r.json()
                    if data.get("status") == "success":
                        geo = {
                            "country": data.get("country", ""),
                            "region": data.get("regionName", ""),
                            "city": data.get("city", ""),
                            "isp": data.get("isp", ""),
                        }
        except Exception:
            pass

    update = {"$set": {"ip": ip, "date": date_str, "lastVisit": now.isoformat()}, "$inc": {"hits": 1}}
    if geo:
        update["$set"]["geo"] = geo
    if dob:
        update["$set"]["dob"] = dob

    await db.visitor_logs.update_one(
        {"ip": ip, "date": date_str},
        update,
        upsert=True,
    )

    # Also backfill DOB onto older entries for this IP that are missing it
    if dob:
        await db.visitor_logs.update_many(
            {"ip": ip, "dob": {"$exists": False}},
            {"$set": {"dob": dob}},
        )

    return {"ok": True}


# --- Product Stock & Pricing (public) ---

@router.get("/stock")
async def get_stock_status():
    items = await db.product_stock.find({}, {"_id": 0}).to_list(100)
    result = {}
    for item in items:
        entry = {"inStock": item["inStock"], "lowStock": item.get("lowStock", False)}
        if "individualInStock" in item:
            entry["individualInStock"] = item["individualInStock"]
        if "bulkInStock" in item:
            entry["bulkInStock"] = item["bulkInStock"]
        if item.get("restockDate"):
            entry["restockDate"] = item["restockDate"]
        result[item["productId"]] = entry
    return result


@router.get("/pricing")
async def get_pricing():
    """Public endpoint to get all pricing overrides."""
    items = await db.product_pricing.find({}, {"_id": 0}).to_list(200)
    return {item["productId"]: item for item in items}


@router.get("/products/custom")
async def get_custom_products():
    """Public endpoint to get custom products added by admin."""
    products = await db.custom_products.find({}, {"_id": 0}).to_list(200)
    return {"products": products}


# --- Newsletter ---

@router.post("/newsletter/subscribe", response_model=NewsletterResponse)
async def subscribe_newsletter(request: NewsletterSubscribeRequest, req: Request):
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, request.email):
        raise HTTPException(status_code=400, detail="Invalid email address")

    email_lower = request.email.lower().strip()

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

    customer = await db.customers.find_one({"email": email_lower})
    bonus_msg = ""
    if customer:
        await db.customers.update_one(
            {"email": email_lower},
            {"$inc": {"loyaltyPoints": 300, "lifetimePoints": 300}}
        )
        bonus_msg = " Plus, 300 reward points have been added to your account!"

    await export_seed_data(db)
    return NewsletterResponse(success=True, message=f"Welcome! You'll receive exclusive deals and promotions.{bonus_msg}")


# --- Contact ---

@router.post("/contact")
async def submit_contact_form(request: ContactFormRequest, req: Request):
    client_ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    banned = await db.banned_ips.find_one({"ip_address": client_ip})
    if banned:
        raise HTTPException(status_code=403, detail="Your IP has been blocked from sending messages.")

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

    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, send_contact_email, request.name, request.email, request.inquiryType, request.subject, request.message)

    return {"success": True, "message": "Message sent successfully"}


# --- Public Reviews ---

@router.get("/reviews")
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


@router.get("/reviews/product/{product_id}")
async def get_product_reviews(product_id: str):
    """Get reviews for a specific product."""
    reviews = await db.reviews.find(
        {"productId": product_id, "status": "active"},
        {"_id": 0, "email": 0}
    ).sort("createdAt", -1).to_list(50)
    ratings = [r["rating"] for r in reviews]
    avg = round(sum(ratings) / len(ratings), 1) if ratings else 0
    return {"reviews": reviews, "averageRating": avg, "totalCount": len(ratings)}


@router.get("/reviews/ratings")
async def get_all_product_ratings():
    """Get average ratings for all products (for product cards)."""
    pipeline = [
        {"$match": {"status": "active", "productId": {"$ne": None, "$exists": True}}},
        {"$group": {
            "_id": "$productId",
            "avg": {"$avg": "$rating"},
            "count": {"$sum": 1},
        }},
    ]
    results = await db.reviews.aggregate(pipeline).to_list(500)
    ratings = {r["_id"]: {"avg": round(r["avg"], 1), "count": r["count"]} for r in results}
    return {"ratings": ratings}



# --- Public Loyalty Tiers ---

@router.get("/loyalty/tiers")
async def get_public_loyalty_tiers():
    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    return {"tiers": tiers, "pointsPerDollar": config.get("pointsPerDollar", 1.0), "redemptionRate": config.get("redemptionRate", 100.0), "minRedemption": config.get("minRedemption", 100)}


# --- Public Referral ---

@router.get("/referral-program/status")
async def get_referral_program_status():
    settings = await db.app_settings.find_one({"key": "referral_program"}, {"_id": 0})
    return {"enabled": settings.get("enabled", False) if settings else False}


@router.get("/referral-leaderboard")
async def public_referral_leaderboard():
    """Public leaderboard showing top 3 anonymized referrers for current cycle."""
    cycle = get_current_contest_cycle()
    cycle_start = cycle.get("startDate", "")

    # Aggregate from referrals collection - count purchases within current cycle
    pipeline = [
        {"$match": {"referredPurchases": {"$exists": True, "$ne": []}}},
        {"$project": {
            "referrerEmail": 1,
            "purchases": {
                "$filter": {
                    "input": "$referredPurchases",
                    "as": "p",
                    "cond": {"$gte": ["$$p.purchasedAt", cycle_start]}
                }
            }
        }},
        {"$project": {
            "referrerEmail": 1,
            "buyCount": {"$size": "$purchases"}
        }},
        {"$match": {"buyCount": {"$gt": 0}}},
        {"$group": {
            "_id": "$referrerEmail",
            "totalBuys": {"$sum": "$buyCount"}
        }},
        {"$sort": {"totalBuys": -1}},
        {"$limit": 3}
    ]
    top = await db.referrals.aggregate(pipeline).to_list(3)

    leaderboard = []
    for i, entry in enumerate(top):
        email = entry.get("_id", "")
        if "@" in email:
            user, domain = email.split("@", 1)
            masked = user[0] + "*" * min(len(user) - 2, 5) + (user[-1] if len(user) > 1 else "") + "@" + domain
        else:
            masked = "***"
        leaderboard.append({
            "rank": i + 1,
            "email": masked,
            "buys": entry.get("totalBuys", 0),
            "platform": "referral",
        })

    return {"leaderboard": leaderboard, "cycle": cycle}


# --- Price Match Count (public) ---

@router.get("/price-match/count")
async def get_price_match_count():
    """Public endpoint for total successful price matches."""
    count = await db.price_match_log.count_documents({"status": {"$in": ["matched", "manual_approved"]}})
    return {"count": count}



@router.get("/partner-banner")
async def public_partner_banner():
    """Public endpoint for partner broadcast banner."""
    banner = await db.app_settings.find_one({"key": "partner_banner"}, {"_id": 0})
    if not banner or not banner.get("enabled"):
        return {"enabled": False, "message": "", "type": "info"}
    return {
        "enabled": True,
        "message": banner.get("message", ""),
        "type": banner.get("type", "info"),
    }


@router.get("/customer-banner")
async def public_customer_banner():
    """Public endpoint for customer broadcast banner."""
    banner = await db.app_settings.find_one({"key": "customer_banner"}, {"_id": 0})
    if not banner or not banner.get("enabled"):
        return {"enabled": False, "message": "", "type": "info"}
    return {
        "enabled": True,
        "message": banner.get("message", ""),
        "type": banner.get("type", "info"),
    }


@router.get("/access-code")
async def get_access_code():
    """Get the current site access code and enabled status."""
    setting = await db.app_settings.find_one({"key": "access_code"}, {"_id": 0})
    code = setting.get("code", "9876") if setting else "9876"
    enabled = setting.get("enabled", True) if setting else True
    return {"code": code, "enabled": enabled}



@router.get("/visitor-geo-stats")
async def public_visitor_geo_stats():
    """Public geo stats for partner portal — top states for today only."""
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")

    pipeline = [
        {"$match": {"date": today, "geo.region": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": "$geo.region", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5},
    ]
    today_states = await db.visitor_logs.aggregate(pipeline).to_list(5)

    return {
        "today": [{"state": s["_id"]} for s in today_states],
    }


HIDDEN_IPS = {"70.126.21.249"}


@router.get("/recent-visitors")
async def public_recent_visitors():
    """Public visitor feed for partner portal — location, hits, time. No IPs. Last 5 only."""
    pipeline = [
        {"$match": {"geo.region": {"$exists": True, "$ne": ""}, "ip": {"$nin": list(HIDDEN_IPS)}}},
        {"$sort": {"lastVisit": -1}},
        {"$group": {
            "_id": "$ip",
            "totalHits": {"$sum": "$hits"},
            "lastVisit": {"$max": "$lastVisit"},
            "geo": {"$first": "$geo"},
            "allDobs": {"$push": "$dob"},
        }},
        {"$sort": {"lastVisit": -1}},
        {"$limit": 5},
        {"$project": {
            "_id": 0,
            "totalHits": 1,
            "lastVisit": 1,
            "city": "$geo.city",
            "region": "$geo.region",
            "country": "$geo.country",
            "dob": {
                "$arrayElemAt": [
                    {"$filter": {"input": "$allDobs", "cond": {"$and": [{"$ne": ["$$this", None]}, {"$ne": ["$$this", ""]}]}}},
                    0
                ]
            },
        }},
    ]
    visitors = await db.visitor_logs.aggregate(pipeline).to_list(5)

    # Calculate average age from ALL visitors with DOB (not just last 5)
    age_pipeline = [
        {"$match": {"dob": {"$exists": True, "$nin": [None, ""]}, "ip": {"$nin": list(HIDDEN_IPS)}}},
        {"$group": {"_id": "$ip", "dob": {"$first": "$dob"}}},
    ]
    dob_entries = await db.visitor_logs.aggregate(age_pipeline).to_list(1000)
    ages = []
    for d in dob_entries:
        try:
            birth = datetime.fromisoformat(d["dob"]).replace(tzinfo=timezone.utc)
            age = (datetime.now(timezone.utc) - birth).days // 365
            if 0 < age < 120:
                ages.append(age)
        except Exception:
            pass
    avg_age = round(sum(ages) / len(ages), 1) if ages else None

    return {"visitors": visitors, "averageAge": avg_age, "ageCount": len(ages)}


@router.post("/track-google-click")
async def track_google_click(req: Request):
    """Track clicks from Google (utm_source=google or referrer contains google)."""
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown")
    if ip and "," in ip:
        ip = ip.split(",")[0].strip()

    await db.google_clicks.update_one(
        {"date": date_str, "ip": ip},
        {"$set": {"date": date_str, "ip": ip, "lastClick": now.isoformat()}, "$inc": {"count": 1}},
        upsert=True,
    )
    return {"ok": True}
