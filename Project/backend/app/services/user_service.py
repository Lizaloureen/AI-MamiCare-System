"""User persistence helpers for authentication and 2FA."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from ..models.user import UserCreateRequest
from .auth_service import (
    generate_2fa_secret,
    get_user_collection,
    hash_password,
    verify_password,
)


async def create_user(payload: UserCreateRequest) -> dict:
    await ensure_indexes()
    collection = get_user_collection()
    existing = await collection.find_one({"email": payload.email.lower()})
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered.")

    now = datetime.now(tz=timezone.utc)
    document = {
        "email": payload.email.lower(),
        "full_name": payload.full_name,
        "hashed_password": hash_password(payload.password.get_secret_value()),
        "two_factor_enabled": False,
        "two_factor_secret": None,
        "two_factor_verified_at": None,
        "created_at": now,
        "updated_at": now,
    }
    result = await collection.insert_one(document)
    document["_id"] = result.inserted_id
    return document


async def ensure_indexes() -> None:
    collection = get_user_collection()
    # Clean legacy documents lacking an email so the unique index can be rebuilt.
    await collection.update_many({"email": None}, {"$unset": {"email": ""}})
    await collection.update_many({"email": ""}, {"$unset": {"email": ""}})

    existing_indexes = await collection.index_information()
    if "email_1" in existing_indexes and existing_indexes["email_1"].get("partialFilterExpression") is None:
        await collection.drop_index("email_1")

    if "unique_email" in existing_indexes:
        return

    try:
        await collection.create_index(
            "email",
            unique=True,
            name="unique_email",
            partialFilterExpression={"email": {"$exists": True, "$type": "string"}},
        )
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Duplicate emails detected in user store. Clean up the 'users' collection and retry.",
        ) from exc


async def find_user_by_email(email: str) -> Optional[dict]:
    collection = get_user_collection()
    return await collection.find_one({"email": email.lower()})


async def find_user_by_id(user_id: str) -> Optional[dict]:
    collection = get_user_collection()
    return await collection.find_one({"_id": ObjectId(user_id)})


async def authenticate_user(email: str, password: str) -> Optional[dict]:
    user = await find_user_by_email(email)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


async def upsert_2fa_secret(user_id: ObjectId) -> str:
    collection = get_user_collection()
    new_secret = generate_2fa_secret()
    await collection.update_one(
        {"_id": user_id},
        {"$set": {"two_factor_secret": new_secret, "updated_at": datetime.now(tz=timezone.utc)}},
    )
    return new_secret


async def mark_2fa_verified(user_id: ObjectId) -> None:
    collection = get_user_collection()
    await collection.update_one(
        {"_id": user_id},
        {
            "$set": {
                "two_factor_enabled": True,
                "two_factor_verified_at": datetime.now(tz=timezone.utc),
                "updated_at": datetime.now(tz=timezone.utc),
            }
        },
    )
