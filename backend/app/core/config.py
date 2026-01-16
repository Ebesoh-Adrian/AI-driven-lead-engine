"""
Application configuration using Pydantic Settings.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "Lead Engine API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_VERSION: str = "v1"
    PORT: int = 8000

    # Security
    SECRET_KEY: str
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]

    # Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_SERVICE_KEY: str

    # Google Gemini
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # Gmail API
    GMAIL_CLIENT_ID: str
    GMAIL_CLIENT_SECRET: str
    GMAIL_REDIRECT_URI: str
    GMAIL_REFRESH_TOKEN: str = ""
    GMAIL_FROM_EMAIL: str

    # WhatsApp
    WHATSAPP_ACCESS_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_BUSINESS_ACCOUNT_ID: str = ""
    WHATSAPP_VERIFY_TOKEN: str = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Scraping
    SCRAPER_MAX_RESULTS: int = 50
    SCRAPER_DELAY_MS: int = 2000
    SCRAPER_HEADLESS: bool = True
    SCRAPER_USER_AGENT: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )

    # Rate Limiting
    RATE_LIMIT_EMAILS_PER_HOUR: int = 50
    RATE_LIMIT_WHATSAPP_PER_HOUR: int = 20
    RATE_LIMIT_SCRAPER_PER_DAY: int = 500

    # AI Configuration
    AI_LEAD_SCORE_THRESHOLD: int = 60
    AI_MAX_TOKENS: int = 500
    AI_TEMPERATURE: float = 0.7

    # Monitoring
    SENTRY_DSN: str = ""
    LOG_LEVEL: str = "INFO"

    # Feature Flags
    ENABLE_AUTO_SEND: bool = False
    ENABLE_SENTIMENT_ANALYSIS: bool = True
    ENABLE_BLACKLIST_CHECK: bool = True

    # Optional External Services
    PROXYCURL_API_KEY: str = ""
    HUNTER_IO_API_KEY: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
