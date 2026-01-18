"""
Конфигурационный файл для Telegram-бота генерации логотипов
"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
# Сначала пробуем загрузить из текущей директории
env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    load_dotenv(dotenv_path=env_path, override=True)
else:
    # Если файл не найден, пробуем загрузить из корня проекта
    load_dotenv(override=True)

# Telegram Bot Token (получить у @BotFather)
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '').strip()

# Stability AI API Key (получить на https://platform.stability.ai/account/keys)
STABILITY_API_KEY = os.getenv('STABILITY_API_KEY', '').strip()

# Модель Stability AI для генерации логотипов
# Доступные модели:
# - stable-diffusion-xl-1024-v1-0 (SDXL, 1024x1024)
# - stable-diffusion-xl-1024-v0-9 (SDXL, 1024x1024)
# - stable-diffusion-v1-6 (SD 1.6, до 1024x1024)
# - stable-diffusion-512-v2-1 (SD 2.1, 512x512)
STABILITY_MODEL = os.getenv(
    'STABILITY_MODEL',
    'stable-diffusion-xl-1024-v1-0'
)

# Параметры генерации по умолчанию
DEFAULT_GUIDANCE_SCALE = 7.5
DEFAULT_STEPS = 50
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
DEFAULT_SAMPLER = "K_DPMPP_2M"  # Доступные: K_DPMPP_2M, K_DPMPP_2S_ANCESTRAL, K_DPM_2, K_DPM_2_ANCESTRAL, K_EULER, K_EULER_ANCESTRAL, K_HEUN, K_LMS

# Сообщения бота
MESSAGES = {
    'start': (
        '👋 Привет! Я бот для генерации логотипов.\n\n'
        'Просто опиши, какой логотип ты хочешь, и я создам его для тебя!\n\n'
        'Примеры запросов:\n'
        '• "Логотип для кофейни с кофейными зернами"\n'
        '• "Современный логотип IT-компании"\n'
        '• "Минималистичный логотип для бренда одежды"\n\n'
        'Отправь мне описание, и я сгенерирую логотип! 🎨'
    ),
    'help': (
        '📖 Помощь по использованию бота:\n\n'
        '1. Отправь текстовое описание логотипа\n'
        '2. Дождись генерации (обычно 10-30 секунд)\n'
        '3. Получи готовый логотип!\n\n'
        '💡 Советы:\n'
        '• Будь конкретным в описании\n'
        '• Укажи стиль (минималистичный, современный, классический)\n'
        '• Опиши цвета, если важно\n'
        '• Можешь указать тип бизнеса или отрасли\n\n'
        'Примеры хороших запросов:\n'
        '• "Логотип для стартапа в сфере технологий, синий цвет, минималистичный"\n'
        '• "Классический логотип ресторана с вилкой и ножом, элегантный стиль"'
    ),
    'processing': '⏳ Генерирую логотип... Это может занять некоторое время.',
    'error': '❌ Произошла ошибка при генерации. Попробуй еще раз или проверь описание.',
    'no_token': '⚠️ Ошибка конфигурации: отсутствует API токен.',
    'empty_request': '⚠️ Пожалуйста, отправь описание логотипа текстом.'
}
