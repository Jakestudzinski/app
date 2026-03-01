import requests
from requests.auth import HTTPBasicAuth
import os
import logging

logger = logging.getLogger(__name__)


WC_PRODUCT_MAP = {
    "glp3-10mg": 14, "glp3-20mg": 16, "bpc157-10mg": 18, "motsc-10mg": 20,
    "tesa-10mg": 22, "5am1q-50mg": 24, "pinealon-10mg": 26, "bpc-tb-combo": 28,
    "ghkcu-100mg": 30, "bac-water": 32, "glp1-10mg-bulk": 34, "glp2-20mg-bulk": 36,
    "tb500-10mg-bulk": 38, "igf-1mg-bulk": 40, "cagrilintide-10mg-bulk": 42,
    "nad-500mg-bulk": 44, "glow70-70mg-bulk": 46, "klow80-80mg-bulk": 48,
    "aod9604-5mg-bulk": 50, "ipamorelin-5mg-bulk": 52, "ss31-10mg-bulk": 54,
    "dsip-10mg-bulk": 56, "kpv-10mg-bulk": 58, "epit-10mg-bulk": 60,
    "pt141-10mg-bulk": 62, "semax-10mg-bulk": 64, "selank-10mg-bulk": 66,
    "mt2-10mg-bulk": 68, "glutathione-750mcg-bulk": 70, "sermorelin-10mg-bulk": 72,
}


def create_wc_refund(wc_order_id, amount, reason="", db_wc_config=None):
    """Issue a refund through WooCommerce."""
    if db_wc_config:
        wc_url = db_wc_config.get("url", "")
        wc_key = db_wc_config.get("key", "")
        wc_secret = db_wc_config.get("secret", "")
    else:
        wc_url = os.environ.get("WC_STORE_URL", "")
        wc_key = os.environ.get("WC_CONSUMER_KEY", "")
        wc_secret = os.environ.get("WC_CONSUMER_SECRET", "")

    if wc_url and "checkout" not in wc_url and "redpep" in wc_url:
        wc_url = wc_url.replace("redpep.shop", "checkout.redpep.shop")
    if not wc_url:
        wc_url = "https://checkout.redpep.shop"

    if not wc_url or not wc_key or not wc_secret:
        logger.warning("WooCommerce credentials missing for refund")
        return None

    try:
        api_url = f"{wc_url.rstrip('/')}/wp-json/wc/v3/orders/{wc_order_id}/refunds"
        auth = HTTPBasicAuth(wc_key, wc_secret)
        refund_data = {"amount": str(amount), "reason": reason, "api_refund": True}
        resp = requests.post(api_url, json=refund_data, auth=auth, timeout=15)

        if resp.status_code in (200, 201):
            result = resp.json()
            logger.info(f"WooCommerce refund issued: order #{wc_order_id}, amount ${amount}, refund_id {result.get('id')}")
            return {"refund_id": result.get("id"), "amount": amount}
        else:
            logger.error(f"WooCommerce refund failed: {resp.status_code} - {resp.text[:500]}")
            return {"error": f"WooCommerce returned {resp.status_code}: {resp.text[:200]}"}
    except Exception as e:
        logger.error(f"WooCommerce refund API error: {e}")
        return {"error": str(e)}


def create_wc_order(order_doc, db_wc_config=None):
    """Create an order on WooCommerce and return the payment URL."""
    # Use DB config first (set via admin), then fall back to env
    if db_wc_config:
        wc_url = db_wc_config.get("url", "")
        wc_key = db_wc_config.get("key", "")
        wc_secret = db_wc_config.get("secret", "")
    else:
        wc_url = os.environ.get("WC_STORE_URL", "")
        wc_key = os.environ.get("WC_CONSUMER_KEY", "")
        wc_secret = os.environ.get("WC_CONSUMER_SECRET", "")

    # Override: always use checkout subdomain
    if wc_url and "checkout" not in wc_url and "redpep" in wc_url:
        wc_url = wc_url.replace("redpep.shop", "checkout.redpep.shop")
    if not wc_url:
        wc_url = "https://checkout.redpep.shop"

    if not wc_url or not wc_key or not wc_secret:
        logger.warning(f"WooCommerce credentials not configured: url={bool(wc_url)}, key={bool(wc_key)}, secret={bool(wc_secret)}")
        return None

    customer = order_doc.get("customer", {})
    shipping = order_doc.get("shippingAddress", {})

    billing = {
        "first_name": customer.get("firstName", ""),
        "last_name": customer.get("lastName", ""),
        "email": customer.get("email", ""),
        "phone": customer.get("phone", ""),
        "address_1": shipping.get("address", ""),
        "address_2": shipping.get("apartment", ""),
        "city": shipping.get("city", ""),
        "state": shipping.get("state", ""),
        "postcode": shipping.get("zipCode", ""),
        "country": "US",
    }

    shipping_addr = {
        "first_name": customer.get("firstName", ""),
        "last_name": customer.get("lastName", ""),
        "address_1": shipping.get("address", ""),
        "address_2": shipping.get("apartment", ""),
        "city": shipping.get("city", ""),
        "state": shipping.get("state", ""),
        "postcode": shipping.get("zipCode", ""),
        "country": "US",
    }

    line_items = []
    fee_lines = []
    for item in order_doc.get("items", []):
        qty = item.get("quantity", 1)
        product_id = WC_PRODUCT_MAP.get(item.get("productId"))
        item_total = round(item.get("price", 0) * qty, 2)

        if product_id:
            line_items.append({
                "product_id": product_id,
                "quantity": qty,
                "subtotal": str(item_total),
                "total": str(item_total),
            })
        else:
            item_name = f"{item.get('name', '')} {item.get('dosage', '')}".strip()
            if qty > 1:
                item_name = f"{item_name} x{qty}"
            fee_lines.append({
                "name": item_name,
                "total": str(item_total),
                "tax_status": "none",
            })

    wc_data = {
        "payment_method": "woocommerce_payments",
        "payment_method_title": "Credit Card",
        "set_paid": False,
        "billing": billing,
        "shipping": shipping_addr,
        "line_items": line_items,
        "shipping_lines": [
            {
                "method_id": "flat_rate",
                "method_title": "Flat Rate Shipping",
                "total": str(order_doc.get("shippingCost", 15)),
            }
        ],
        "meta_data": [
            {"key": "rpl_order_id", "value": order_doc.get("orderId", "")},
        ],
    }

    if fee_lines:
        wc_data["fee_lines"] = fee_lines

    # Add discount as a negative fee line (append, don't overwrite)
    discount = order_doc.get("discount", 0)
    if discount > 0:
        if "fee_lines" not in wc_data:
            wc_data["fee_lines"] = []
        wc_data["fee_lines"].append({
            "name": f"Promo: {order_doc.get('promoCode', 'DISCOUNT')}",
            "total": str(-discount),
            "tax_status": "none",
        })

    # Add loyalty discount as a negative fee line
    loyalty_discount = order_doc.get("loyaltyDiscount", 0)
    if loyalty_discount > 0:
        if "fee_lines" not in wc_data:
            wc_data["fee_lines"] = []
        points_used = order_doc.get("loyaltyPointsUsed", 0)
        wc_data["fee_lines"].append({
            "name": f"Loyalty Points ({points_used} pts)",
            "total": str(-loyalty_discount),
            "tax_status": "none",
        })

    try:
        api_url = f"{wc_url.rstrip('/')}/wp-json/wc/v3/orders"
        auth = HTTPBasicAuth(wc_key, wc_secret)
        resp = requests.post(api_url, json=wc_data, auth=auth, timeout=15)

        if resp.status_code in (200, 201):
            result = resp.json()
            payment_url = result.get("payment_url")
            wc_order_id = result.get("id")
            logger.info(f"WooCommerce order created: #{wc_order_id}, payment_url: {payment_url}")
            return {
                "payment_url": payment_url,
                "wc_order_id": wc_order_id,
            }
        else:
            logger.error(f"WooCommerce order creation failed: {resp.status_code} - {resp.text[:500]}")
            return None
    except Exception as e:
        logger.error(f"WooCommerce API error: {e}")
        return None
