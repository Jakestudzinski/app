from fastapi import APIRouter, HTTPException, Depends, Request
from database import db
from auth import verify_customer_token
from models import (
    CustomerRegisterRequest, CustomerLoginRequest, CustomerUpdateRequest,
    ReviewSubmitRequest, LoyaltyRedeemRequest, SocialReferralClaimRequest,
)
from helpers import get_loyalty_settings, get_customer_tier, get_current_contest_cycle, DEFAULT_TIERS
from customer_auth import (
    register_customer, login_customer, get_customer_profile,
    update_customer_profile, get_customer_orders,
    add_customer_address, delete_customer_address,
)
from seed_export import export_seed_data
from datetime import datetime, timezone, timedelta
import uuid

router = APIRouter()


# --- Customer Auth ---

@router.post("/auth/register")
async def customer_register(body: CustomerRegisterRequest):
    result, error = await register_customer(db, body.email, body.password, body.firstName, body.lastName)
    if error:
        raise HTTPException(status_code=400, detail=error)
    await export_seed_data(db)
    return result


@router.post("/auth/login")
async def customer_login(body: CustomerLoginRequest):
    result, error = await login_customer(db, body.email, body.password)
    if error:
        raise HTTPException(status_code=401, detail=error)
    return result


@router.get("/auth/me")
async def customer_me(email: str = Depends(verify_customer_token)):
    profile = await get_customer_profile(db, email)
    if not profile:
        raise HTTPException(status_code=404, detail="Customer not found")
    return profile


@router.patch("/auth/me")
async def customer_update(body: CustomerUpdateRequest, email: str = Depends(verify_customer_token)):
    profile = await update_customer_profile(db, email, body.dict(exclude_none=True))
    return profile


@router.get("/auth/orders")
async def customer_orders(email: str = Depends(verify_customer_token)):
    orders = await get_customer_orders(db, email)
    return {"orders": orders}


@router.post("/auth/addresses")
async def customer_add_address(body: dict, email: str = Depends(verify_customer_token)):
    address = await add_customer_address(db, email, body)
    return {"success": True, "address": address}


@router.delete("/auth/addresses/{address_id}")
async def customer_delete_address(address_id: str, email: str = Depends(verify_customer_token)):
    await delete_customer_address(db, email, address_id)
    return {"success": True}


# --- Customer Reviews ---

VULGAR_WORDS = {
    "fuck", "shit", "bitch", "ass", "damn", "dick", "cock", "pussy",
    "cunt", "bastard", "whore", "slut", "nigger", "faggot", "retard",
}


def _contains_vulgar(text: str) -> bool:
    import re
    text_lower = text.lower()
    words = re.findall(r'[a-zA-Z]+', text_lower)
    # Check exact match and also if vulgar word is a substring of any word
    for word in words:
        if word in VULGAR_WORDS:
            return True
        for vulgar in VULGAR_WORDS:
            if vulgar in word:
                return True
    return False


@router.post("/reviews")
async def submit_review(body: ReviewSubmitRequest, email: str = Depends(verify_customer_token)):
    if body.rating < 1 or body.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be 1-5")
    if not body.text or len(body.text.strip()) < 3:
        raise HTTPException(status_code=400, detail="Review text is required")
    if _contains_vulgar(body.text):
        raise HTTPException(status_code=400, detail="Your review contains inappropriate language. Please revise and resubmit.")
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    # Check verified purchase
    verified = False
    if body.productId:
        order = await db.orders.find_one(
            {"customer.email": email, "items.productId": body.productId, "status": {"$ne": "cancelled"}},
            {"_id": 1}
        )
        verified = order is not None
    doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "firstName": customer.get("firstName", ""),
        "lastName": customer.get("lastName", ""),
        "rating": body.rating,
        "text": body.text.strip(),
        "productName": body.productName,
        "productId": body.productId,
        "verifiedPurchase": verified,
        "status": "active",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.reviews.insert_one(doc)
    await export_seed_data(db)
    return {"success": True, "id": doc["id"]}


@router.get("/auth/reviews")
async def get_customer_reviews(email: str = Depends(verify_customer_token)):
    reviews = await db.reviews.find({"email": email}, {"_id": 0}).sort("createdAt", -1).to_list(50)
    return {"reviews": reviews}


@router.get("/auth/referral-code")
async def get_customer_referral_code(email: str = Depends(verify_customer_token)):
    referral = await db.referrals.find_one(
        {"referrerEmail": email, "status": {"$in": ["active", "pending_reward"]}},
        {"_id": 0, "referralCode": 1}
    )
    return {"referralCode": referral.get("referralCode") if referral else None}


# --- Customer Loyalty ---

@router.get("/auth/loyalty")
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


@router.post("/loyalty/redeem")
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


# --- Social Referral Claims ---

@router.post("/auth/social-referral-claim")
async def submit_social_referral_claim(
    body: SocialReferralClaimRequest,
    request: Request,
    email: str = Depends(verify_customer_token),
):
    """Submit a social media referral claim with IP logging and 90-day enforcement."""
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    ninety_days_ago = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    recent_by_email = await db.social_referral_claims.find_one(
        {"email": email, "createdAt": {"$gte": ninety_days_ago}, "status": {"$ne": "rejected"}}
    )
    if recent_by_email:
        raise HTTPException(status_code=400, detail="You can only claim once every 90 days. Check back later!")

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
        "status": "pending",
        "contestCycleId": cycle["cycleId"],
        "referredBuys": 0,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.social_referral_claims.insert_one(claim)
    return {"success": True, "message": "Claim submitted! We'll verify your post and send your code.", "claimId": claim["id"]}


@router.get("/auth/social-referral-status")
async def get_social_referral_status(email: str = Depends(verify_customer_token)):
    """Get customer's referral contest status and percentile ranking."""
    cycle = get_current_contest_cycle()
    cycle_start = cycle.get("startDate", "")

    # Get this customer's referral buy count in current cycle
    my_referrals = await db.referrals.find(
        {"referrerEmail": email, "referredPurchases": {"$exists": True, "$ne": []}},
        {"_id": 0}
    ).to_list(100)

    my_buys = 0
    for ref in my_referrals:
        for p in ref.get("referredPurchases", []):
            if p.get("purchasedAt", "") >= cycle_start:
                my_buys += 1

    # Get all participants' buy counts for ranking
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
        {"$sort": {"totalBuys": -1}}
    ]
    all_participants = await db.referrals.aggregate(pipeline).to_list(500)
    total_participants = len(all_participants)

    rank = None
    percentile = 0
    if total_participants > 0:
        for i, entry in enumerate(all_participants):
            if entry.get("_id") == email:
                rank = i + 1
                break
        if rank is not None:
            percentile = round(((total_participants - rank) / total_participants) * 100)

    return {
        "claims": [],
        "canClaim": False,
        "currentCycle": cycle,
        "contest": {
            "rank": rank,
            "totalParticipants": total_participants,
            "percentile": percentile,
            "myBuys": my_buys,
        },
    }


# --- Price Match Active (customer) ---

@router.get("/price-match/active")
async def get_active_price_matches(email: str = Depends(verify_customer_token)):
    """Get all active price matches for the current customer."""
    now = datetime.now(timezone.utc).isoformat()
    matches = await db.customer_price_matches.find(
        {"email": email, "expiresAt": {"$gte": now}}, {"_id": 0}
    ).to_list(50)
    return {"matches": {m["productId"]: m for m in matches}}
