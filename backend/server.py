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
app.include_router(api_router)


@app.on_event("startup")
async def startup_tasks():
    try:
        issued = await check_and_issue_rewards(db)
        if issued:
            logger.info(f"Issued {issued} referral rewards on startup")
    except Exception as e:
        logger.error(f"Error processing referral rewards: {e}")

    # Seed default data if not present (preserves data across deployments)
    try:
        await seed_default_data()
    except Exception as e:
        logger.error(f"Error seeding default data: {e}")


async def seed_default_data():
    """Seed essential data if not already present. Ensures sale prices, partners, etc. persist."""
    from passlib.hash import bcrypt

    # Seed default partner if none exist
    partner_count = await db.partners.count_documents({})
    if partner_count == 0:
        logger.info("Seeding default partner data...")
        partner_id = "default-001"
        await db.partners.insert_one({
            "partnerId": partner_id,
            "username": "test",
            "passwordHash": bcrypt.hash("test"),
            "name": "Test Partner",
            "promoCode": "REDPEP15",
            "commissionRate": 0.20,
            "compensationType": "revenue_share",
            "rewardPointsPerPeriod": 0,
            "isActive": True,
            "paymentMethod": None,
            "paymentHandle": None,
            "createdAt": "2026-01-01T00:00:00+00:00",
        })
        # Create the partner promo code with $15 fixed discount
        existing_promo = await db.promo_codes.find_one({"code": "REDPEP15"})
        if not existing_promo:
            await db.promo_codes.insert_one({
                "code": "REDPEP15",
                "discountType": "fixed",
                "discountValue": 15,
                "minOrder": 0,
                "maxUses": 0,
                "usedCount": 0,
                "isActive": True,
                "isPartnerCode": True,
                "partnerId": partner_id,
                "createdAt": "2026-01-01T00:00:00+00:00",
            })
        logger.info("Default partner data seeded.")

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
