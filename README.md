# Telegram Logo Generator Bot

Telegram-бот для генерации логотипов и иллюстраций по текстовому описанию через Stability AI API.

## Возможности

- Генерация логотипов по текстовому описанию
- 5 встроенных стилей оформления
- Асинхронная обработка запросов
- Понятные сообщения об ошибках

## Стили

| Команда | Название | Описание |
|---------|----------|----------|
| `/style minimal` | Минимализм | Чистые линии, простые формы |
| `/style vintage` | Винтаж | Ретро-стиль, классика |
| `/style tech` | Тех | Современный, футуристичный |
| `/style hand_drawn` | Рисованный | Как нарисованный от руки |
| `/style corporate` | Корпоративный | Деловой, профессиональный |

## Команды бота

- `/start` — начать работу с ботом
- `/help` — справка по использованию
- `/styles` — список доступных стилей
- `/style <имя>` — выбрать стиль

## Установка

### Требования

- Python 3.11+
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))
- Stability AI API Key (получить на [platform.stability.ai](https://platform.stability.ai/))

### Шаги установки

1. Клонируйте репозиторий:
```bash
git clone https://github.com/your-username/BotGenerateLogo.git
cd BotGenerateLogo
```

2. Создайте виртуальное окружение:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# или
.venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл `.env` из шаблона:
```bash
cp .env.example .env
```

5. Заполните `.env` своими данными:
```env
TELEGRAM_TOKEN=your_telegram_bot_token_here
STABILITY_API_KEY=your_stability_api_key_here
LOG_LEVEL=INFO
DEFAULT_STYLE=minimal
DEFAULT_MODEL=core
ASPECT_RATIO=1:1
```

6. Запустите бота:
```bash
python main.py
```

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Опишите желаемый логотип текстом
4. Получите сгенерированное изображение

### Примеры описаний

- «Логотип кофейни с чашкой»
- «Минималистичный лев для спортклуба»
- «Геометрический логотип IT-компании»

## Структура проекта

```
BotGenerateLogo/
├── main.py           # Точка входа, инициализация бота
├── config.py         # Загрузка конфигурации из .env
├── generator.py      # Взаимодействие с Stability AI API
├── handlers.py       # Обработчики команд и сообщений
├── styles.py         # Пресеты стилей
├── utils.py          # Вспомогательные функции
├── requirements.txt
├── .env.example      # Шаблон переменных окружения
└── README.md
```

## Конфигурация

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `TELEGRAM_TOKEN` | Токен Telegram бота | — |
| `STABILITY_API_KEY` | API ключ Stability AI | — |
| `LOG_LEVEL` | Уровень логирования | `INFO` |
| `DEFAULT_STYLE` | Стиль по умолчанию | `minimal` |
| `DEFAULT_MODEL` | Модель Stability AI | `core` |
| `ASPECT_RATIO` | Соотношение сторон | `1:1` |

## Тестирование API

Проверить работу Stability AI API отдельно от бота:

```bash
python -c "import asyncio; from generator import test_api; asyncio.run(test_api())"
```

При успехе создастся файл `test_logo.png`.

## Деплой

Бот готов к деплою на:
- [Koyeb](https://www.koyeb.com/)
- [Railway](https://railway.app/)
- [Render](https://render.com/)

Убедитесь, что переменные окружения настроены в панели хостинга.

## Стоимость

Генерация изображений через Stability AI платная:

| Модель | Стоимость |
|--------|-----------|
| Core | ~$0.03 за изображение |
| SD3 | ~$0.035 за изображение |
| Ultra | ~$0.08 за изображение |

## Лицензия

MIT
