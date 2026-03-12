from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(__file__).parent / '.env')

from fastapi import FastAPI, APIRouter
from starlette.middleware.cors import CORSMiddleware
import os
import logging

from database import db, client
from referral_service import check_and_issue_rewards

from routers.public import router as public_router
from routers.orders import router as orders_router
from routers.customers import router as customers_router
from routers.admin import router as admin_router
from routers.partners import router as partners_router
from routers.price_match import router as price_match_router
from routers.payment_gateway import router as payment_gateway_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Assemble all routes under /api prefix
api_router = APIRouter(prefix="/api")
api_router.include_router(public_router)
api_router.include_router(orders_router)
api_router.include_router(customers_router)
api_router.include_router(admin_router)
api_router.include_router(partners_router)
api_router.include_router(price_match_router)
api_router.include_router(payment_gateway_router)
app.include_router(api_router)


@app.get("/api/health")
async def health_check():
    """Health check with MongoDB connectivity test and DB discovery."""
    try:
        result = await db.command("ping")
        collections = await db.list_collection_names()
        partner_count = await db.partners.count_documents({})
        pricing_count = await db.product_pricing.count_documents({})
        visitor_count = await db.visitor_logs.count_documents({})
        return {
            "status": "healthy",
            "mongo": "connected",
            "db_name": db.name,
            "collections": len(collections),
            "partners": partner_count,
            "pricing": pricing_count,
            "visitors": visitor_count,
        }
    except Exception as e:
        # Try to discover the correct database
        import re
        mongo_url = os.environ.get('MONGO_URL', '')
        discovered_dbs = []
        try:
            # Try listing databases
            db_list = await client.list_database_names()
            discovered_dbs = db_list
        except Exception:
            pass

        # Try common DB name patterns
        tried = {}
        base_name = db.name.replace('-test_database', '').replace('-redpepperlabs', '')
        candidates = [base_name, f"{base_name}-db", "admin", "test"]
        for candidate in candidates:
            try:
                test_db = client[candidate]
                await test_db.command("ping")
                colls = await test_db.list_collection_names()
                tried[candidate] = f"OK - {len(colls)} collections"
            except Exception as ex:
                tried[candidate] = str(ex)[:80]

        return {
            "status": "unhealthy",
            "error": str(e)[:200],
            "current_db": db.name,
            "discovered_dbs": discovered_dbs,
            "tried_dbs": tried,
            "mongo_url_has_db": '/' in mongo_url.split('@')[-1] if '@' in mongo_url else False,
        }


@app.on_event("startup")
async def startup_tasks():
    # Resolve the correct MongoDB database (handles platform DB name mismatches)
    from database import resolve_db
    await resolve_db()

    try:
        issued = await check_and_issue_rewards(db)
        if issued:
            logger.info(f"Issued {issued} referral rewards on startup")
    except Exception as e:
        logger.error(f"Error processing referral rewards: {e}")

    # Seed default data if not present (preserves data across deployments)
    try:
        from seed_export import import_seed_data, SEED_FILE
        logger.info(f"Seed file path: {SEED_FILE}, exists: {os.path.exists(SEED_FILE)}")
        imported = await import_seed_data(db)
        if imported:
            logger.info("Seed data imported successfully from seed_data.json")
        elif not os.path.exists(SEED_FILE):
            logger.info("No seed file found, using default data")
            await seed_default_data()
        else:
            logger.info("Collections already populated, skipping seed import")
        # Always export current state for next deployment
        from seed_export import export_seed_data
        await export_seed_data(db)
    except Exception as e:
        logger.error(f"Error seeding default data: {e}", exc_info=True)
        # Still try to seed defaults if import fails
        try:
            await seed_default_data()
        except Exception as e2:
            logger.error(f"Error with fallback seed: {e2}")


async def seed_default_data():
    """Seed essential data if not already present. Ensures partners, pricing, promo codes persist across deployments."""

    # ── Partners ──────────────────────────────────────────────────────
    partner_count = await db.partners.count_documents({})
    if partner_count == 0:
        logger.info("Seeding partner data...")
        partners = [
            {
                "partnerId": "2230f771-f9b",
                "username": "testinfluencer",
                "passwordHash": "$2b$12$8exKQb1BwFktCY/qa3txsuhJ9QPvdVqZGYFG6brVK4KyaAcKKrviO",
                "name": "Test Influencer",
                "promoCode": "TESTFLU",
                "commissionRate": 0.20,
                "isActive": True,
                "paymentMethod": "zelle",
                "paymentHandle": "555-123-4567",
                "createdAt": "2026-02-28T18:13:26.566952+00:00",
                "compensationType": "revenue_share",
                "rewardPointsPerPeriod": 0,
            },
        ]
        for p in partners:
            await db.partners.insert_one(p)
        logger.info(f"Seeded {len(partners)} partner(s).")

    # ── Partner Promo Codes ───────────────────────────────────────────
    partner_promo_count = await db.promo_codes.count_documents({"isPartnerCode": True})
    if partner_promo_count == 0:
        logger.info("Seeding partner promo codes...")
        promos = [
            {
                "code": "TESTFLU",
                "discountType": "fixed",
                "discountValue": 15,
                "minOrder": 0,
                "maxUses": 0,
                "usedCount": 0,
                "isActive": True,
                "isPartnerCode": True,
                "partnerId": "2230f771-f9b",
                "createdAt": "2026-02-28T18:13:26+00:00",
            },
        ]
        for p in promos:
            existing = await db.promo_codes.find_one({"code": p["code"]})
            if not existing:
                await db.promo_codes.insert_one(p)
        logger.info(f"Seeded {len(promos)} partner promo code(s).")

    # ── Product Pricing (sale prices, floor prices) ───────────────────
    pricing_count = await db.product_pricing.count_documents({})
    if pricing_count == 0:
        logger.info("Seeding product pricing...")
        pricing_data = [
            {"productId": "bpc157-10mg", "onSale": False, "singlePrice": 40, "bulkPrice": 300, "floorPrice": None},
            {"productId": "motsc-10mg", "onSale": False, "singlePrice": 40, "bulkPrice": 300, "floorPrice": None},
            {"productId": "bpc157_5mg", "onSale": False, "singlePrice": 42, "bulkPrice": 300, "floorPrice": None},
            {"productId": "bpc-157", "onSale": False, "singlePrice": 45.0, "bulkPrice": 380.0, "floorPrice": None},
            {"productId": "bac-water", "onSale": True, "singlePrice": 8, "bulkPrice": None, "floorPrice": None},
        ]
        for p in pricing_data:
            await db.product_pricing.update_one(
                {"productId": p["productId"]},
                {"$set": p},
                upsert=True,
            )
        logger.info(f"Seeded {len(pricing_data)} product pricing override(s).")

    # Ensure loyalty config exists
    loyalty_config = await db.app_settings.find_one({"key": "loyalty_config"})
    if not loyalty_config:
        from helpers import DEFAULT_TIERS
        await db.app_settings.insert_one({
            "key": "loyalty_config",
            "config": {
                "pointsPerDollar": 1.0,
                "redemptionRate": 100.0,
                "minRedemption": 100,
                "enabled": True,
                "tiers": DEFAULT_TIERS,
            },
        })
        logger.info("Default loyalty config seeded.")


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
