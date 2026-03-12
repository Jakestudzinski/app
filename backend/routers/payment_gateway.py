from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from database import db
from helpers import award_loyalty_points
from email_service import send_order_confirmation
from seed_export import export_seed_data
from datetime import datetime, timezone
import httpx
import uuid
import asyncio
import os
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PAYMENT_GATEWAY_URL = os.environ.get("PAYMENT_GATEWAY_URL", "")
PAYMENT_GATEWAY_SECRET = os.environ.get("PAYMENT_GATEWAY_SECRET", "")
GATEWAY_WEBHOOK_SECRET = os.environ.get("PAYMENT_GATEWAY_SECRET", "")

# Direct Stripe keys — used for local dev when gateway is not available
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")

# Site URL for return redirects
SITE_URL = os.environ.get("SITE_URL", "")

# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class CreateIntentRequest(BaseModel):
    amount: float
    customerEmail: Optional[str] = None
    customerName: Optional[str] = None
    orderId: Optional[str] = None
    shipping: Optional[dict] = None

class UpdateIntentRequest(BaseModel):
    paymentIntentId: str
    amount: float

class ConfirmPaymentRequest(BaseModel):
    paymentIntentId: str
    orderId: str
    ref: Optional[str] = None

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _generate_ref() -> str:
    """Generate an opaque reference for the payment gateway."""
    ts = int(datetime.now(timezone.utc).timestamp() * 1000)
    rand = uuid.uuid4().hex[:6]
    return f"rpl-{ts}-{rand}"


def _gateway_configured() -> bool:
    """True if the remote payment gateway is configured and the secret is real."""
    return bool(
        PAYMENT_GATEWAY_URL
        and PAYMENT_GATEWAY_SECRET
        and PAYMENT_GATEWAY_SECRET != "REPLACE_WITH_SECRET_FROM_GATEWAY_CLIENTS_JSON"
    )


def _direct_stripe_configured() -> bool:
    """True if local Stripe keys are set (dev fallback)."""
    return bool(STRIPE_SECRET_KEY and STRIPE_PUBLISHABLE_KEY)


def _get_description_tier(amount_cents: int) -> str:
    """Return a generic description based on amount (mirrors gateway logic)."""
    dollars = amount_cents / 100
    if dollars <= 100:
        return "Basic Technology Consultation"
    elif dollars <= 500:
        return "Mid Tier Technology Consultation"
    return "All-In Consultation"


def _get_return_url() -> str:
    """Build the return URL for Stripe redirect payments."""
    base = SITE_URL.rstrip("/") if SITE_URL else ""
    return f"{base}/checkout/success"


async def _create_intent_direct(amount_cents: int, ref: str) -> dict:
    """Create a PaymentIntent directly using local Stripe keys (dev fallback)."""
    import stripe
    stripe.api_key = STRIPE_SECRET_KEY

    pi = stripe.PaymentIntent.create(
        amount=amount_cents,
        currency="usd",
        description=_get_description_tier(amount_cents),
        metadata={
            "ref": ref,
            "source": "direct-dev",
            "clientId": "red-pepper",
        },
        automatic_payment_methods={"enabled": True},
    )

    return {
        "clientSecret": pi.client_secret,
        "paymentIntentId": pi.id,
        "publishableKey": STRIPE_PUBLISHABLE_KEY,
        "returnUrl": _get_return_url(),
    }


async def _update_intent_direct(payment_intent_id: str, amount_cents: int) -> dict:
    """Update a PaymentIntent directly using local Stripe keys (dev fallback)."""
    import stripe
    stripe.api_key = STRIPE_SECRET_KEY

    pi = stripe.PaymentIntent.modify(
        payment_intent_id,
        amount=amount_cents,
    )

    return {
        "clientSecret": pi.client_secret,
        "paymentIntentId": pi.id,
    }


async def _gateway_request(method: str, path: str, payload: dict) -> dict:
    """Make an authenticated request to the payment gateway."""
    url = f"{PAYMENT_GATEWAY_URL.rstrip('/')}/{path.lstrip('/')}"
    headers = {"x-gateway-secret": PAYMENT_GATEWAY_SECRET, "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=15.0) as client:
        if method == "POST":
            resp = await client.post(url, json=payload, headers=headers)
        elif method == "PUT":
            resp = await client.put(url, json=payload, headers=headers)
        else:
            resp = await client.get(url, headers=headers)
        if resp.status_code >= 400:
            logger.error(f"Gateway {method} {path} failed: {resp.status_code} {resp.text[:500]}")
            raise HTTPException(
                status_code=resp.status_code,
                detail=f"Payment gateway error: {resp.text[:200]}",
            )
        return resp.json()

# ---------------------------------------------------------------------------
# Layer 2: Bridge Routes
# ---------------------------------------------------------------------------

@router.post("/payment/create-intent")
async def create_payment_intent(body: CreateIntentRequest):
    """
    Create a PaymentIntent via the payment gateway.
    Falls back to direct Stripe if gateway is not configured (local dev).
    Returns clientSecret, paymentIntentId, publishableKey, returnUrl, ref.
    """
    ref = _generate_ref()
    amount_cents = int(round(body.amount * 100))

    if _gateway_configured():
        gateway_payload = {
            "amount": body.amount,
            "ref": ref,
        }
        try:
            result = await _gateway_request("POST", "create-intent", gateway_payload)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to create payment intent via gateway: {e}")
            raise HTTPException(status_code=502, detail="Failed to reach payment gateway")

    elif _direct_stripe_configured():
        logger.info("Gateway not configured — using direct Stripe (dev mode)")
        try:
            result = await _create_intent_direct(amount_cents, ref)
        except Exception as e:
            logger.error(f"Direct Stripe create-intent failed: {e}")
            raise HTTPException(status_code=502, detail=f"Stripe error: {e}")
    else:
        raise HTTPException(
            status_code=503,
            detail="Payment not configured. Set PAYMENT_GATEWAY_URL+SECRET or STRIPE_SECRET_KEY+STRIPE_PUBLISHABLE_KEY.",
        )

    # Persist the payment intent reference on the order if orderId provided
    if body.orderId:
        await db.orders.update_one(
            {"orderId": body.orderId},
            {"$set": {
                "stripePaymentIntentId": result.get("paymentIntentId"),
                "stripeRef": ref,
                "paymentMethod": "stripe",
            }},
        )

    return {
        "clientSecret": result.get("clientSecret"),
        "paymentIntentId": result.get("paymentIntentId"),
        "publishableKey": result.get("publishableKey"),
        "returnUrl": result.get("returnUrl"),
        "ref": ref,
    }


@router.put("/payment/create-intent")
async def update_payment_intent(body: UpdateIntentRequest):
    """
    Update a PaymentIntent amount (e.g. after promo code).
    Falls back to creating a new PI + cancelling the old one if update fails.
    """
    amount_cents = int(round(body.amount * 100))

    if not _gateway_configured() and _direct_stripe_configured():
        logger.info("Gateway not configured — updating PI directly (dev mode)")
        try:
            result = await _update_intent_direct(body.paymentIntentId, amount_cents)
            return {
                "clientSecret": result.get("clientSecret"),
                "paymentIntentId": result.get("paymentIntentId", body.paymentIntentId),
                "updated": True,
            }
        except Exception as e:
            logger.error(f"Direct Stripe update-intent failed: {e}")
            raise HTTPException(status_code=502, detail=f"Stripe error: {e}")

    if not _gateway_configured():
        raise HTTPException(status_code=503, detail="Payment not configured.")

    try:
        result = await _gateway_request("POST", "update-intent", {
            "paymentIntentId": body.paymentIntentId,
            "amount": body.amount,
        })
        return {
            "clientSecret": result.get("clientSecret"),
            "paymentIntentId": result.get("paymentIntentId", body.paymentIntentId),
            "updated": True,
        }
    except HTTPException as e:
        if e.status_code in (404, 405):
            logger.warning(
                f"Gateway update-intent failed ({e.status_code}), creating new PI and cancelling old"
            )
            ref = _generate_ref()
            new_result = await _gateway_request("POST", "create-intent", {
                "amount": body.amount,
                "ref": ref,
            })
            try:
                await _gateway_request("POST", "cancel-intent", {
                    "paymentIntentId": body.paymentIntentId,
                })
            except Exception as cancel_err:
                logger.warning(f"Failed to cancel old PI {body.paymentIntentId}: {cancel_err}")

            return {
                "clientSecret": new_result.get("clientSecret"),
                "paymentIntentId": new_result.get("paymentIntentId"),
                "publishableKey": new_result.get("publishableKey"),
                "returnUrl": new_result.get("returnUrl"),
                "ref": ref,
                "recreated": True,
            }
        raise


@router.post("/payment/confirm-stripe-payment")
async def confirm_stripe_payment(body: ConfirmPaymentRequest):
    """
    Called by the frontend after stripe.confirmPayment() succeeds inline (card).
    Marks the order as PAID, decrements inventory, awards loyalty, sends email.
    """
    order = await db.orders.find_one({"orderId": body.orderId}, {"_id": 0})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.get("paymentStatus") == "paid":
        return {"success": True, "message": "Order already paid"}

    if order.get("stripePaymentIntentId") and order["stripePaymentIntentId"] != body.paymentIntentId:
        logger.warning(
            f"PI mismatch on confirm: order has {order.get('stripePaymentIntentId')}, got {body.paymentIntentId}"
        )

    now = datetime.now(timezone.utc).isoformat()
    await db.orders.update_one(
        {"orderId": body.orderId},
        {"$set": {
            "paymentStatus": "paid",
            "status": "completed",
            "paidAt": now,
            "stripePaymentIntentId": body.paymentIntentId,
            "paymentMethod": "stripe",
        }},
    )

    # Track partner commission
    if order.get("partnerCommissionPending") and order.get("partnerId"):
        customer_email = order.get("customer", {}).get("email", "").lower()
        commissionable = round(order.get("total", 0) + order.get("loyaltyDiscount", 0), 2)
        rate = order.get("partnerCommissionRate", 0.20)
        commission = round(commissionable * rate, 2)
        await db.partner_commissions.insert_one({
            "partnerId": order["partnerId"],
            "orderId": order["orderId"],
            "customerEmail": customer_email,
            "orderTotal": round(order.get("total", 0), 2),
            "loyaltyPointsValue": order.get("loyaltyDiscount", 0),
            "commissionableAmount": commissionable,
            "commissionRate": rate,
            "commissionEarned": commission,
            "createdAt": now,
        })
        await db.orders.update_one(
            {"orderId": body.orderId},
            {"$set": {"partnerCommission": commission, "partnerCommissionPending": False}},
        )

    # Award loyalty points
    customer_email = order.get("customer", {}).get("email", "").lower()
    if customer_email:
        await award_loyalty_points(customer_email, body.orderId, order.get("total", 0))

    # Send confirmation email (non-blocking)
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, send_order_confirmation, order)

    # Convert abandoned cart
    if customer_email:
        await db.abandoned_carts.update_many(
            {"email": customer_email, "status": "abandoned"},
            {"$set": {"status": "converted", "convertedAt": now}},
        )

    await export_seed_data(db)

    return {"success": True, "orderId": body.orderId, "status": "paid"}


# ---------------------------------------------------------------------------
# Layer 2: Webhook Receiver
# ---------------------------------------------------------------------------

@router.post("/webhooks/payment-gateway")
async def payment_gateway_webhook(request: Request):
    """
    Receives forwarded Stripe webhook events from the gateway.
    The gateway authenticates via x-gateway-secret header.
    Payload: { event, paymentIntentId, ref, status, amount }
    """
    incoming_secret = request.headers.get("x-gateway-secret", "")
    if not GATEWAY_WEBHOOK_SECRET or incoming_secret != GATEWAY_WEBHOOK_SECRET:
        logger.warning("Payment gateway webhook: invalid or missing x-gateway-secret")
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    event_type = body.get("event", "")
    pi_id = body.get("paymentIntentId", "")
    ref = body.get("ref", "")
    status = body.get("status", "")

    logger.info(f"Payment gateway webhook: event={event_type} pi={pi_id} ref={ref} status={status}")

    # Find the order by stripe PI or ref
    order = None
    if pi_id:
        order = await db.orders.find_one({"stripePaymentIntentId": pi_id}, {"_id": 0})
    if not order and ref:
        order = await db.orders.find_one({"stripeRef": ref}, {"_id": 0})

    if not order:
        logger.warning(f"Payment gateway webhook: no order found for pi={pi_id} ref={ref}")
        return {"success": True, "message": "No matching order found"}

    # Handle payment_intent.succeeded
    if event_type in ("payment_intent.succeeded", "charge.succeeded") or status == "succeeded":
        if order.get("paymentStatus") != "paid":
            now = datetime.now(timezone.utc).isoformat()
            await db.orders.update_one(
                {"orderId": order["orderId"]},
                {"$set": {
                    "paymentStatus": "paid",
                    "status": "completed",
                    "paidAt": now,
                    "paymentMethod": "stripe",
                }},
            )

            # Partner commission
            if order.get("partnerCommissionPending") and order.get("partnerId"):
                customer_email = order.get("customer", {}).get("email", "").lower()
                commissionable = round(order.get("total", 0) + order.get("loyaltyDiscount", 0), 2)
                rate = order.get("partnerCommissionRate", 0.20)
                commission = round(commissionable * rate, 2)
                await db.partner_commissions.insert_one({
                    "partnerId": order["partnerId"],
                    "orderId": order["orderId"],
                    "customerEmail": customer_email,
                    "orderTotal": round(order.get("total", 0), 2),
                    "loyaltyPointsValue": order.get("loyaltyDiscount", 0),
                    "commissionableAmount": commissionable,
                    "commissionRate": rate,
                    "commissionEarned": commission,
                    "createdAt": now,
                })
                await db.orders.update_one(
                    {"orderId": order["orderId"]},
                    {"$set": {"partnerCommission": commission, "partnerCommissionPending": False}},
                )

            # Loyalty points
            customer_email = order.get("customer", {}).get("email", "").lower()
            if customer_email:
                await award_loyalty_points(customer_email, order["orderId"], order.get("total", 0))

            # Email
            loop = asyncio.get_event_loop()
            loop.run_in_executor(None, send_order_confirmation, order)

            # Convert abandoned cart
            if customer_email:
                await db.abandoned_carts.update_many(
                    {"email": customer_email, "status": "abandoned"},
                    {"$set": {"status": "converted", "convertedAt": now}},
                )

            await export_seed_data(db)

            logger.info(f"Order {order['orderId']} marked PAID via webhook")

    elif event_type == "payment_intent.payment_failed" or status == "failed":
        await db.orders.update_one(
            {"orderId": order["orderId"]},
            {"$set": {"paymentStatus": "failed", "stripeFailedAt": datetime.now(timezone.utc).isoformat()}},
        )
        logger.warning(f"Order {order['orderId']} payment FAILED via webhook")

    elif event_type == "payment_intent.canceled" or status == "canceled":
        await db.orders.update_one(
            {"orderId": order["orderId"]},
            {"$set": {"paymentStatus": "canceled"}},
        )
        logger.info(f"Order {order['orderId']} payment CANCELED via webhook")

    return {"success": True}
