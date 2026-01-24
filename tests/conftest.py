"""
Общие фикстуры для тестов.
"""

import os
import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

# Добавляем корень проекта в path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Устанавливает тестовые переменные окружения."""
    monkeypatch.setenv("TELEGRAM_TOKEN", "test_telegram_token")
    monkeypatch.setenv("STABILITY_API_KEY", "test_stability_key")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DEFAULT_STYLE", "minimal")
    monkeypatch.setenv("DEFAULT_MODEL", "core")
    monkeypatch.setenv("ASPECT_RATIO", "1:1")


@pytest.fixture
def mock_telegram_update():
    """Создаёт мок объекта Update от Telegram."""
    update = MagicMock()
    update.effective_user = MagicMock()
    update.effective_user.id = 123456789
    update.message = AsyncMock()
    update.message.text = "Test prompt"
    update.message.reply_text = AsyncMock()
    update.message.reply_photo = AsyncMock()
    return update


@pytest.fixture
def mock_telegram_context():
    """Создаёт мок объекта Context от Telegram."""
    context = MagicMock()
    context.user_data = {}
    context.args = []
    context.error = None
    return context


@pytest.fixture
def sample_image_bytes():
    """Возвращает тестовые байты изображения (минимальный PNG)."""
    # Минимальный валидный PNG (1x1 пиксель)
    return bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
        0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  # IHDR chunk
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,  # 1x1 pixel
        0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,
        0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,
        0x54, 0x08, 0xD7, 0x63, 0xF8, 0xFF, 0xFF, 0x3F,
        0x00, 0x05, 0xFE, 0x02, 0xFE, 0xDC, 0xCC, 0x59,
        0xE7, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,
        0x44, 0xAE, 0x42, 0x60, 0x82
    ])
