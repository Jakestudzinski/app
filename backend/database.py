from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging

logger = logging.getLogger(__name__)

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'test_database')

# Log connection info (mask password)
safe_url = mongo_url
if '@' in mongo_url:
    parts = mongo_url.split('@')
    safe_url = parts[0].split('://')[0] + '://***@' + parts[1]
logger.info(f"MongoDB connecting to: {safe_url}, DB: {db_name}")

client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=10000, connectTimeoutMS=10000)
db = client[db_name]
