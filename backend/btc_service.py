"""Bitcoin payment service — direct address payment with live price conversion."""
import requests
import qrcode
import io
import base64
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

BTC_ADDRESS = "3PovuoNcr7rVcY5xqehLr32acjLATcXED7"


def get_btc_price_usd():
    """Fetch current BTC/USD price using multiple fallback APIs."""
    # 1. Blockchain.info (most reliable, no key needed)
    try:
        resp = requests.get("https://blockchain.info/ticker", timeout=10)
        if resp.status_code == 200:
            price = resp.json().get("USD", {}).get("last")
            if price:
                return float(price)
    except Exception as e:
        logger.warning(f"Blockchain.info price fetch failed: {e}")

    # 2. Kraken
    try:
        resp = requests.get("https://api.kraken.com/0/public/Ticker?pair=XBTUSD", timeout=10)
        if resp.status_code == 200:
            result = resp.json().get("result", {}).get("XXBTZUSD", {})
            price = result.get("c", [None])[0]  # Last trade close price
            if price:
                return float(price)
    except Exception as e:
        logger.warning(f"Kraken price fetch failed: {e}")

    # 3. Bitfinex
    try:
        resp = requests.get("https://api-pub.bitfinex.com/v2/ticker/tBTCUSD", timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and len(data) > 6:
                return float(data[6])  # Last price
    except Exception as e:
        logger.warning(f"Bitfinex price fetch failed: {e}")

    # 4. CoinGecko (often rate-limited on free tier)
    try:
        resp = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "bitcoin", "vs_currencies": "usd"},
            timeout=10,
        )
        if resp.status_code == 200:
            price = resp.json().get("bitcoin", {}).get("usd")
            if price:
                return float(price)
    except Exception as e:
        logger.warning(f"CoinGecko price fetch failed: {e}")

    logger.error("All BTC price APIs failed")
    return None


def usd_to_btc(usd_amount, btc_price):
    """Convert USD to BTC with 8 decimal precision."""
    if not btc_price or btc_price <= 0:
        return None
    return round(usd_amount / btc_price, 8)


def generate_btc_qr(address, btc_amount):
    """Generate a QR code for a BTC payment URI, returned as base64 PNG."""
    uri = f"bitcoin:{address}?amount={btc_amount}"
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
    qr.add_data(uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="white", back_color="#0A0A0A")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def create_btc_payment(order_total_usd):
    """Create BTC payment info for an order. Returns dict with address, amounts, QR."""
    btc_price = get_btc_price_usd()
    if not btc_price:
        return None

    btc_amount = usd_to_btc(order_total_usd, btc_price)
    qr_base64 = generate_btc_qr(BTC_ADDRESS, btc_amount)

    return {
        "address": BTC_ADDRESS,
        "btcAmount": btc_amount,
        "btcPrice": btc_price,
        "usdAmount": round(order_total_usd, 2),
        "qrCode": qr_base64,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
    }
