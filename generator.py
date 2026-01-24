"""
Модуль для взаимодействия с Stability AI API.

Отвечает за генерацию изображений через API.
Не работает напрямую с Telegram API.
"""

import asyncio
import logging
from enum import Enum
from typing import Optional

import aiohttp

from config import STABILITY_API_KEY

logger = logging.getLogger(__name__)


class StabilityModel(Enum):
    """Доступные модели Stability AI."""

    CORE = "core"      # ~$0.03, быстро, по умолчанию
    SD3 = "sd3"        # ~$0.035, лучшее качество логотипов
    ULTRA = "ultra"    # ~$0.08, максимальное качество


class GenerationError(Exception):
    """Базовое исключение для ошибок генерации."""

    def __init__(self, message: str, user_message: str):
        super().__init__(message)
        self.user_message = user_message


class APIError(GenerationError):
    """Ошибка при обращении к API."""
    pass


# Маппинг HTTP кодов на сообщения для пользователя
ERROR_MESSAGES = {
    400: "Попробуйте переформулировать описание",
    401: "Сервис временно недоступен",  # Не показываем детали про API ключ
    402: "Сервис временно недоступен",
    403: "Запрос отклонён, измените описание",
    429: "Подождите минуту и попробуйте снова",
    500: "Попробуйте позже",
}

# Базовый URL API
BASE_URL = "https://api.stability.ai/v2beta/stable-image/generate"

# Negative prompt для улучшения качества
NEGATIVE_PROMPT = (
    "text, letters, words, alphabet, numbers, digits, characters, "
    "typography, font, typeface, writing, caption, label, title, "
    "text overlay, written text, any text, readable text, "
    "watermark, signature, copyright, blurry, low quality, "
    "pixelated, multiple logos, cluttered background, realistic photo, "
    "human faces, nsfw, offensive content"
)

# Задержка перед retry при 429 (rate limit)
RETRY_DELAY_SECONDS = 10
MAX_RETRIES = 1


def _get_endpoint(model: StabilityModel) -> str:
    """Возвращает URL endpoint для указанной модели."""
    return f"{BASE_URL}/{model.value}"


def _get_user_error_message(status_code: int) -> str:
    """Возвращает понятное сообщение об ошибке для пользователя."""
    if status_code >= 500:
        return ERROR_MESSAGES[500]
    return ERROR_MESSAGES.get(status_code, "Произошла ошибка, попробуйте позже")


async def generate_image(
    prompt: str,
    style_suffix: str = "",
    model: StabilityModel = StabilityModel.CORE,
    aspect_ratio: str = "1:1",
    negative_prompt: Optional[str] = None,
) -> bytes:
    """
    Генерирует изображение через Stability AI API.

    Args:
        prompt: Текстовое описание от пользователя
        style_suffix: Дополнительные стилевые инструкции
        model: Модель для генерации (CORE, SD3, ULTRA)
        aspect_ratio: Соотношение сторон (1:1, 16:9, и т.д.)
        negative_prompt: Что исключить из генерации

    Returns:
        bytes: Байты сгенерированного изображения

    Raises:
        APIError: При ошибке API с понятным сообщением для пользователя
    """
    if not STABILITY_API_KEY:
        logger.error("STABILITY_API_KEY не установлен")
        raise APIError(
            "API key not configured",
            "Сервис временно недоступен"
        )

    # Формируем полный промпт
    full_prompt = _build_prompt(prompt, style_suffix)
    neg_prompt = negative_prompt or NEGATIVE_PROMPT

    endpoint = _get_endpoint(model)

    headers = {
        "Authorization": f"Bearer {STABILITY_API_KEY}",
        "Accept": "image/*",
    }

    logger.info(
        "Генерация изображения: model=%s, aspect_ratio=%s, prompt_length=%d",
        model.value,
        aspect_ratio,
        len(full_prompt)
    )
    logger.debug("Полный промпт: %s", full_prompt)

    retries = 0

    while True:
        # FormData создаётся внутри цикла — при retry нужен новый экземпляр
        # content_type нужен чтобы aiohttp отправлял как multipart/form-data
        form_data = aiohttp.FormData()
        form_data.add_field("prompt", full_prompt, content_type="text/plain")
        form_data.add_field("negative_prompt", neg_prompt, content_type="text/plain")
        form_data.add_field("aspect_ratio", aspect_ratio)
        form_data.add_field("output_format", "png")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    endpoint,
                    headers=headers,
                    data=form_data,
                    timeout=aiohttp.ClientTimeout(total=120)
                ) as response:
                    if response.status == 200:
                        image_bytes = await response.read()
                        logger.info(
                            "Изображение сгенерировано успешно: %d байт",
                            len(image_bytes)
                        )
                        return image_bytes

                    # Обработка 429 (rate limit) с retry
                    if response.status == 429 and retries < MAX_RETRIES:
                        retries += 1
                        logger.warning(
                            "Rate limit (429), retry %d/%d через %d сек",
                            retries,
                            MAX_RETRIES,
                            RETRY_DELAY_SECONDS
                        )
                        await asyncio.sleep(RETRY_DELAY_SECONDS)
                        continue

                    # Обработка других ошибок
                    error_text = await response.text()
                    logger.error(
                        "Ошибка API: status=%d, response=%s",
                        response.status,
                        error_text[:500]
                    )

                    user_message = _get_user_error_message(response.status)
                    raise APIError(
                        f"API returned {response.status}: {error_text}",
                        user_message
                    )

        except aiohttp.ClientError as e:
            logger.exception("Сетевая ошибка при запросе к API")
            raise APIError(
                f"Network error: {e}",
                "Ошибка соединения, попробуйте позже"
            ) from e
        except asyncio.TimeoutError:
            logger.error("Таймаут при запросе к API")
            raise APIError(
                "Request timeout",
                "Сервер не ответил вовремя, попробуйте позже"
            )


def _build_prompt(user_prompt: str, style_suffix: str = "") -> str:
    """
    Формирует полный промпт для генерации логотипа.

    Args:
        user_prompt: Описание от пользователя
        style_suffix: Дополнительные стилевые модификаторы

    Returns:
        str: Полный промпт для API
    """
    parts = [user_prompt.strip()]

    if style_suffix:
        parts.append(style_suffix)

    parts.extend([
        "logo design",
        "emblem",
        "icon",
        "NO TEXT",
        "NO LETTERS",
        "NO WORDS",
        "symbol only",
        "without any text",
        "professional quality",
        "centered composition",
        "clean white background",
        "vector graphic style"
    ])

    return ", ".join(parts)


async def test_api() -> None:
    """
    Тестовая функция для проверки работы API.

    Генерирует простой тестовый логотип.
    Запуск: python -c "import asyncio; from generator import test_api; asyncio.run(test_api())"
    """
    logging.basicConfig(level=logging.DEBUG)

    try:
        logger.info("Запуск тестовой генерации...")
        image_bytes = await generate_image(
            prompt="simple geometric cat logo",
            style_suffix="minimalist, clean lines",
        )

        # Сохраняем результат для проверки
        with open("test_logo.png", "wb") as f:
            f.write(image_bytes)

        logger.info("Тест успешен! Изображение сохранено в test_logo.png")

    except APIError as e:
        logger.error("Тест провален: %s (user message: %s)", e, e.user_message)
        raise
