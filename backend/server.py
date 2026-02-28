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


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
