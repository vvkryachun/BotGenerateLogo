"""
Точка входа приложения.

Инициализация и запуск Telegram бота.
Не содержит бизнес-логику, только настройку и запуск.
"""

import logging

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from config import TELEGRAM_TOKEN, setup_logging, validate_config
from handlers import (
    error_handler,
    handle_text_message,
    help_command,
    start_command,
    style_command,
    styles_command,
)

logger = logging.getLogger(__name__)


def create_application() -> Application:
    """
    Создаёт и настраивает приложение Telegram бота.

    Returns:
        Application: Настроенное приложение
    """
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("styles", styles_command))
    application.add_handler(CommandHandler("style", style_command))

    # Обработчик текстовых сообщений (генерация логотипов)
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
    )

    # Глобальный обработчик ошибок
    application.add_error_handler(error_handler)

    return application


def main() -> None:
    """Запускает бота."""
    # Настраиваем логирование
    setup_logging()

    # Проверяем конфигурацию
    validate_config()

    logger.info("Запуск бота...")

    # Создаём и запускаем приложение
    application = create_application()
    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
