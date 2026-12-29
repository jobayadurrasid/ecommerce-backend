from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "E-commerce Ordering & Payment System"
    DEBUG: bool = True
    SECRET_KEY: str = "super-secret-key"

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/ecommerce"
    # Per process: max connections = DB_POOL_SIZE + DB_MAX_OVERFLOW.
    # The total across all processes must stay below the database/pooler limit.
    DB_POOL_SIZE: int = 3
    DB_MAX_OVERFLOW: int = 2
    REDIS_URL: str = "redis://localhost:6379/0"

    ALLOWED_ORIGINS: list[str] = ["*"]

    # JWT Settings
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Demo payments: hosted fake checkout page for providers without API keys.
    # Never enable in a real shop: orders are marked paid without any money.
    PAYMENT_DEMO_MODE: bool = False
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    # Stripe Settings
    STRIPE_SECRET_KEY: Optional[str] = ""
    STRIPE_WEBHOOK_SECRET: Optional[str] = ""

    # bKash Settings
    BKASH_APP_KEY: Optional[str] = ""
    BKASH_APP_SECRET: Optional[str] = ""
    BKASH_USERNAME: Optional[str] = ""
    BKASH_PASSWORD: Optional[str] = ""
    BKASH_BASE_URL: Optional[str] = "https://tokenized.sandbox.bka.sh/v2.0-beta"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
