"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow",
    )

    app_name: str = "MamiCare API"
    app_env: Literal["development", "staging", "production"] = "development"

    mongodb_uri: str = Field(
        default="mongodb://127.0.0.1:27017/mamicare",
        alias="MONGODB_URI",
    )
    mongodb_db_name: str = Field(
        default="mamicare",
        alias="MONGODB_DB_NAME",
    )

    data_dir: str = Field(default="backend/app/data", alias="DATA_DIR")
    knowledge_base_dir: str = Field(
        default="backend/app/rag/knowledge_base",
        alias="KNOWLEDGE_BASE_DIR",
    )
    vector_store_dir: str = Field(
        default="backend/app/data/vector_store",
        alias="VECTOR_STORE_DIR",
    )
    reindex_on_startup: bool = Field(
        default=True,
        alias="REINDEX_ON_STARTUP",
    )
    empathy_model_name: str = Field(
        default="microsoft/DialoGPT-medium",
        alias="EMPATHY_MODEL_NAME",
    )
    empathy_max_new_tokens: int = Field(
        default=128,
        alias="EMPATHY_MAX_NEW_TOKENS",
    )

    jwt_secret_key: str = Field(default="change-this-secret", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    # WhatsApp Business Cloud API Configuration
    whatsapp_verify_token: str = Field(default="", alias="WHATSAPP_VERIFY_TOKEN")
    whatsapp_access_token: str = Field(default="", alias="WHATSAPP_ACCESS_TOKEN")
    whatsapp_phone_number_id: str = Field(default="", alias="WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_api_base_url: str = Field(default="https://graph.facebook.com/v19.0", alias="WHATSAPP_API_BASE_URL")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
