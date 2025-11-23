"""Pydantic models for authentication and 2FA flows."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

import pyotp
from pydantic import BaseModel, EmailStr, Field, SecretStr


class UserCreateRequest(BaseModel):
    email: EmailStr
    password: SecretStr = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: SecretStr


class LoginResponse(BaseModel):
    access_token: Optional[str] = None
    token_type: str = "bearer"
    requires_2fa: bool = False
    temp_token: Optional[str] = None


class TwoFactorSetupResponse(BaseModel):
    secret: str
    otpauth_url: str


class TwoFactorEnableRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)


class TwoFactorVerifyRequest(BaseModel):
    temp_token: str
    code: str = Field(..., min_length=6, max_length=6)


class UserResponse(BaseModel):
    user_id: str
    email: EmailStr
    full_name: Optional[str] = None
    two_factor_enabled: bool = False
    two_factor_verified_at: Optional[datetime] = None

    @classmethod
    def from_mongo(cls, data: dict) -> "UserResponse":
        cleaned = dict(data)
        cleaned["user_id"] = str(cleaned.pop("_id"))
        cleaned.pop("hashed_password", None)
        cleaned.pop("two_factor_secret", None)
        return cls(**cleaned)


def build_otpauth_url(secret: str, email: str, issuer: str) -> str:
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=email, issuer_name=issuer)
