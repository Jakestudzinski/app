from motor.motor_asyncio import AsyncIOMotorClient
from urllib.parse import urlparse
import os
import logging

logger = logging.getLogger(__name__)

mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name_env = os.environ.get('DB_NAME', 'redpepperlabs')

parsed = urlparse(mongo_url.replace('mongodb+srv://', 'mongodb://'))
db_from_url = parsed.path.strip('/') if parsed.path and parsed.path != '/' else None
db_name = db_from_url or db_name_env

client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=10000, connectTimeoutMS=10000)

_db = client[db_name]
_resolved = False


class _DbProxy:
    """Proxy that delegates to the resolved database instance."""
    def __getattr__(self, name):
        return getattr(_db, name)
    def __getitem__(self, name):
        return _db[name]


db = _DbProxy()


async def resolve_db():
    global _db, _resolved
    if _resolved:
        return

    candidates = [db_name]
    if 'staging' in db_name:
        candidates.append(db_name.replace('staging', 'stage'))
    if db_name != db_name_env:
        candidates.append(db_name_env)

    for candidate in candidates:
        try:
            test = client[candidate]
            await test.list_collection_names()
            _db = test
            _resolved = True
            logger.info(f"MongoDB connected to: {candidate}")
            return
        except Exception:
            logger.info(f"DB '{candidate}' not authorized, trying next...")
            continue

    # Discover from server
    try:
        names = await client.list_database_names()
        for name in names:
            if name in ('admin', 'local', 'config'):
                continue
            try:
                test = client[name]
                await test.list_collection_names()
                _db = test
                _resolved = True
                logger.info(f"MongoDB discovered DB: {name}")
                return
            except Exception:
                continue
    except Exception as e:
        logger.error(f"DB discovery failed: {e}")

    logger.warning(f"Using default DB: {db_name}")
    _resolved = True
