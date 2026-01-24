"""
Обработчики команд и сообщений Telegram.

Отвечает за UX-логику и взаимодействие с пользователем.
Не делает прямых запросов к внешним API (использует generator.py).
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes

from config import ASPECT_RATIO, DEFAULT_STYLE
from generator import APIError, StabilityModel, generate_image
from styles import format_styles_list, get_style_suffix, is_valid_style
from utils import log_user_action, sanitize_prompt, translate_to_english, truncate_text

logger = logging.getLogger(__name__)

# Сообщения бота
MESSAGES = {
    "start": (
        "Привет! Я генерирую логотипы по описанию.\n\n"
        "Просто отправь мне текстовое описание желаемого логотипа, "
        "и я создам его для тебя.\n\n"
        "Команды:\n"
        "/help — справка\n"
        "/styles — список стилей\n"
        "/style <имя> — выбрать стиль"
    ),
    "help": (
        "Как пользоваться ботом:\n\n"
        "1. Отправь описание логотипа текстом\n"
        "2. Подожди ~10-30 секунд\n"
        "3. Получи сгенерированное изображение\n\n"
        "Примеры описаний:\n"
        "• «Логотип кофейни с чашкой»\n"
        "• «Минималистичный лев для спортклуба»\n"
        "• «Геометрический логотип IT-компании»\n\n"
        "Команды:\n"
        "/styles — список доступных стилей\n"
        "/style minimal — выбрать стиль"
    ),
    "generating": "Генерирую логотип...",
    "style_changed": "Стиль изменён на: {style}",
    "style_invalid": "Неизвестный стиль. Используй /styles для списка.",
    "style_current": "Текущий стиль: {style}\n\nИспользуй /style <имя> для смены.",
    "empty_prompt": "Отправь описание логотипа текстом.",
    "error_generic": "Произошла ошибка. Попробуй позже.",
}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start."""
    if not update.effective_user or not update.message:
        return

    user_id = update.effective_user.id
    log_user_action(user_id, "start")

    # Устанавливаем стиль по умолчанию
    context.user_data["style"] = DEFAULT_STYLE

    await update.message.reply_text(MESSAGES["start"])


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help."""
    if not update.effective_user or not update.message:
        return

    log_user_action(update.effective_user.id, "help")
    await update.message.reply_text(MESSAGES["help"])


async def styles_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /styles — показывает список стилей."""
    if not update.effective_user or not update.message:
        return

    log_user_action(update.effective_user.id, "styles")

    current_style = context.user_data.get("style", DEFAULT_STYLE)
    styles_text = format_styles_list()
    styles_text += f"\nТекущий стиль: {current_style}"

    await update.message.reply_text(styles_text)


async def style_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /style <имя> — меняет стиль."""
    if not update.effective_user or not update.message:
        return

    user_id = update.effective_user.id

    # Получаем аргумент команды
    if context.args and len(context.args) > 0:
        style_name = context.args[0].lower()

        if is_valid_style(style_name):
            context.user_data["style"] = style_name
            log_user_action(user_id, "style_changed", {"style": style_name})
            await update.message.reply_text(
                MESSAGES["style_changed"].format(style=style_name)
            )
        else:
            await update.message.reply_text(MESSAGES["style_invalid"])
    else:
        # Показываем текущий стиль
        current_style = context.user_data.get("style", DEFAULT_STYLE)
        await update.message.reply_text(
            MESSAGES["style_current"].format(style=current_style)
        )


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик текстовых сообщений — генерация логотипа.

    Получает описание от пользователя и генерирует изображение.
    """
    if not update.effective_user or not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    user_prompt = update.message.text.strip()

    # Проверяем на пустое сообщение
    if not user_prompt:
        await update.message.reply_text(MESSAGES["empty_prompt"])
        return

    # Очищаем и переводим промпт
    clean_prompt = sanitize_prompt(user_prompt)
    translated_prompt = translate_to_english(clean_prompt)

    log_user_action(
        user_id,
        "generate_request",
        {"prompt_preview": truncate_text(clean_prompt, 50)},
    )

    # Получаем текущий стиль пользователя
    style_name = context.user_data.get("style", DEFAULT_STYLE)
    style_suffix = get_style_suffix(style_name)

    # Отправляем сообщение о генерации
    status_message = await update.message.reply_text(MESSAGES["generating"])

    try:
        # Генерируем изображение
        image_bytes = await generate_image(
            prompt=translated_prompt,
            style_suffix=style_suffix,
            model=StabilityModel.SD3,
            aspect_ratio=ASPECT_RATIO,
        )

        # Отправляем результат
        await update.message.reply_photo(
            photo=image_bytes,
            caption=f"Логотип: {truncate_text(clean_prompt, 100)}",
        )

        log_user_action(user_id, "generate_success")

        # Удаляем сообщение о генерации
        await status_message.delete()

    except APIError as e:
        logger.error("API error for user %d: %s", user_id, e)
        await status_message.edit_text(e.user_message)
        log_user_action(user_id, "generate_error", {"error": str(e)})

    except Exception as e:
        logger.exception("Unexpected error for user %d", user_id)
        await status_message.edit_text(MESSAGES["error_generic"])
        log_user_action(user_id, "generate_error", {"error": str(e)})


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Глобальный обработчик ошибок."""
    logger.error("Exception while handling update:", exc_info=context.error)

    # Пытаемся отправить сообщение пользователю
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(MESSAGES["error_generic"])
        except Exception:
            pass  # Игнорируем ошибки при отправке
