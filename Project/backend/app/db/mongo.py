"""MongoDB connection helpers using Motor."""

from __future__ import annotations

from typing import Optional

from motor.motor_asyncio import (
    AsyncIOMotorClient,
    AsyncIOMotorCollection,
    AsyncIOMotorDatabase,
)

from ..core.config import settings

_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo() -> None:
    """Initialize the global MongoDB client."""
    global _client, _database
    if _client is not None:
        return

    _client = AsyncIOMotorClient(settings.mongodb_uri)
    _database = _client[settings.mongodb_db_name]

    await _database.command("ping")


async def close_mongo_connection() -> None:
    """Close the MongoDB client if present."""
    global _client, _database
    if _client is not None:
        _client.close()
    _client = None
    _database = None


def get_database() -> AsyncIOMotorDatabase:
    """Return the shared MongoDB database instance."""
    if _database is None:
        raise RuntimeError("MongoDB has not been initialised. Call connect_to_mongo() first.")
    return _database


def get_collection(name: str) -> AsyncIOMotorCollection:
    """Return a typed collection from the shared database."""
    return get_database()[name]
