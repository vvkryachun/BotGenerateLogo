"""
Вспомогательные функции.

Хелперы, форматирование, утилиты.
Не содержит бизнес-логику.
"""

import logging
import re
from typing import Any

from deep_translator import GoogleTranslator

logger = logging.getLogger(__name__)


def is_cyrillic(text: str) -> bool:
    """
    Проверяет, содержит ли текст кириллицу.

    Args:
        text: Текст для проверки

    Returns:
        bool: True если есть кириллические символы
    """
    return bool(re.search(r"[а-яёА-ЯЁ]", text))


def translate_to_english(text: str) -> str:
    """
    Переводит текст на английский, если он на русском.

    Args:
        text: Исходный текст

    Returns:
        str: Переведённый текст или исходный, если перевод не нужен
    """
    if not is_cyrillic(text):
        return text

    try:
        translator = GoogleTranslator(source="ru", target="en")
        translated = translator.translate(text)
        logger.info("Перевод: '%s' -> '%s'", text[:50], translated[:50] if translated else "")
        return translated or text
    except Exception as e:
        logger.warning("Ошибка перевода: %s", e)
        return text


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Обрезает текст до указанной длины.

    Args:
        text: Исходный текст
        max_length: Максимальная длина

    Returns:
        str: Обрезанный текст с "..." если был сокращён
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def sanitize_prompt(text: str) -> str:
    """
    Очищает пользовательский промпт.

    Удаляет лишние пробелы и опасные символы.

    Args:
        text: Исходный текст от пользователя

    Returns:
        str: Очищенный текст
    """
    # Удаляем лишние пробелы
    cleaned = " ".join(text.split())

    # Ограничиваем длину
    if len(cleaned) > 500:
        cleaned = cleaned[:500]
        logger.warning("Промпт обрезан до 500 символов")

    return cleaned


def format_error_message(error_type: str, details: str | None = None) -> str:
    """
    Форматирует сообщение об ошибке для пользователя.

    Args:
        error_type: Тип ошибки
        details: Дополнительные детали

    Returns:
        str: Отформатированное сообщение
    """
    base_message = f"Произошла ошибка: {error_type}"

    if details:
        return f"{base_message}\n{details}"

    return base_message


def log_user_action(user_id: int, action: str, details: dict[str, Any] | None = None) -> None:
    """
    Логирует действие пользователя.

    Args:
        user_id: ID пользователя Telegram
        action: Название действия
        details: Дополнительные данные
    """
    extra = {"user_id": user_id, "action": action}

    if details:
        extra.update(details)

    logger.info("User action: %s", action, extra=extra)
