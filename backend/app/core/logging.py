"""
Logging configuration using Loguru.
"""
import sys
from loguru import logger
from app.core.config import settings


def setup_logging():
    """Configure application logging."""
    
    # Remove default handler
    logger.remove()

    # Console handler with custom format
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    logger.add(
        sys.stdout,
        format=log_format,
        level=settings.LOG_LEVEL,
        colorize=True,
    )

    # File handler for errors
    logger.add(
        "logs/error.log",
        rotation="10 MB",
        retention="30 days",
        level="ERROR",
        format=log_format,
    )

    # File handler for all logs
    logger.add(
        "logs/app.log",
        rotation="50 MB",
        retention="7 days",
        level=settings.LOG_LEVEL,
        format=log_format,
    )

    # Sentry integration if configured
    if settings.SENTRY_DSN:
        import sentry_sdk
        
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.APP_ENV,
            traces_sample_rate=1.0 if settings.DEBUG else 0.1,
        )
        logger.info("Sentry monitoring enabled")

    logger.info(f"Logging initialized at {settings.LOG_LEVEL} level")


# Export configured logger
__all__ = ["logger"]
