"""
Загрузка и валидация конфигурации из .env.

Не содержит бизнес-логику приложения.
"""

import logging
import os

from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
TELEGRAM_TOKEN: str | None = os.getenv("TELEGRAM_TOKEN")

# Stability AI
STABILITY_API_KEY: str | None = os.getenv("STABILITY_API_KEY")

# App Settings
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
DEFAULT_STYLE: str = os.getenv("DEFAULT_STYLE", "minimal")
DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "core")
ASPECT_RATIO: str = os.getenv("ASPECT_RATIO", "1:1")


def validate_config() -> bool:
    """
    Проверяет наличие обязательных переменных окружения.

    Returns:
        bool: True если конфигурация валидна

    Raises:
        ValueError: Если отсутствуют обязательные переменные
    """
    missing = []

    if not TELEGRAM_TOKEN:
        missing.append("TELEGRAM_TOKEN")

    if not STABILITY_API_KEY:
        missing.append("STABILITY_API_KEY")

    if missing:
        raise ValueError(f"Отсутствуют обязательные переменные: {', '.join(missing)}")

    return True


def setup_logging() -> None:
    """Настраивает логирование согласно LOG_LEVEL."""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    # Уменьшаем шум от HTTP библиотек
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
