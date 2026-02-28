from fastapi import APIRouter, HTTPException, Depends, Request
from database import db
from auth import verify_token, verify_customer_token
from helpers import get_loyalty_settings, get_customer_tier, DEFAULT_TIERS
from email_service import _send_email
from datetime import datetime, timezone, timedelta
import re
import uuid
import asyncio
import logging
import ssl
import socket
from urllib.parse import urlparse

logger = logging.getLogger(__name__)
router = APIRouter()


# --- Price scraping ---

def _scrape_competitor_price(url: str):
    """Scrape a competitor URL and extract the product price."""
    import requests as http_requests
    from bs4 import BeautifulSoup
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        resp = http_requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        if resp.status_code != 200:
            return None, "Could not access the URL"

        soup = BeautifulSoup(resp.text, "lxml")

        # Strategy 1: Schema.org product price
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                import json
                data = json.loads(script.string)
                items = data if isinstance(data, list) else [data]
                for item in items:
                    if item.get("@type") == "Product":
                        offers = item.get("offers", {})
                        if isinstance(offers, list):
                            offers = offers[0] if offers else {}
                        price = offers.get("price") or offers.get("lowPrice")
                        if price:
                            return float(price), None
            except Exception:
                continue

        # Strategy 2: meta og:price
        meta_price = soup.find("meta", property="product:price:amount") or soup.find("meta", attrs={"name": "price"})
        if meta_price and meta_price.get("content"):
            try:
                return float(meta_price["content"].replace(",", "")), None
            except ValueError:
                pass

        # Strategy 3: Common price CSS selectors
        price_selectors = [
            ".price", ".product-price", ".Price", "[data-price]",
            ".woocommerce-Price-amount", ".current-price", ".sale-price",
            "#priceblock_ourprice", ".a-price-whole", ".ProductPrice",
            ".price--main", "span.price", ".product__price",
        ]
        for sel in price_selectors:
            el = soup.select_one(sel)
            if el:
                text = el.get_text(strip=True)
                match = re.search(r'\$?([\d,]+\.?\d*)', text)
                if match:
                    price = float(match.group(1).replace(",", ""))
                    if 0.01 < price < 50000:
                        return price, None

        # Strategy 4: Regex scan of visible text for prices
        body_text = soup.get_text()
        prices = re.findall(r'\$\s*([\d,]+\.?\d{0,2})', body_text)
        if prices:
            valid_prices = []
            for p in prices:
                try:
                    val = float(p.replace(",", ""))
                    if 1 < val < 5000:
                        valid_prices.append(val)
                except ValueError:
                    continue
            if valid_prices:
                return min(valid_prices), None

        return None, "Could not extract a price from this page"
    except Exception as e:
        if "Timeout" in type(e).__name__:
            return None, "The competitor page took too long to respond"
        if "ConnectionError" in type(e).__name__:
            return None, "Could not connect to the competitor URL"
        logger.error(f"Price scrape error: {e}")
        return None, "An error occurred while verifying the competitor price"


# --- URL Safety Scanner ---

def scan_url_safety(url: str) -> dict:
    """Perform comprehensive security scanning on a submitted URL."""
    import requests as req_lib
    from bs4 import BeautifulSoup
    risks = []
    warnings = []
    score = 0

    parsed = urlparse(url)
    domain = parsed.hostname or ""
    scheme = parsed.scheme

    # 1. URL Structure Checks
    try:
        socket.inet_aton(domain)
        risks.append("URL uses raw IP address instead of domain name")
        score += 30
    except socket.error:
        pass

    parts = domain.split(".")
    if len(parts) > 4:
        risks.append(f"Excessive subdomains ({len(parts)} levels) — common phishing pattern")
        score += 20

    suspicious_tlds = [".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".buzz", ".club", ".icu", ".cam", ".rest", ".surf"]
    if any(domain.endswith(tld) for tld in suspicious_tlds):
        risks.append(f"Suspicious top-level domain: {domain.split('.')[-1]}")
        score += 25

    if "%00" in url or "%2e%2e" in url.lower() or "@" in parsed.netloc:
        risks.append("URL contains obfuscation characters (null bytes, encoded dots, or @ symbols)")
        score += 30

    if len(url) > 500:
        warnings.append(f"Unusually long URL ({len(url)} chars)")
        score += 10

    if scheme != "https":
        risks.append("Site does not use HTTPS encryption")
        score += 15

    # 2. SSL Certificate Check
    if scheme == "https":
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
                s.settimeout(5)
                s.connect((domain, 443))
                cert = s.getpeercert()
                import datetime as dt
                not_after = ssl.cert_time_to_seconds(cert["notAfter"])
                if not_after < dt.datetime.now().timestamp():
                    risks.append("SSL certificate is EXPIRED")
                    score += 25
                cn = dict(x[0] for x in cert.get("subject", [()])).get("commonName", "")
                san = [entry[1] for entry in cert.get("subjectAltName", []) if entry[0] == "DNS"]
                all_names = [cn] + san
                domain_matched = any(
                    d == domain or (d.startswith("*.") and domain.endswith(d[1:]))
                    for d in all_names
                )
                if not domain_matched:
                    risks.append(f"SSL certificate doesn't match domain (cert: {cn})")
                    score += 20
        except ssl.SSLError as e:
            risks.append(f"SSL certificate error: {str(e)[:80]}")
            score += 25
        except (socket.timeout, socket.error, OSError):
            warnings.append("Could not verify SSL certificate (connection failed)")
            score += 5

    # 3. HTTP Response Analysis
    try:
        resp = req_lib.get(url, timeout=8, allow_redirects=True, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

        if len(resp.history) > 3:
            redirect_domains = [urlparse(r.url).hostname for r in resp.history]
            risks.append(f"Excessive redirects ({len(resp.history)} hops) through: {', '.join(set(redirect_domains))}")
            score += 20
        elif len(resp.history) > 0:
            final_domain = urlparse(resp.url).hostname
            if final_domain != domain:
                warnings.append(f"Redirects to different domain: {final_domain}")
                score += 10

        content_type = resp.headers.get("Content-Type", "")
        if "text/html" not in content_type and "application/json" not in content_type:
            warnings.append(f"Unexpected content type: {content_type}")
            score += 10

        if "text/html" in content_type:
            html = resp.text[:50000]
            html_lower = html.lower()

            malware_patterns = [
                (r'<iframe[^>]+style\s*=\s*["\'].*?display\s*:\s*none', "Hidden iframe detected (common malware vector)"),
                (r'document\.write\s*\(\s*unescape', "Obfuscated JavaScript (unescape pattern)"),
                (r'eval\s*\(\s*atob', "Obfuscated JavaScript (base64 eval)"),
                (r'eval\s*\(\s*String\.fromCharCode', "Obfuscated JavaScript (charcode eval)"),
                (r'window\.location\s*=\s*["\']data:', "Data URI redirect (potential exploit)"),
            ]
            for pattern, reason in malware_patterns:
                if re.search(pattern, html, re.IGNORECASE):
                    risks.append(reason)
                    score += 30

            phishing_keywords = ["verify your account", "confirm your identity", "suspended your account",
                                 "update your payment", "unusual activity detected", "click here immediately"]
            found_phishing = [kw for kw in phishing_keywords if kw in html_lower]
            if len(found_phishing) >= 2:
                risks.append(f"Multiple phishing keywords detected: {', '.join(found_phishing[:3])}")
                score += 25

            if re.search(r'<meta[^>]+refresh[^>]+url\s*=\s*["\'][^"\']*\.(exe|msi|bat|cmd|scr|js|vbs)', html, re.IGNORECASE):
                risks.append("Auto-download of executable file detected")
                score += 40

            crypto_scam = ["send bitcoin", "wallet address", "double your crypto", "guaranteed return"]
            found_crypto = [kw for kw in crypto_scam if kw in html_lower]
            if len(found_crypto) >= 2:
                risks.append(f"Cryptocurrency scam indicators: {', '.join(found_crypto[:3])}")
                score += 25

            soup = BeautifulSoup(html, "html.parser")
            scripts = soup.find_all("script", src=True)
            ext_scripts = [s["src"] for s in scripts if s["src"].startswith("http") and domain not in s["src"]]
            if len(ext_scripts) > 15:
                warnings.append(f"High number of external scripts ({len(ext_scripts)}) — potential tracking/malware")
                score += 10

    except req_lib.exceptions.SSLError:
        risks.append("SSL verification failed during content fetch")
        score += 20
    except req_lib.exceptions.ConnectionError:
        risks.append("Could not connect to site — may be offline or blocking requests")
        score += 15
    except req_lib.exceptions.Timeout:
        warnings.append("Site took too long to respond (>8s)")
        score += 5
    except Exception as e:
        warnings.append(f"Scan error: {str(e)[:60]}")
        score += 5

    if score >= 40:
        level = "high"
    elif score >= 20:
        level = "medium"
    else:
        level = "low"

    return {
        "riskLevel": level,
        "riskScore": score,
        "risks": risks,
        "warnings": warnings,
        "domain": domain,
        "usesHttps": scheme == "https",
        "scannedAt": datetime.now(timezone.utc).isoformat(),
    }


# --- Customer Price Match Endpoints ---

@router.post("/price-match/check")
async def price_match_check(body: dict, request: Request, email: str = Depends(verify_customer_token)):
    """Check a competitor URL and return the matched price. Gold & Platinum only. 1 per week."""
    url = body.get("url", "").strip()
    product_id = body.get("productId", "")
    is_bulk = body.get("isBulk", False)

    if not url or not product_id:
        raise HTTPException(status_code=400, detail="URL and product ID required")

    if not re.match(r'^https?://', url):
        raise HTTPException(status_code=400, detail="Please enter a valid URL starting with http:// or https://")

    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0))
    tier = get_customer_tier(lifetime, tiers)

    if tier["name"] not in ("Gold", "Platinum"):
        raise HTTPException(status_code=403, detail="Price Match is exclusive to Gold & Platinum members")

    one_week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent_checks = await db.price_match_log.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
        "status": {"$in": ["matched", "manual_approved"]}
    })
    recent_manual = await db.price_match_requests.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
    })
    if recent_checks + recent_manual >= 1:
        raise HTTPException(status_code=429, detail="You can submit one price match per week. Please try again next week.")

    pricing = await db.product_pricing.find_one({"productId": product_id}, {"_id": 0})
    if is_bulk:
        our_price = pricing.get("bulkPrice") if pricing else None
    else:
        our_price = pricing.get("singlePrice") if pricing else None
    if not our_price:
        raise HTTPException(status_code=400, detail="Product price not configured for matching")

    floor_doc = await db.price_match_floors.find_one({"productId": product_id}, {"_id": 0})
    if is_bulk:
        floor_price = floor_doc.get("floorPriceBulk", 0) if floor_doc else 0
    else:
        floor_price = floor_doc.get("floorPriceSingle", floor_doc.get("floorPrice", 0)) if floor_doc else 0

    loop = asyncio.get_event_loop()
    competitor_price, error = await loop.run_in_executor(None, _scrape_competitor_price, url)

    if error or competitor_price is None:
        await db.price_match_log.insert_one({
            "email": email,
            "productId": product_id,
            "competitorUrl": url,
            "status": "verification_failed",
            "error": error or "Could not verify price",
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })
        return {
            "success": False,
            "error": error or "We had trouble verifying the price on that page. Please ensure the URL leads directly to a product page with a visible price.",
        }

    if competitor_price < floor_price:
        await db.price_match_log.insert_one({
            "email": email,
            "productId": product_id,
            "competitorUrl": url,
            "competitorPrice": competitor_price,
            "floorPrice": floor_price,
            "status": "below_floor",
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })
        return {
            "success": False,
            "belowFloor": True,
            "competitorPrice": competitor_price,
            "floorPrice": floor_price,
            "message": f"We're sorry — the price ${competitor_price:.2f} is below our minimum threshold for this product. We can't match prices that low, but you can use your reward points to bring the price down even further!",
        }

    matched_price = round(competitor_price - 1, 2)
    if matched_price < floor_price:
        matched_price = floor_price

    match_id = str(uuid.uuid4())[:12]
    await db.price_match_log.insert_one({
        "matchId": match_id,
        "email": email,
        "productId": product_id,
        "competitorUrl": url,
        "competitorPrice": competitor_price,
        "matchedPrice": matched_price,
        "originalPrice": our_price,
        "isBulk": is_bulk,
        "status": "matched",
        "ip_address": client_ip,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    await db.customer_price_matches.update_one(
        {"email": email, "productId": product_id, "isBulk": is_bulk},
        {"$set": {
            "matchId": match_id,
            "matchedPrice": matched_price,
            "competitorPrice": competitor_price,
            "competitorUrl": url,
            "originalPrice": our_price,
            "isBulk": is_bulk,
            "ip_address": client_ip,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
        }},
        upsert=True,
    )

    return {
        "success": True,
        "matchId": match_id,
        "competitorPrice": competitor_price,
        "matchedPrice": matched_price,
        "originalPrice": our_price,
        "savings": round(our_price - matched_price, 2),
        "isBulk": is_bulk,
    }


# --- Manual Price Match Request ---

@router.post("/price-match/manual-request")
async def price_match_manual_request(body: dict, request: Request, email: str = Depends(verify_customer_token)):
    """Submit a price match for manual review."""
    url = body.get("url", "").strip()
    product_id = body.get("productId", "")
    claimed_price = body.get("claimedPrice")
    is_bulk = body.get("isBulk", False)

    if not url or not product_id or not claimed_price:
        raise HTTPException(status_code=400, detail="URL, product ID, and claimed price are required")

    if not re.match(r'^https?://', url):
        raise HTTPException(status_code=400, detail="Please enter a valid URL")

    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if client_ip and "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()

    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    config = await get_loyalty_settings()
    tiers = config.get("tiers", DEFAULT_TIERS)
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0))
    tier = get_customer_tier(lifetime, tiers)

    if tier["name"] not in ("Gold", "Platinum"):
        raise HTTPException(status_code=403, detail="Price Match is exclusive to Gold & Platinum members")

    one_week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent_checks = await db.price_match_log.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
        "status": {"$in": ["matched", "manual_approved"]}
    })
    recent_manual = await db.price_match_requests.count_documents({
        "email": email,
        "createdAt": {"$gte": one_week_ago},
    })
    if recent_checks + recent_manual >= 1:
        raise HTTPException(status_code=429, detail="You can submit one price match per week. Please try again next week.")

    url_scan = await asyncio.get_event_loop().run_in_executor(None, scan_url_safety, url)

    request_id = str(uuid.uuid4())[:12]
    await db.price_match_requests.insert_one({
        "requestId": request_id,
        "email": email,
        "customerName": f"{customer.get('firstName', '')} {customer.get('lastName', '')}".strip(),
        "tier": tier["name"],
        "productId": product_id,
        "competitorUrl": url,
        "claimedPrice": float(claimed_price),
        "isBulk": is_bulk,
        "status": "pending",
        "adminResponse": None,
        "ip_address": client_ip,
        "urlScan": url_scan,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    })

    return {"success": True, "requestId": request_id}


# --- Admin Price Match ---

@router.get("/admin/price-match/floors")
async def admin_get_floors(username: str = Depends(verify_token)):
    floors = await db.price_match_floors.find({}, {"_id": 0}).to_list(200)
    return {"floors": {f["productId"]: {"floorPriceSingle": f.get("floorPriceSingle", f.get("floorPrice", 0)), "floorPriceBulk": f.get("floorPriceBulk", 0)} for f in floors}}


@router.post("/admin/price-match/floors/{product_id}")
async def admin_set_floor(product_id: str, body: dict, username: str = Depends(verify_token)):
    floor_single = body.get("floorPriceSingle", body.get("floorPrice", 0))
    floor_bulk = body.get("floorPriceBulk", 0)
    await db.price_match_floors.update_one(
        {"productId": product_id},
        {"$set": {"productId": product_id, "floorPriceSingle": floor_single, "floorPriceBulk": floor_bulk, "updatedAt": datetime.now(timezone.utc).isoformat()}},
        upsert=True,
    )
    return {"success": True, "productId": product_id, "floorPriceSingle": floor_single, "floorPriceBulk": floor_bulk}


@router.get("/admin/price-match/log")
async def admin_get_price_match_log(username: str = Depends(verify_token)):
    logs = await db.price_match_log.find({}, {"_id": 0}).sort("createdAt", -1).to_list(100)
    return {"logs": logs}


@router.get("/admin/price-match/requests")
async def admin_get_price_match_requests(username: str = Depends(verify_token)):
    """Get all manual price match requests for admin review."""
    requests_list = await db.price_match_requests.find({}, {"_id": 0}).sort("createdAt", -1).to_list(200)

    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    all_logs = await db.price_match_log.find({}, {"_id": 0}).to_list(1000)
    all_requests = await db.price_match_requests.find({}, {"_id": 0}).to_list(500)

    ip_activity = {}
    for entry in all_logs + all_requests:
        ip = entry.get("ip_address", "")
        if not ip:
            continue
        if ip not in ip_activity:
            ip_activity[ip] = {"count": 0, "today_count": 0, "emails": set(), "max_price": 0}
        ip_activity[ip]["count"] += 1
        ip_activity[ip]["emails"].add(entry.get("email", ""))
        if entry.get("createdAt", "") >= today_start:
            ip_activity[ip]["today_count"] += 1
        price = entry.get("claimedPrice") or entry.get("competitorPrice") or 0
        if price > ip_activity[ip]["max_price"]:
            ip_activity[ip]["max_price"] = price

    high_risk_ips = set()
    for ip, data in ip_activity.items():
        if data["today_count"] > 3 or data["max_price"] > 500 or len(data["emails"]) > 1:
            high_risk_ips.add(ip)

    for req in requests_list:
        ip = req.get("ip_address", "")
        req["highRisk"] = ip in high_risk_ips
        url_scan = req.get("urlScan")
        if url_scan and url_scan.get("riskLevel") == "high":
            req["highRisk"] = True
            req["urlHighRisk"] = True
        if ip in high_risk_ips:
            data = ip_activity.get(ip, {})
            reasons = []
            if data.get("today_count", 0) > 3:
                reasons.append(f"{data['today_count']} requests today")
            if data.get("max_price", 0) > 500:
                reasons.append(f"large $ (${data['max_price']:.0f})")
            if len(data.get("emails", set())) > 1:
                reasons.append(f"{len(data['emails'])} different accounts from same IP")
            req["riskReasons"] = req.get("riskReasons", []) + reasons

    return {"requests": requests_list, "highRiskIPs": list(high_risk_ips)}


@router.post("/admin/price-match/requests/{request_id}/respond")
async def admin_respond_price_match(request_id: str, body: dict, username: str = Depends(verify_token)):
    """Admin responds to a manual price match request."""
    action = body.get("action")
    verified_price = body.get("verifiedPrice")
    admin_note = body.get("adminNote", "")

    if action not in ("approved", "denied", "below_threshold", "high_risk_url"):
        raise HTTPException(status_code=400, detail="Action must be approved, denied, below_threshold, or high_risk_url")

    req = await db.price_match_requests.find_one({"requestId": request_id}, {"_id": 0})
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")

    response_map = {
        "approved": f"Your price match request has been approved! We've verified the competitor's price and beaten it by $1. Your new price has been applied and is valid for 24 hours.",
        "denied": f"After careful review, we were unable to verify the competitor's price from the URL provided. This may be due to a temporary listing, a different product variant, or the URL no longer being active. Please try submitting again with a direct product page link.",
        "below_threshold": f"We appreciate you bringing this to our attention! Unfortunately, the verified price falls below our minimum match threshold for this product. We suggest using your reward points to bring the price down further — your loyalty deserves to be rewarded!",
        "high_risk_url": f"We're sorry, but we were unable to process your price match request. Our security team identified the submitted URL as potentially unsafe — it exhibited indicators associated with malware, phishing, or other online threats. For your safety and ours, we are unable to verify pricing from sites that do not meet our security standards. If you believe this was an error, please reach out to our support team at support@redpep.shop with the product details and we'll be happy to assist you.",
    }
    response_text = admin_note or response_map[action]

    update = {
        "status": action,
        "adminResponse": response_text,
        "respondedBy": username,
        "respondedAt": datetime.now(timezone.utc).isoformat(),
    }

    if action == "approved" and verified_price:
        matched_price = round(float(verified_price) - 1, 2)

        floor_doc = await db.price_match_floors.find_one({"productId": req["productId"]}, {"_id": 0})
        floor_price = floor_doc.get("floorPrice", 0) if floor_doc else 0
        if matched_price < floor_price:
            matched_price = floor_price

        update["verifiedPrice"] = float(verified_price)
        update["matchedPrice"] = matched_price

        pricing = await db.product_pricing.find_one({"productId": req["productId"]}, {"_id": 0})
        original_price = pricing.get("singlePrice", 0) if pricing else 0

        match_id = str(uuid.uuid4())[:12]
        await db.customer_price_matches.update_one(
            {"email": req["email"], "productId": req["productId"]},
            {"$set": {
                "matchId": match_id,
                "matchedPrice": matched_price,
                "competitorPrice": float(verified_price),
                "competitorUrl": req["competitorUrl"],
                "originalPrice": original_price,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "expiresAt": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
            }},
            upsert=True,
        )

        await db.price_match_log.insert_one({
            "matchId": match_id,
            "email": req["email"],
            "productId": req["productId"],
            "competitorUrl": req["competitorUrl"],
            "competitorPrice": float(verified_price),
            "matchedPrice": matched_price,
            "originalPrice": original_price,
            "status": "manual_approved",
            "createdAt": datetime.now(timezone.utc).isoformat(),
        })

    await db.price_match_requests.update_one(
        {"requestId": request_id},
        {"$set": update},
    )

    # Send email notification to customer
    customer_email = req["email"]
    product_name = req.get("productId", "product").replace("-", " ").title()
    subject_map = {
        "approved": f"Price Match Approved: {product_name} - Red Pepper Labs",
        "denied": f"Price Match Update: {product_name} - Red Pepper Labs",
        "below_threshold": f"Price Match Update: {product_name} - Red Pepper Labs",
        "high_risk_url": f"Price Match Request: Security Notice - Red Pepper Labs",
    }
    price_info = ""
    if action == "approved" and update.get("matchedPrice"):
        price_info = f'<div style="background:#111;padding:12px;margin:12px 0;border:1px solid #34C759"><p style="color:#52525B;font-size:10px;margin:0">YOUR NEW PRICE</p><p style="color:#34C759;font-size:24px;font-weight:900;margin:4px 0">${update["matchedPrice"]:.2f}</p><p style="color:#52525B;font-size:10px;margin:0">Valid for 24 hours</p></div>'
    security_icon = ""
    if action == "high_risk_url":
        security_icon = '<div style="background:#FF3B30;color:white;padding:8px 12px;margin:12px 0;font-size:12px;font-weight:bold">&#9888; Security Alert: Unsafe URL Detected</div>'
    html = f"""<div style="font-family:monospace;background:#0A0A0A;color:#fff;padding:20px;max-width:500px">
        <h2 style="color:{'#34C759' if action == 'approved' else '#FF3B30' if action == 'high_risk_url' else '#FF9500'}">{'Price Match Approved!' if action == 'approved' else 'Security Notice' if action == 'high_risk_url' else 'Price Match Update'}</h2>
        <p style="color:#fff;font-size:14px;font-weight:bold;margin:8px 0">Product: {product_name}</p>
        {security_icon}
        {price_info}
        <p style="color:#A1A1AA;font-size:13px">{response_text}</p>
        <p style="color:#52525B;font-size:11px;margin-top:20px">Red Pepper Labs | support@redpep.shop</p>
    </div>"""
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, _send_email, customer_email, subject_map[action], html)

    return {"success": True, "requestId": request_id, "action": action}
