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

    return imported
