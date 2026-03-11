import smtplib
import ssl
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

SMTP_HOST = os.environ.get("SMTP_HOST")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 465))
SMTP_USER = os.environ.get("SMTP_USER")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")
FROM_EMAIL = SMTP_USER


def _send_email(to_email: str, subject: str, html_body: str):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"Red Pepper Labs <{FROM_EMAIL}>"
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context, timeout=15) as server:
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(FROM_EMAIL, to_email, msg.as_string())
        logger.info(f"Email sent to {to_email}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False


def send_order_confirmation(order: dict):
    customer = order.get("customer", {})
    to_email = customer.get("email")
    if not to_email:
        return False

    items_html = ""
    for item in order.get("items", []):
        qty_label = f"{item.get('bulkQty', 1)} units" if item.get("isBulk") else f"{item.get('quantity', 1)} unit"
        items_html += f"""
        <tr>
            <td style="padding:10px 12px;border-bottom:1px solid #222;">{item.get('name')} ({item.get('dosage','')})</td>
            <td style="padding:10px 12px;border-bottom:1px solid #222;text-align:center;">{qty_label}</td>
            <td style="padding:10px 12px;border-bottom:1px solid #222;text-align:right;">${item.get('price', 0):.2f}</td>
        </tr>"""

    shipping = order.get("shippingAddress", {})
    address_lines = f"{shipping.get('address', '')}"
    if shipping.get("apartment"):
        address_lines += f", {shipping['apartment']}"
    address_lines += f"<br>{shipping.get('city', '')}, {shipping.get('state', '')} {shipping.get('zipCode', '')}"

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">Order Confirmed</h1>
            <p style="color:#A1A1AA;margin:0 0 24px;">Thank you for your order, {customer.get('firstName', '')}!</p>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#FF3B30;font-weight:bold;margin:0 0 4px;">Order #{order.get('orderId','')}</p>
                <p style="color:#A1A1AA;font-size:13px;margin:0;">Placed on {order.get('createdAt','')[:10]}</p>
            </div>

            <table style="width:100%;border-collapse:collapse;color:#fff;font-size:14px;margin-bottom:24px;">
                <thead>
                    <tr style="border-bottom:2px solid #FF3B30;">
                        <th style="padding:8px 12px;text-align:left;color:#A1A1AA;">Product</th>
                        <th style="padding:8px 12px;text-align:center;color:#A1A1AA;">Qty</th>
                        <th style="padding:8px 12px;text-align:right;color:#A1A1AA;">Price</th>
                    </tr>
                </thead>
                <tbody>{items_html}</tbody>
                <tfoot>
                    <tr><td colspan="2" style="padding:8px 12px;text-align:right;color:#A1A1AA;">Subtotal</td>
                        <td style="padding:8px 12px;text-align:right;">${order.get('subtotal', 0):.2f}</td></tr>
                    <tr><td colspan="2" style="padding:8px 12px;text-align:right;color:#A1A1AA;">Shipping</td>
                        <td style="padding:8px 12px;text-align:right;">${order.get('shippingCost', 15):.2f}</td></tr>
                    <tr><td colspan="2" style="padding:8px 12px;text-align:right;font-weight:bold;font-size:16px;">Total</td>
                        <td style="padding:8px 12px;text-align:right;font-weight:bold;font-size:16px;color:#FF3B30;">${order.get('total', 0):.2f}</td></tr>
                </tfoot>
            </table>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 4px;">SHIPPING TO</p>
                <p style="color:#fff;margin:0;font-size:14px;">
                    {customer.get('firstName','')} {customer.get('lastName','')}<br>
                    {address_lines}
                </p>
            </div>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 4px;">ESTIMATED DELIVERY</p>
                <p style="color:#fff;margin:0;font-size:14px;">5-7 business days via standard shipping</p>
            </div>

            <div style="text-align:center;margin-bottom:24px;">
                <a href="https://redpep.shop" style="display:inline-block;background:#FF3B30;color:#fff;padding:12px 32px;text-decoration:none;font-weight:bold;font-size:14px;">
                    Complete Payment at RedPep.shop
                </a>
            </div>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(to_email, f"Order Confirmation - {order.get('orderId','')}", html)


def send_tracking_email(order: dict, tracking_number: str, carrier: str = "USPS", shipped_items=None, shipment_label=""):
    """Send shipping confirmation email. Supports partial shipments."""
    customer = order.get("customer", {})
    to_email = customer.get("email")
    if not to_email:
        return False

    tracking_urls = {
        "USPS": f"https://tools.usps.com/go/TrackConfirmAction?tLabels={tracking_number}",
        "UPS": f"https://www.ups.com/track?tracknum={tracking_number}",
        "FedEx": f"https://www.fedex.com/fedextrack/?trknbr={tracking_number}",
    }
    tracking_url = tracking_urls.get(carrier, tracking_urls["USPS"])

    # Build items section for partial shipments
    items_html = ""
    if shipped_items and len(shipped_items) > 0:
        items_rows = ""
        for item in shipped_items:
            items_rows += f'<tr><td style="padding:4px 0;color:#fff;font-size:13px;">{item.get("name","")} {item.get("dosage","")}</td><td style="padding:4px 0;color:#A1A1AA;font-size:13px;text-align:right;">x{item.get("quantity",1)}</td></tr>'
        items_html = f"""
            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 8px;">ITEMS IN THIS SHIPMENT</p>
                <table style="width:100%;">{items_rows}</table>
            </div>"""

    title = f"Shipment {shipment_label} Shipped!" if shipment_label else "Your Order Has Shipped!"
    subject_label = f" (Shipment {shipment_label})" if shipment_label else ""

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">{title}</h1>
            <p style="color:#A1A1AA;margin:0 0 24px;">Great news, {customer.get('firstName', '')}! {"Part of your" if shipment_label else "Your"} order is on the way.</p>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#FF3B30;font-weight:bold;margin:0 0 8px;">Order #{order.get('orderId','')}</p>
                <p style="color:#A1A1AA;font-size:13px;margin:0 0 4px;">Carrier: {carrier}</p>
                <p style="color:#fff;font-size:16px;font-weight:bold;margin:0;">Tracking: {tracking_number}</p>
            </div>

            {items_html}

            <div style="text-align:center;margin-bottom:24px;">
                <a href="{tracking_url}" style="display:inline-block;background:#FF3B30;color:#fff;padding:12px 32px;text-decoration:none;font-weight:bold;font-size:14px;">
                    Track Your Package
                </a>
            </div>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 4px;">ESTIMATED DELIVERY</p>
                <p style="color:#fff;margin:0;font-size:14px;">3-5 business days</p>
            </div>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(to_email, f"Shipping Confirmation{subject_label} - {order.get('orderId','')}", html)


def send_contact_email(name: str, email: str, inquiry_type: str, subject: str, message: str):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <h1 style="color:#fff;font-size:20px;margin:0 0 16px;">New Contact Form Submission</h1>
            <table style="width:100%;color:#fff;font-size:14px;">
                <tr><td style="padding:6px 0;color:#A1A1AA;width:120px;">Name</td><td>{name}</td></tr>
                <tr><td style="padding:6px 0;color:#A1A1AA;">Email</td><td><a href="mailto:{email}" style="color:#FF3B30;">{email}</a></td></tr>
                <tr><td style="padding:6px 0;color:#A1A1AA;">Type</td><td>{inquiry_type}</td></tr>
                <tr><td style="padding:6px 0;color:#A1A1AA;">Subject</td><td>{subject}</td></tr>
            </table>
            <div style="background:#111;border:1px solid #222;padding:16px;margin-top:16px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 8px;">MESSAGE</p>
                <p style="color:#fff;margin:0;font-size:14px;white-space:pre-wrap;">{message}</p>
            </div>
        </div>
    </div>"""

    return _send_email(FROM_EMAIL, f"[Contact Form] {subject}", html)



def send_blast_email(to_email: str, subject: str, html_body: str):
    wrapped = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:48px;width:48px;margin-bottom:16px;" />
            {html_body}
            <div style="border-top:1px solid #222;margin-top:24px;padding-top:16px;">
                <p style="color:#52525B;font-size:11px;text-align:center;margin:0;">
                    Red Pepper Labs | support@redpep.shop<br>
                    FOR RESEARCH PURPOSES ONLY
                </p>
            </div>
        </div>
    </div>"""
    return _send_email(to_email, subject, wrapped)



def send_abandoned_cart_email(cart: dict):
    to_email = cart.get("email")
    if not to_email:
        return False

    items_html = ""
    for item in cart.get("items", []):
        items_html += f"""
        <tr>
            <td style="padding:10px 12px;border-bottom:1px solid #222;color:#fff;">{item.get('name', '')} ({item.get('dosage', '')})</td>
            <td style="padding:10px 12px;border-bottom:1px solid #222;text-align:right;color:#fff;">${item.get('price', 0):.2f}</td>
        </tr>"""

    reminder_num = cart.get("reminderCount", 0)
    if reminder_num == 0:
        subject_line = "You left something behind..."
        headline = "Still Thinking It Over?"
        message = "We noticed you left some items in your cart. They're still waiting for you!"
    elif reminder_num == 1:
        subject_line = "Your cart is about to expire"
        headline = "Don't Miss Out!"
        message = "Your selected research peptides are still available, but we can't hold them forever."
    else:
        subject_line = "Last chance - your cart items are waiting"
        headline = "Final Reminder"
        message = "This is your last reminder. Complete your order before these items are gone."

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">{headline}</h1>
            <p style="color:#A1A1AA;margin:0 0 24px;font-size:14px;">{message}</p>

            <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:24px;">
                <thead>
                    <tr style="border-bottom:2px solid #FF3B30;">
                        <th style="padding:8px 12px;text-align:left;color:#A1A1AA;">Product</th>
                        <th style="padding:8px 12px;text-align:right;color:#A1A1AA;">Price</th>
                    </tr>
                </thead>
                <tbody>{items_html}</tbody>
                <tfoot>
                    <tr>
                        <td style="padding:12px;text-align:right;font-weight:bold;color:#A1A1AA;">Subtotal</td>
                        <td style="padding:12px;text-align:right;font-weight:bold;font-size:18px;color:#FF3B30;">${cart.get('subtotal', 0):.2f}</td>
                    </tr>
                </tfoot>
            </table>

            <div style="text-align:center;margin-bottom:24px;">
                <a href="https://redpep.shop" style="display:inline-block;background:#FF3B30;color:#fff;padding:14px 40px;text-decoration:none;font-weight:bold;font-size:16px;">
                    Complete Your Order
                </a>
            </div>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(to_email, subject_line, html)


def send_refund_email(order: dict, refund_amount: float, refund_reason: str = ""):
    """Send refund notification email to customer."""
    customer = order.get("customer", {})
    to_email = customer.get("email")
    if not to_email:
        return False

    reason_block = ""
    if refund_reason:
        reason_block = f'<p style="color:#A1A1AA;font-size:13px;margin:0 0 16px;">Reason: {refund_reason}</p>'

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF3B30,#FF9500);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#fff;font-size:24px;margin:0 0 8px;">Refund Processed</h1>
            <p style="color:#A1A1AA;margin:0 0 24px;font-size:14px;">
                Hi {customer.get('firstName', 'there')}, a refund has been processed for your order.
            </p>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#FF3B30;font-weight:bold;margin:0 0 8px;">Order #{order.get('orderId','')}</p>
                <p style="color:#A1A1AA;font-size:13px;margin:0 0 4px;">Original Total: ${order.get('total', 0):.2f}</p>
            </div>

            <div style="background:#111;border:2px solid #34C759;padding:24px;margin-bottom:24px;text-align:center;">
                <p style="color:#34C759;font-size:10px;letter-spacing:2px;margin:0 0 8px;">REFUND AMOUNT</p>
                <p style="color:#34C759;font-size:32px;font-weight:bold;margin:0;">${refund_amount:.2f}</p>
            </div>

            {reason_block}

            <p style="color:#A1A1AA;font-size:13px;line-height:1.6;margin:0 0 24px;">
                This refund will be returned to your original payment method. Please allow 5-10 business days for the refund to appear on your statement.
            </p>

            <p style="color:#A1A1AA;font-size:13px;">
                If you have any questions about this refund, please contact us at
                <a href="mailto:support@redpep.shop" style="color:#FF3B30;">support@redpep.shop</a>.
            </p>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(to_email, f"Refund Processed - Order #{order.get('orderId','')}", html)


def send_btc_confirmed_email(order: dict):
    """Send BTC payment confirmed email to customer."""
    customer = order.get("customer", {})
    to_email = customer.get("email")
    if not to_email:
        return False

    btc = order.get("btcPayment", {})
    btc_amount = btc.get("btcAmount", "N/A")

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#0A0A0A;color:#fff;">
        <div style="background:linear-gradient(to right,#FF9500,#34C759);padding:3px 0;"></div>
        <div style="padding:32px 24px;">
            <img src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                 alt="Red Pepper Labs" style="height:64px;width:64px;margin-bottom:16px;" />
            <h1 style="color:#34C759;font-size:24px;margin:0 0 8px;">Payment Confirmed!</h1>
            <p style="color:#A1A1AA;margin:0 0 24px;font-size:14px;">
                Hi {customer.get('firstName', 'there')}, your Bitcoin payment has been received and verified.
            </p>

            <div style="background:#111;border:2px solid #34C759;padding:24px;margin-bottom:24px;text-align:center;">
                <p style="color:#34C759;font-size:10px;letter-spacing:2px;margin:0 0 8px;">PAYMENT RECEIVED</p>
                <p style="color:#34C759;font-size:28px;font-weight:bold;margin:0;">{btc_amount} BTC</p>
                <p style="color:#A1A1AA;font-size:13px;margin:4px 0 0;">(${order.get('total', 0):.2f} USD)</p>
            </div>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#FF3B30;font-weight:bold;margin:0 0 8px;">Order #{order.get('orderId','')}</p>
                <table style="width:100%;color:#A1A1AA;font-size:13px;">
                    <tr><td style="padding:4px 0;">Status:</td><td style="padding:4px 0;text-align:right;color:#34C759;font-weight:bold;">Paid</td></tr>
                    <tr><td style="padding:4px 0;">Order Total:</td><td style="padding:4px 0;text-align:right;color:#fff;">${order.get('total', 0):.2f}</td></tr>
                </table>
            </div>

            <div style="background:#111;border:1px solid #222;padding:16px;margin-bottom:24px;">
                <p style="color:#A1A1AA;font-size:12px;margin:0 0 4px;">WHAT'S NEXT</p>
                <p style="color:#fff;margin:0;font-size:14px;line-height:1.6;">
                    Your order is now being processed and prepared for shipment.
                    You'll receive another email with tracking information once your package ships.
                </p>
            </div>

            <div style="text-align:center;margin-bottom:24px;">
                <a href="https://redpep.shop/track-order" style="display:inline-block;background:#FF3B30;color:#fff;padding:12px 32px;text-decoration:none;font-weight:bold;font-size:14px;">
                    Track Your Order
                </a>
            </div>

            <p style="color:#52525B;font-size:11px;text-align:center;margin:24px 0 0;">
                FOR RESEARCH PURPOSES ONLY. Not for human consumption.<br>
                Red Pepper Labs | support@redpep.shop
            </p>
        </div>
    </div>"""

    return _send_email(to_email, f"Payment Confirmed - Order #{order.get('orderId','')}", html)
