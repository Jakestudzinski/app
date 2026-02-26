import os
import uuid
import logging
import hmac
import hashlib
import base64
from datetime import datetime, timezone, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from email_service import _send_email

logger = logging.getLogger(__name__)

WC_WEBHOOK_SECRET = os.environ.get("WC_WEBHOOK_SECRET", "")
SITE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://redpep.shop")


def generate_referral_code() -> str:
    return f"REF-{uuid.uuid4().hex[:8].upper()}"


def verify_wc_webhook_signature(payload: bytes, signature: str) -> bool:
    if not WC_WEBHOOK_SECRET or not signature:
        return False
    computed = hmac.new(
        WC_WEBHOOK_SECRET.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).digest()
    computed_b64 = base64.b64encode(computed).decode("utf-8")
    return hmac.compare_digest(computed_b64, signature)


async def create_referral(db: AsyncIOMotorDatabase, referrer_email: str, order_id: str):
    """Create a referral entry after a purchase."""
    # Check if program is enabled
    settings = await db.app_settings.find_one({"key": "referral_program"}, {"_id": 0})
    if not settings or not settings.get("enabled"):
        return None

    # Check if referrer already has an active referral
    existing = await db.referrals.find_one(
        {"referrerEmail": referrer_email, "status": {"$in": ["active", "pending_reward"]}},
        {"_id": 0}
    )
    if existing:
        return existing

    code = generate_referral_code()
    doc = {
        "id": str(uuid.uuid4()),
        "referrerEmail": referrer_email,
        "referralCode": code,
        "referrerOrderId": order_id,
        "referredPurchases": [],
        "status": "active",  # active, pending_reward, rewarded, expired
        "discountCode": None,
        "rewardEligibleAt": None,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.referrals.insert_one(doc)

    # Log
    await _log_referral_event(db, "referral_created", {
        "referrerEmail": referrer_email,
        "referralCode": code,
        "orderId": order_id,
    })

    return doc


async def track_referral_purchase(db: AsyncIOMotorDatabase, referral_code: str, buyer_email: str, order_id: str, wc_order_id: str = None):
    """Track when someone makes a purchase via a referral link."""
    referral = await db.referrals.find_one(
        {"referralCode": referral_code, "status": "active"},
        {"_id": 0}
    )
    if not referral:
        return False

    # Don't allow self-referral
    if referral["referrerEmail"] == buyer_email:
        return False

    purchase = {
        "email": buyer_email,
        "orderId": order_id,
        "wcOrderId": wc_order_id,
        "paymentVerified": wc_order_id is not None,
        "purchasedAt": datetime.now(timezone.utc).isoformat(),
    }

    # Set reward eligible 7 days from now
    reward_date = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()

    await db.referrals.update_one(
        {"referralCode": referral_code},
        {
            "$push": {"referredPurchases": purchase},
            "$set": {"status": "pending_reward", "rewardEligibleAt": reward_date},
        }
    )

    await _log_referral_event(db, "referral_purchase", {
        "referralCode": referral_code,
        "buyerEmail": buyer_email,
        "orderId": order_id,
        "wcOrderId": wc_order_id,
    })

    return True


async def process_wc_webhook(db: AsyncIOMotorDatabase, order_data: dict):
    """Process a WooCommerce webhook for completed orders. Match to referrals by email."""
    billing = order_data.get("billing", {})
    email = billing.get("email", "").lower()
    wc_order_id = str(order_data.get("id", ""))

    if not email:
        return

    # Find pending orders in our system with this email that have a referral code
    our_orders = await db.orders.find(
        {"customer.email": email, "referralCode": {"$exists": True, "$ne": None}},
        {"_id": 0}
    ).to_list(10)

    for order in our_orders:
        ref_code = order.get("referralUsed")
        if ref_code:
            await track_referral_purchase(db, ref_code, email, order["orderId"], wc_order_id)
            # Mark payment as verified
            await db.orders.update_one(
                {"orderId": order["orderId"]},
                {"$set": {"paymentStatus": "paid", "wcOrderId": wc_order_id}}
            )

    await _log_referral_event(db, "wc_webhook_processed", {
        "wcOrderId": wc_order_id,
        "email": email,
        "matchedOrders": len(our_orders),
    })


async def check_and_issue_rewards(db: AsyncIOMotorDatabase):
    """Check for referrals eligible for rewards and issue discount codes."""
    now = datetime.now(timezone.utc).isoformat()

    eligible = await db.referrals.find(
        {"status": "pending_reward", "rewardEligibleAt": {"$lte": now}},
        {"_id": 0}
    ).to_list(100)

    issued = 0
    for ref in eligible:
        # Verify at least one purchase has payment verified
        verified = any(p.get("paymentVerified") for p in ref.get("referredPurchases", []))
        if not verified:
            # Check again later or expire if too old
            created = ref.get("createdAt", "")
            if created and created < (datetime.now(timezone.utc) - timedelta(days=30)).isoformat():
                await db.referrals.update_one({"id": ref["id"]}, {"$set": {"status": "expired"}})
            continue

        # Generate discount code: 33% off single vial
        code = f"REFER33-{uuid.uuid4().hex[:6].upper()}"
        promo = {
            "id": str(uuid.uuid4()),
            "code": code,
            "discountType": "percentage",
            "discountValue": 33,
            "minOrder": 0,
            "maxUses": 1,
            "usedCount": 0,
            "isActive": True,
            "singleVialOnly": True,  # Custom flag - enforce in checkout
            "expiresAt": (datetime.now(timezone.utc) + timedelta(days=90)).isoformat(),
            "createdBy": "referral_system",
            "referralId": ref["id"],
            "createdAt": datetime.now(timezone.utc).isoformat(),
        }
        await db.promo_codes.insert_one(promo)

        await db.referrals.update_one(
            {"id": ref["id"]},
            {"$set": {"status": "rewarded", "discountCode": code, "rewardedAt": now}}
        )

        # Send reward email
        _send_referral_reward_email(ref["referrerEmail"], code)

        await _log_referral_event(db, "reward_issued", {
            "referralCode": ref["referralCode"],
            "referrerEmail": ref["referrerEmail"],
            "discountCode": code,
        })

        issued += 1

    return issued


def send_referral_email(email: str, referral_code: str, site_url: str):
    """Send referral link email after purchase."""
    referral_link = f"{site_url}?ref={referral_code}"

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">Share &amp; Earn 33% Off!</h1>
            <p style="color:#A1A1AA;font-size:14px;line-height:1.6;margin:0 0 24px;">
                Thank you for your purchase! Share your unique referral link on social media and earn a <strong style="color:#FF3B30;">33% discount</strong> on any single vial when someone makes a purchase.
            </p>

            <div style="background:#111;border:1px solid #FF3B30;padding:16px;margin-bottom:24px;text-align:center;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 8px;">YOUR REFERRAL LINK</p>
                <p style="color:#FF3B30;font-size:16px;font-weight:bold;margin:0;word-break:break-all;">
                    {referral_link}
                </p>
            </div>

            <h2 style="color:#fff;font-size:16px;margin:0 0 12px;">How to Share:</h2>
            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:16px;">
                <p style="color:#fff;font-size:14px;margin:0 0 8px;"><strong>Twitter/X:</strong> Tag <span style="color:#FF3B30;">@RedPepLabs</span></p>
                <p style="color:#A1A1AA;font-size:13px;margin:0;">Post your referral link and tag us in your tweet.</p>
            </div>
            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#fff;font-size:14px;margin:0 0 8px;"><strong>TikTok:</strong> Tag <span style="color:#FF3B30;">@redpepshop</span></p>
                <p style="color:#A1A1AA;font-size:13px;margin:0;">Mention your referral link in your video or bio.</p>
            </div>

            <div style="background:#FF9500;padding:1px 0;margin:24px 0;"></div>

            <div style="background:#111;border:1px solid #FF9500;padding:16px;margin-bottom:24px;">
                <p style="color:#FF9500;font-size:13px;font-weight:bold;margin:0 0 8px;">IMPORTANT: 7-DAY VERIFICATION PERIOD</p>
                <p style="color:#A1A1AA;font-size:13px;margin:0;line-height:1.5;">
                    After a verified purchase is made through your link, there is a <strong style="color:#fff;">7-day waiting period</strong> for share verification.
                    Once verified, your 33% discount code for any single vial (excluding bulk orders) will be automatically emailed to you.
                </p>
            </div>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(email, "Share & Earn 33% Off Your Next Order!", html)


def _send_referral_reward_email(email: str, discount_code: str):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">Your Referral Reward is Ready!</h1>
            <p style="color:#A1A1AA;font-size:14px;margin:0 0 24px;">
                Your referral has been verified. Here's your 33% discount code for any single vial:
            </p>
            <div style="background:#111;border:2px solid #34C759;padding:24px;margin-bottom:24px;text-align:center;">
                <p style="color:#34C759;font-size:28px;font-weight:bold;margin:0;letter-spacing:3px;">{discount_code}</p>
                <p style="color:#A1A1AA;font-size:12px;margin:8px 0 0;">33% off any single vial (excludes bulk orders) | Valid for 90 days</p>
            </div>
            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""
    return _send_email(email, "Your 33% Referral Reward Code!", html)


def send_referral_program_notification(emails: list, enabled: bool):
    """Notify mailing list when referral program is toggled."""
    if enabled:
        subject = "Referral Program Now Active - Earn 33% Off!"
        headline = "Our Referral Program is Live!"
        message = "Share your unique referral link with friends. When they make a purchase, you'll earn a <strong style='color:#FF3B30;'>33% discount</strong> on any single vial after a 7-day verification period."
    else:
        subject = "Referral Program Update"
        headline = "Referral Program Paused"
        message = "Our referral program has been temporarily paused. Existing referral codes will still be honored. Stay tuned for updates!"

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:22px;margin:0 0 12px;">{headline}</h1>
            <p style="color:#A1A1AA;font-size:14px;line-height:1.6;">{message}</p>
            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    sent = 0
    for email in emails:
        if _send_email(email, subject, html):
            sent += 1
    return sent


async def _log_referral_event(db: AsyncIOMotorDatabase, event: str, data: dict):
    doc = {
        "id": str(uuid.uuid4()),
        "event": event,
        "data": data,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.referral_logs.insert_one(doc)
