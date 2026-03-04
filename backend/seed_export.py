"""
Auto-export critical data to seed file for persistence across deployments.
Call export_seed_data() after any admin change to partners, pricing, or promo codes.
"""
import json
import logging
import os

logger = logging.getLogger(__name__)
SEED_FILE = os.path.join(os.path.dirname(__file__), "seed_data.json")


async def export_seed_data(db):
    """Export partners, promo codes, and pricing to seed_data.json."""
    try:
        partners = await db.partners.find({}, {"_id": 0}).to_list(100)
        promos = await db.promo_codes.find({"isPartnerCode": True}, {"_id": 0}).to_list(100)
        pricing = await db.product_pricing.find({}, {"_id": 0}).to_list(200)

        seed = {
            "partners": partners,
            "partner_promos": promos,
            "product_pricing": pricing,
        }

        with open(SEED_FILE, "w") as f:
            json.dump(seed, f, indent=2, default=str)

        logger.info(f"Exported seed data: {len(partners)} partners, {len(promos)} promos, {len(pricing)} pricing")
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

    # Partner promo codes
    if await db.promo_codes.count_documents({"isPartnerCode": True}) == 0 and seed.get("partner_promos"):
        for p in seed["partner_promos"]:
            existing = await db.promo_codes.find_one({"code": p["code"]})
            if not existing:
                await db.promo_codes.insert_one(p)
        logger.info(f"Imported {len(seed['partner_promos'])} partner promo(s) from seed file")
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

    return imported
