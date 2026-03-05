from motor.motor_asyncio import AsyncIOMotorClient
from urllib.parse import urlparse
import os
import logging

logger = logging.getLogger(__name__)

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')

# Extract DB name from the connection string if present, otherwise use DB_NAME env
parsed = urlparse(mongo_url.replace('mongodb+srv://', 'mongodb://'))
db_from_url = parsed.path.strip('/') if parsed.path and parsed.path != '/' else None
db_name = db_from_url or os.environ.get('DB_NAME', 'redpepperlabs')

logger.info(f"MongoDB DB: {db_name}")

client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=10000, connectTimeoutMS=10000)
db = client[db_name]
