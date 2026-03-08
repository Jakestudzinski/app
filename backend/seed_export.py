"""
Auto-export critical data to seed file for persistence across deployments.
Call export_seed_data() after any admin change to partners, pricing, promo codes, stock, etc.
Persists: partners, promo codes, pricing, stock/out-of-stock, email subscribers,
          customer reward points, partner commissions, partner payouts, loyalty settings.
"""
import json
import logging
import os

logger = logging.getLogger(__name__)
SEED_FILE = os.path.join(os.path.dirname(__file__), "seed_data.json")


async def export_seed_data(db):
    """Export all critical data to seed_data.json for deployment persistence."""
    try:
        partners = await db.partners.find({}, {"_id": 0}).to_list(500)
        promos = await db.promo_codes.find({}, {"_id": 0}).to_list(500)
        pricing = await db.product_pricing.find({}, {"_id": 0}).to_list(500)
        stock = await db.product_stock.find({}, {"_id": 0}).to_list(500)
        subscribers = await db.newsletter_subscribers.find({}, {"_id": 0}).to_list(50000)
        customers = await db.customers.find({}, {"_id": 0}).to_list(50000)
        partner_commissions = await db.partner_commissions.find({}, {"_id": 0}).to_list(50000)
        partner_payouts = await db.partner_payouts.find({}, {"_id": 0}).to_list(5000)
        loyalty_config = await db.app_settings.find_one({"key": "loyalty_config"}, {"_id": 0})
        loyalty_transactions = await db.loyalty_transactions.find({}, {"_id": 0}).to_list(50000)
        app_settings = await db.app_settings.find({}, {"_id": 0}).to_list(100)
        orders = await db.orders.find({}, {"_id": 0}).to_list(50000)
        reviews = await db.reviews.find({}, {"_id": 0}).to_list(5000)
        custom_products = await db.custom_products.find({}, {"_id": 0}).to_list(500)
        visitors = await db.visitors.find({}, {"_id": 0}).to_list(100000)
        visitor_logs = await db.visitor_logs.find({}, {"_id": 0}).to_list(100000)
        google_clicks = await db.google_clicks.find({}, {"_id": 0}).to_list(100000)
        partner_clicks = await db.partner_clicks.find({}, {"_id": 0}).to_list(100000)
        contact_messages = await db.contact_messages.find({}, {"_id": 0}).to_list(5000)
        price_match_requests = await db.price_match_requests.find({}, {"_id": 0}).to_list(5000)
        price_match_log = await db.price_match_log.find({}, {"_id": 0}).to_list(5000)
        price_match_floors = await db.price_match_floors.find({}, {"_id": 0}).to_list(500)
        referral_logs = await db.referral_logs.find({}, {"_id": 0}).to_list(50000)
        contest_winners = await db.contest_winners.find({}, {"_id": 0}).to_list(1000)
        seo_settings = await db.seo_settings.find({}, {"_id": 0}).to_list(100)
        abandoned_carts = await db.abandoned_carts.find({}, {"_id": 0}).to_list(50000)
        banned_entities = await db.banned_entities.find({}, {"_id": 0}).to_list(500)
        customer_price_matches = await db.customer_price_matches.find({}, {"_id": 0}).to_list(5000)

        seed = {
            "partners": partners,
            "promo_codes": promos,
            "product_pricing": pricing,
            "product_stock": stock,
            "newsletter_subscribers": subscribers,
            "customers": customers,
            "partner_commissions": partner_commissions,
            "partner_payouts": partner_payouts,
            "loyalty_transactions": loyalty_transactions,
            "app_settings": app_settings,
            "orders": orders,
            "reviews": reviews,
            "custom_products": custom_products,
            "visitors": visitors,
            "visitor_logs": visitor_logs,
            "google_clicks": google_clicks,
            "partner_clicks": partner_clicks,
            "contact_messages": contact_messages,
            "price_match_requests": price_match_requests,
            "price_match_log": price_match_log,
            "price_match_floors": price_match_floors,
            "referral_logs": referral_logs,
            "contest_winners": contest_winners,
            "seo_settings": seo_settings,
            "abandoned_carts": abandoned_carts,
            "banned_entities": banned_entities,
            "customer_price_matches": customer_price_matches,
        }

        with open(SEED_FILE, "w") as f:
            json.dump(seed, f, indent=2, default=str)

        logger.info(
            f"Exported seed data: {len(partners)} partners, {len(promos)} promos, "
            f"{len(pricing)} pricing, {len(stock)} stock, {len(subscribers)} subscribers, "
            f"{len(customers)} customers, {len(partner_commissions)} commissions, "
            f"{len(partner_payouts)} payouts, {len(orders)} orders, "
            f"{len(visitors)} visitors, {len(google_clicks)} google_clicks"
        )
    except Exception as e:
        logger.error(f"Failed to export seed data: {e}")


async def import_seed_data(db):
    """Import seed data from seed_data.json if collections are empty."""
    if not os.path.exists(SEED_FILE):
        return False

    try:
        with open(SEED_FILE, "r") as f:
            seed = json.load(f)
    except Exception:
        return False

    imported = False

    # Partners
    if await db.partners.count_documents({}) == 0 and seed.get("partners"):
        for p in seed["partners"]:
            await db.partners.insert_one(p)
        logger.info(f"Imported {len(seed['partners'])} partner(s) from seed file")
        imported = True

    # All promo codes (not just partner promos)
    if await db.promo_codes.count_documents({}) == 0 and seed.get("promo_codes"):
        for p in seed["promo_codes"]:
            existing = await db.promo_codes.find_one({"code": p.get("code")})
            if not existing:
                await db.promo_codes.insert_one(p)
        logger.info(f"Imported {len(seed['promo_codes'])} promo code(s) from seed file")
        imported = True
    # Legacy format support
    elif await db.promo_codes.count_documents({"isPartnerCode": True}) == 0 and seed.get("partner_promos"):
        for p in seed["partner_promos"]:
            existing = await db.promo_codes.find_one({"code": p.get("code")})
            if not existing:
                await db.promo_codes.insert_one(p)
        logger.info(f"Imported {len(seed['partner_promos'])} partner promo(s) from seed file (legacy)")
        imported = True

    # Product pricing
    if await db.product_pricing.count_documents({}) == 0 and seed.get("product_pricing"):
        for p in seed["product_pricing"]:
            await db.product_pricing.update_one(
                {"productId": p["productId"]},
                {"$set": p},
                upsert=True,
            )
        logger.info(f"Imported {len(seed['product_pricing'])} pricing override(s) from seed file")
        imported = True

    # Product stock (out-of-stock items)
    if await db.product_stock.count_documents({}) == 0 and seed.get("product_stock"):
        for s in seed["product_stock"]:
            await db.product_stock.update_one(
                {"productId": s["productId"]},
                {"$set": s},
                upsert=True,
            )
        logger.info(f"Imported {len(seed['product_stock'])} stock record(s) from seed file")
        imported = True

    # Email subscribers
    if await db.newsletter_subscribers.count_documents({}) == 0 and seed.get("newsletter_subscribers"):
        for s in seed["newsletter_subscribers"]:
            await db.newsletter_subscribers.insert_one(s)
        logger.info(f"Imported {len(seed['newsletter_subscribers'])} subscriber(s) from seed file")
        imported = True

    # Customers (with reward points)
    if await db.customers.count_documents({}) == 0 and seed.get("customers"):
        for c in seed["customers"]:
            await db.customers.insert_one(c)
        logger.info(f"Imported {len(seed['customers'])} customer(s) from seed file")
        imported = True

    # Partner commissions
    if await db.partner_commissions.count_documents({}) == 0 and seed.get("partner_commissions"):
        for c in seed["partner_commissions"]:
            await db.partner_commissions.insert_one(c)
        logger.info(f"Imported {len(seed['partner_commissions'])} commission(s) from seed file")
        imported = True

    # Partner payouts
    if await db.partner_payouts.count_documents({}) == 0 and seed.get("partner_payouts"):
        for p in seed["partner_payouts"]:
            await db.partner_payouts.insert_one(p)
        logger.info(f"Imported {len(seed['partner_payouts'])} payout(s) from seed file")
        imported = True

    # Loyalty transactions
    if await db.loyalty_transactions.count_documents({}) == 0 and seed.get("loyalty_transactions"):
        for t in seed["loyalty_transactions"]:
            await db.loyalty_transactions.insert_one(t)
        logger.info(f"Imported {len(seed['loyalty_transactions'])} loyalty transaction(s) from seed file")
        imported = True

    # App settings (loyalty config, review settings, etc.)
    if await db.app_settings.count_documents({}) == 0 and seed.get("app_settings"):
        for s in seed["app_settings"]:
            await db.app_settings.update_one(
                {"key": s.get("key")},
                {"$set": s},
                upsert=True,
            )
        logger.info(f"Imported {len(seed['app_settings'])} app setting(s) from seed file")
        imported = True

    # Orders
    if await db.orders.count_documents({}) == 0 and seed.get("orders"):
        for o in seed["orders"]:
            await db.orders.insert_one(o)
        logger.info(f"Imported {len(seed['orders'])} order(s) from seed file")
        imported = True

    # Reviews
    if await db.reviews.count_documents({}) == 0 and seed.get("reviews"):
        for r in seed["reviews"]:
            await db.reviews.insert_one(r)
        logger.info(f"Imported {len(seed['reviews'])} review(s) from seed file")
        imported = True

    # Custom products
    if await db.custom_products.count_documents({}) == 0 and seed.get("custom_products"):
        for p in seed["custom_products"]:
            await db.custom_products.insert_one(p)
        logger.info(f"Imported {len(seed['custom_products'])} custom product(s) from seed file")
        imported = True

    # Visitors (never reset - this is a permanent counter)
    if await db.visitors.count_documents({}) == 0 and seed.get("visitors"):
        for v in seed["visitors"]:
            await db.visitors.insert_one(v)
        logger.info(f"Imported {len(seed['visitors'])} visitor(s) from seed file")
        imported = True

    # Visitor logs (never reset - permanent daily records)
    if await db.visitor_logs.count_documents({}) == 0 and seed.get("visitor_logs"):
        for v in seed["visitor_logs"]:
            await db.visitor_logs.insert_one(v)
        logger.info(f"Imported {len(seed['visitor_logs'])} visitor log(s) from seed file")
        imported = True

    # Google clicks (never reset)
    if await db.google_clicks.count_documents({}) == 0 and seed.get("google_clicks"):
        for c in seed["google_clicks"]:
            await db.google_clicks.insert_one(c)
        logger.info(f"Imported {len(seed['google_clicks'])} google click(s) from seed file")
        imported = True

    # Partner clicks (never reset)
    if await db.partner_clicks.count_documents({}) == 0 and seed.get("partner_clicks"):
        for c in seed["partner_clicks"]:
            await db.partner_clicks.insert_one(c)
        logger.info(f"Imported {len(seed['partner_clicks'])} partner click(s) from seed file")
        imported = True

    # Contact messages
    if await db.contact_messages.count_documents({}) == 0 and seed.get("contact_messages"):
        for m in seed["contact_messages"]:
            await db.contact_messages.insert_one(m)
        logger.info(f"Imported {len(seed['contact_messages'])} contact message(s) from seed file")
        imported = True

    # Price match requests
    if await db.price_match_requests.count_documents({}) == 0 and seed.get("price_match_requests"):
        for r in seed["price_match_requests"]:
            await db.price_match_requests.insert_one(r)
        logger.info(f"Imported {len(seed['price_match_requests'])} price match request(s) from seed file")
        imported = True

    # Price match log
    if await db.price_match_log.count_documents({}) == 0 and seed.get("price_match_log"):
        for l in seed["price_match_log"]:
            await db.price_match_log.insert_one(l)
        logger.info(f"Imported {len(seed['price_match_log'])} price match log(s) from seed file")
        imported = True

    # Price match floors
    if await db.price_match_floors.count_documents({}) == 0 and seed.get("price_match_floors"):
        for f in seed["price_match_floors"]:
            await db.price_match_floors.insert_one(f)
        logger.info(f"Imported {len(seed['price_match_floors'])} price match floor(s) from seed file")
        imported = True

    # Referral logs
    if await db.referral_logs.count_documents({}) == 0 and seed.get("referral_logs"):
        for r in seed["referral_logs"]:
            await db.referral_logs.insert_one(r)
        logger.info(f"Imported {len(seed['referral_logs'])} referral log(s) from seed file")
        imported = True

    # Contest winners
    if await db.contest_winners.count_documents({}) == 0 and seed.get("contest_winners"):
        for w in seed["contest_winners"]:
            await db.contest_winners.insert_one(w)
        logger.info(f"Imported {len(seed['contest_winners'])} contest winner(s) from seed file")
        imported = True

    # SEO settings
    if await db.seo_settings.count_documents({}) == 0 and seed.get("seo_settings"):
        for s in seed["seo_settings"]:
            await db.seo_settings.insert_one(s)
        logger.info(f"Imported {len(seed['seo_settings'])} SEO setting(s) from seed file")
        imported = True

    # Abandoned carts
    if await db.abandoned_carts.count_documents({}) == 0 and seed.get("abandoned_carts"):
        for c in seed["abandoned_carts"]:
            await db.abandoned_carts.insert_one(c)
        logger.info(f"Imported {len(seed['abandoned_carts'])} abandoned cart(s) from seed file")
        imported = True

    if await db.banned_entities.count_documents({}) == 0 and seed.get("banned_entities"):
        for b in seed["banned_entities"]:
            await db.banned_entities.insert_one(b)
        logger.info(f"Imported {len(seed['banned_entities'])} banned entit(ies) from seed file")
        imported = True

    # Customer price matches
    if await db.customer_price_matches.count_documents({}) == 0 and seed.get("customer_price_matches"):
        for m in seed["customer_price_matches"]:
            await db.customer_price_matches.insert_one(m)
        logger.info(f"Imported {len(seed['customer_price_matches'])} customer price match(es) from seed file")
        imported = True

    return imported
