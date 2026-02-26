import requests
from requests.auth import HTTPBasicAuth
import os
import logging

logger = logging.getLogger(__name__)


def create_wc_order(order_doc):
    """Create an order on WooCommerce and return the payment URL."""
    wc_url = os.environ.get("WC_STORE_URL")
    wc_key = os.environ.get("WC_CONSUMER_KEY")
    wc_secret = os.environ.get("WC_CONSUMER_SECRET")

    if not wc_url or not wc_key or not wc_secret:
        logger.warning("WooCommerce credentials not configured")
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
        item_name = f"{item.get('name', '')} {item.get('dosage', '')}".strip()
        if qty > 1:
            item_name = f"{item_name} x{qty}"
        item_total = round(item.get("price", 0) * item.get("quantity", 1), 2)
        fee_lines.append({
            "name": item_name,
            "total": str(item_total),
            "tax_status": "none",
        })

    # Add shipping as a fee or use shipping lines
    wc_data = {
        "payment_method": "",
        "payment_method_title": "",
        "set_paid": False,
        "billing": billing,
        "shipping": shipping_addr,
        "fee_lines": fee_lines,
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

    # Add discount as a coupon line or fee
    discount = order_doc.get("discount", 0)
    if discount > 0:
        wc_data["fee_lines"] = [
            {
                "name": f"Promo: {order_doc.get('promoCode', 'DISCOUNT')}",
                "total": str(-discount),
            }
        ]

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
