"""
Тесты для модуля config.py.

Покрывает:
- Загрузку переменных окружения
- Валидацию конфигурации
- Настройку логирования
"""

import importlib
import logging
from unittest.mock import patch

import pytest


def reload_config_with_env(env_vars: dict):
    """
    Перезагружает модуль config с указанными переменными окружения.

    Мокает load_dotenv чтобы она не перезаписывала переменные из .env файла.
    """
    with patch.dict("os.environ", env_vars, clear=True):
        with patch("dotenv.load_dotenv"):  # Мокаем load_dotenv
            import config
            importlib.reload(config)
            return config


class TestValidateConfig:
    """Тесты для validate_config()."""

    def test_validate_config_success(self):
        """Валидация проходит при наличии всех обязательных переменных."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test_token",
            "STABILITY_API_KEY": "test_key",
        })
        assert config.validate_config() is True

    def test_validate_config_missing_telegram_token(self):
        """Ошибка при отсутствии TELEGRAM_TOKEN."""
        config = reload_config_with_env({
            "STABILITY_API_KEY": "test_key",
        })
        with pytest.raises(ValueError) as exc_info:
            config.validate_config()
        assert "TELEGRAM_TOKEN" in str(exc_info.value)

    def test_validate_config_missing_stability_key(self):
        """Ошибка при отсутствии STABILITY_API_KEY."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test_token",
        })
        with pytest.raises(ValueError) as exc_info:
            config.validate_config()
        assert "STABILITY_API_KEY" in str(exc_info.value)

    def test_validate_config_missing_both(self):
        """Ошибка при отсутствии обеих обязательных переменных."""
        config = reload_config_with_env({})
        with pytest.raises(ValueError) as exc_info:
            config.validate_config()
        error_message = str(exc_info.value)
        assert "TELEGRAM_TOKEN" in error_message
        assert "STABILITY_API_KEY" in error_message


class TestDefaultValues:
    """Тесты для дефолтных значений конфигурации."""

    def test_default_log_level(self):
        """LOG_LEVEL по умолчанию INFO."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        assert config.LOG_LEVEL == "INFO"

    def test_default_style(self):
        """DEFAULT_STYLE по умолчанию minimal."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        assert config.DEFAULT_STYLE == "minimal"

    def test_default_model(self):
        """DEFAULT_MODEL по умолчанию core."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        assert config.DEFAULT_MODEL == "core"

    def test_default_aspect_ratio(self):
        """ASPECT_RATIO по умолчанию 1:1."""
        config = reload_config_with_env({
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        assert config.ASPECT_RATIO == "1:1"


def reset_root_logger():
    """Сбрасывает root logger в исходное состояние для изоляции тестов."""
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(logging.WARNING)  # Дефолтный уровень


class TestSetupLogging:
    """Тесты для setup_logging()."""

    def test_setup_logging_sets_level(self):
        """setup_logging() устанавливает правильный уровень логирования."""
        reset_root_logger()
        config = reload_config_with_env({
            "LOG_LEVEL": "DEBUG",
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        config.setup_logging()

        root_logger = logging.getLogger()
        assert root_logger.level == logging.DEBUG

    def test_setup_logging_invalid_level_defaults_to_info(self):
        """При невалидном LOG_LEVEL используется INFO."""
        reset_root_logger()
        config = reload_config_with_env({
            "LOG_LEVEL": "INVALID",
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        config.setup_logging()

        root_logger = logging.getLogger()
        assert root_logger.level == logging.INFO

    def test_setup_logging_suppresses_http_libs(self):
        """HTTP библиотеки логируют только WARNING и выше."""
        reset_root_logger()
        config = reload_config_with_env({
            "LOG_LEVEL": "DEBUG",
            "TELEGRAM_TOKEN": "test",
            "STABILITY_API_KEY": "test",
        })
        config.setup_logging()

        httpx_logger = logging.getLogger("httpx")
        httpcore_logger = logging.getLogger("httpcore")

        assert httpx_logger.level == logging.WARNING
        assert httpcore_logger.level == logging.WARNING
