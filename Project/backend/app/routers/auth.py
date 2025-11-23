"""Authentication and 2FA endpoints."""

from __future__ import annotations

from datetime import timedelta

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from ..models.user import (
    LoginResponse,
    TwoFactorEnableRequest,
    TwoFactorSetupResponse,
    TwoFactorVerifyRequest,
    UserCreateRequest,
    UserLoginRequest,
    UserResponse,
    build_otpauth_url,
)
from ..services import auth_service
from ..services.user_service import (
    authenticate_user,
    create_user,
    find_user_by_id,
    mark_2fa_verified,
    upsert_2fa_secret,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(payload: UserCreateRequest) -> UserResponse:
    document = await create_user(payload)
    return UserResponse.from_mongo(document)


@router.post("/login", response_model=LoginResponse)
async def login(payload: UserLoginRequest) -> LoginResponse:
    user = await authenticate_user(payload.email, payload.password.get_secret_value())
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

    user_id = str(user["_id"])
    if user.get("two_factor_enabled") and user.get("two_factor_secret"):
        temp_token = auth_service.create_access_token(
            user_id,
            expires_delta=timedelta(minutes=10),
            scope="two_factor_pending",
        )
        return LoginResponse(requires_2fa=True, temp_token=temp_token)

    access_token = auth_service.create_access_token(user_id)
    return LoginResponse(access_token=access_token)


@router.post("/2fa/setup", response_model=TwoFactorSetupResponse)
async def setup_two_factor(current_user: dict = Depends(auth_service.get_current_user)) -> TwoFactorSetupResponse:
    user_id = current_user["_id"]
    secret = current_user.get("two_factor_secret")
    if not secret:
        secret = await upsert_2fa_secret(user_id)
    otpauth_url = build_otpauth_url(secret, current_user["email"], issuer="MamiCare")
    return TwoFactorSetupResponse(secret=secret, otpauth_url=otpauth_url)


@router.post("/2fa/enable", response_model=LoginResponse)
async def enable_two_factor(
    payload: TwoFactorEnableRequest,
    current_user: dict = Depends(auth_service.get_current_user),
) -> LoginResponse:
    secret = current_user.get("two_factor_secret")
    if not secret:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="2FA secret not generated yet.")

    if not auth_service.verify_totp_code(secret, payload.code):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification code.")

    await mark_2fa_verified(current_user["_id"])
    access_token = auth_service.create_access_token(str(current_user["_id"]))
    return LoginResponse(access_token=access_token)


@router.post("/2fa/verify", response_model=LoginResponse)
async def verify_two_factor(payload: TwoFactorVerifyRequest) -> LoginResponse:
    token_payload = auth_service.decode_token(payload.temp_token, expected_scope="two_factor_pending")
    user_id = token_payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid 2FA challenge.")

    user = await find_user_by_id(user_id)
    if not user or not user.get("two_factor_enabled"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Two-factor not enabled.")

    secret = user.get("two_factor_secret")
    if not secret or not auth_service.verify_totp_code(secret, payload.code):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification code.")

    access_token = auth_service.create_access_token(user_id)
    return LoginResponse(access_token=access_token)
