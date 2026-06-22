import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from django.conf import settings

logger = logging.getLogger(__name__)
_client = None


def get_collection():
    """Return the properties collection. Raises RuntimeError on connection failure."""
    global _client
    try:
        if _client is None:
            _client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=3000)
        # Ping to confirm the connection is alive
        _client.admin.command('ping')
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        _client = None
        logger.error("MongoDB connection failed: %s", e)
        raise RuntimeError(
            "Cannot connect to the database. Please make sure MongoDB is running."
        ) from e
    return _client[settings.MONGODB_DB]['properties']
