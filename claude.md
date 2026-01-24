# Проект: Telegram Logo Generator Bot

## Контекст

Telegram-бот для генерации логотипов и иллюстраций по текстовому описанию через Stability AI API. Пользователь отправляет текстовый запрос — получает сгенерированное изображение.

**Стек:** Python 3.11+, python-telegram-bot 20+, aiohttp, Stability AI API  
**Деплой:** Koyeb / Railway / Render  
**Секреты:** хранятся в `.env`, загружаются через `python-dotenv`

## Архитектура
```
logo_bot/
├── main.py           # Точка входа, инициализация бота
├── config.py         # Загрузка конфигурации из .env
├── generator.py      # Взаимодействие с Stability AI API
├── handlers.py       # Обработчики команд и сообщений Telegram
├── styles.py         # Пресеты стилей и промпт-инжиниринг
├── utils.py          # Вспомогательные функции
├── requirements.txt
├── .env              # Секреты (не коммитить!)
├── .env.example      # Шаблон переменных окружения
├── .gitignore
├── .agent_output/    # Папка обмена данными между агентами
└── README.md
```

### Зоны ответственности модулей

| Модуль | Отвечает за | Не должен делать |
|--------|-------------|------------------|
| `main.py` | Запуск бота, регистрация handlers | Бизнес-логику, работу с API |
| `config.py` | Загрузка и валидация настроек | Логику приложения |
| `generator.py` | Запросы к Stability AI, обработка ответов | Работу с Telegram API |
| `handlers.py` | Обработка сообщений, UX-логика | Прямые запросы к внешним API |
| `styles.py` | Формирование промптов, пресеты | I/O операции |
| `utils.py` | Хелперы, форматирование, логирование | Бизнес-логику |

## Правила для агентов

### Общие принципы

- **Не изменять файлы вне своей зоны ответственности** — generator.py не трогает handlers.py и наоборот
- **При неясности — спрашивать**, не додумывать требования
- **Сначала читать существующий код**, потом писать новый
- **Один коммит — одна логическая задача**
- **Тесты пишутся параллельно с кодом**, не после

### Что делать

- Использовать async/await для всех I/O операций
- Типизировать все функции через type hints
- Логировать через `logging`, не `print()`
- Оборачивать внешние вызовы в try/except
- Возвращать понятные ошибки пользователю

### Чего не делать

- Не хардкодить секреты — только через `.env`
- Не коммитить `.env` файл
- Не использовать синхронные библиотеки (requests) — только aiohttp
- Не игнорировать ошибки API — всегда обрабатывать
- Не оставлять print() в продакшн-коде

### Приоритеты

1. **Работоспособность** — бот должен отвечать всегда
2. **Обработка ошибок** — пользователь получает понятное сообщение
3. **Читаемость кода** — понятные имена, docstrings
4. **Производительность** — оптимизации в последнюю очередь

## Роли субагентов

При работе над проектом агенты делятся на роли:

**implementer** — пишет код по спецификации
- Работает только с указанными файлами
- Следует code style проекта
- Не принимает архитектурных решений самостоятельно

**reviewer** — проверяет код
- Ищет баги, несоответствия стилю
- Проверяет обработку ошибок
- Предлагает улучшения, но не правит код напрямую

**tester** — пишет и запускает тесты
- Покрывает edge cases
- Тестирует интеграции с моками
- Проверяет error handling

**debugger** — исправляет баги
- Анализирует логи и трейсбеки
- Локализует проблему
- Минимально инвазивные фиксы

## Форматы коммуникации

### Папка обмена данными
```
.agent_output/
├── tasks/              # JSON-файлы с задачами
│   ├── 001_implement_generator.json
│   ├── 002_review_generator.json
│   └── 003_fix_generator.json
├── code/               # Результаты работы (код)
│   └── generator.py
├── reviews/            # Результаты ревью
│   └── generator_review.md
├── tests/              # Тесты
│   └── test_generator.py
└── status.json         # Общий статус проекта
```

### Структура задачи (JSON)

Каждая задача — отдельный файл в `.agent_output/tasks/`:
```json
{
  "id": "001",
  "created_at": "2025-01-18T10:00:00",
  "from": "orchestrator",
  "to": "implementer",
  "type": "implement",
  "status": "pending",
  "priority": "high",
  "input": {
    "target_file": "generator.py",
    "spec": "Интеграция со Stability AI API по CLAUDE.md",
    "dependencies": []
  },
  "output": {
    "file": null,
    "notes": null
  },
  "next_task": "002"
}
```

### Поля задачи

| Поле | Описание |
|------|----------|
| `id` | Уникальный номер задачи |
| `from` | Кто создал задачу |
| `to` | Какой агент выполняет |
| `type` | implement / review / test / fix / debug |
| `status` | pending / in_progress / done / blocked |
| `priority` | high / medium / low |
| `input` | Входные данные для агента |
| `output` | Результат работы агента |
| `next_task` | ID следующей задачи в цепочке |

### Статусы задач

- `pending` — ожидает выполнения
- `in_progress` — агент взял в работу
- `done` — завершено успешно
- `blocked` — нужна информация или исправления
- `failed` — не удалось выполнить

### Flow работы агента

**1. Агент проверяет новые задачи:**
```
Проверь .agent_output/tasks/ на задачи со статусом "pending" для твоей роли
```

**2. Агент берёт задачу в работу:**
- Меняет `status` на `in_progress`
- Читает `input`
- Выполняет работу

**3. Агент завершает задачу:**
- Сохраняет результат в соответствующую папку:
  - Код → `.agent_output/code/`
  - Ревью → `.agent_output/reviews/`
  - Тесты → `.agent_output/tests/`
- Заполняет `output` в JSON
- Меняет `status` на `done`
- Создаёт следующую задачу если нужно

### Пример цепочки задач

**Задача 001 — Implementer пишет код:**
```json
{
  "id": "001",
  "to": "implementer",
  "type": "implement",
  "status": "done",
  "input": {
    "target_file": "generator.py"
  },
  "output": {
    "file": ".agent_output/code/generator.py",
    "notes": "Реализовал async генерацию, добавил retry"
  },
  "next_task": "002"
}
```

**Задача 002 — Reviewer проверяет:**
```json
{
  "id": "002",
  "to": "reviewer",
  "type": "review",
  "status": "done",
  "input": {
    "file": ".agent_output/code/generator.py",
    "depends_on": "001"
  },
  "output": {
    "file": ".agent_output/reviews/generator_review.md",
    "approved": false,
    "issues_count": 2
  },
  "next_task": "003"
}
```

**Задача 003 — Implementer исправляет:**
```json
{
  "id": "003",
  "to": "implementer",
  "type": "fix",
  "status": "pending",
  "input": {
    "file": ".agent_output/code/generator.py",
    "review": ".agent_output/reviews/generator_review.md",
    "depends_on": "002"
  },
  "output": {
    "file": null,
    "notes": null
  },
  "next_task": "004"
}
```

### Формат ревью (.md)
```markdown
# Code Review: generator.py

**Reviewer:** reviewer  
**Date:** 2025-01-18  
**Status:** Требует исправлений

## Критичное (блокирует)

- **Строка 45:** Нет обработки HTTP 429 (rate limit)
- **Строка 67:** STABILITY_API_KEY может быть None — добавить проверку

## Рекомендации

- Строка 12: Вынести URL в константу в config.py
- Строка 30: Добавить type hints для возвращаемого значения

## Одобрено

- Правильное использование aiohttp
- Корректная структура async/await
- Хорошее логирование ошибок

## Решение

[ ] Одобрено  
[x] Требует исправлений
```

### status.json — общий статус
```json
{
  "project": "logo_bot",
  "updated_at": "2025-01-18T12:00:00",
  "current_phase": "implementation",
  "tasks_total": 10,
  "tasks_done": 3,
  "tasks_in_progress": 1,
  "tasks_blocked": 0,
  "agents_active": ["implementer"],
  "blockers": []
}
```

### Промпты для запуска агентов

**Implementer:**
```
Ты implementer. Прочитай CLAUDE.md.
Проверь .agent_output/tasks/ на задачи с "to": "implementer" и "status": "pending".
Возьми задачу с наивысшим приоритетом, выполни, обнови JSON.
```

**Reviewer:**
```
Ты reviewer. Прочитай CLAUDE.md.
Проверь .agent_output/tasks/ на задачи с "to": "reviewer" и "status": "pending".
Проведи ревью, создай .md файл в .agent_output/reviews/, обнови JSON.
```

**Tester:**
```
Ты tester. Прочитай CLAUDE.md.
Проверь .agent_output/tasks/ на задачи с "to": "tester" и "status": "pending".
Напиши тесты в .agent_output/tests/, обнови JSON.
```

**Debugger:**
```
Ты debugger. Прочитай CLAUDE.md.
Проверь .agent_output/tasks/ на задачи с "to": "debugger" и "status": "pending".
Проанализируй проблему, исправь минимально, обнови JSON.
```

## Технические детали

### Хранение секретов

Все секреты в файле `.env`:
```env
# Telegram Bot
TELEGRAM_TOKEN=your_telegram_bot_token_here

# Stability AI  
STABILITY_API_KEY=your_stability_api_key_here

# App Settings
LOG_LEVEL=INFO
DEFAULT_STYLE=minimal
DEFAULT_MODEL=core
ASPECT_RATIO=1:1
```

Загрузка в `config.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
STABILITY_API_KEY = os.getenv("STABILITY_API_KEY")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
DEFAULT_STYLE = os.getenv("DEFAULT_STYLE", "minimal")
```

### .gitignore
```
.env
__pycache__/
*.pyc
.venv/
logs/
.agent_output/
```

### Stability AI API

**Endpoint:**
```
POST https://api.stability.ai/v2beta/stable-image/generate/core
```

**Особенности:**
- Принимает `multipart/form-data`, не JSON
- Заголовок `Accept: image/*` обязателен
- Возвращает байты изображения, не URL
- Стоимость: $0.03-0.08 за изображение

**Доступные модели:**

| Endpoint | Стоимость | Когда использовать |
|----------|-----------|-------------------|
| `/generate/core` | ~$0.03 | По умолчанию, быстро |
| `/generate/sd3` | ~$0.035 | Лучшее качество логотипов |
| `/generate/ultra` | ~$0.08 | Максимальное качество |

### Обработка ошибок API

| HTTP код | Причина | Сообщение пользователю |
|----------|---------|------------------------|
| 400 | Невалидный промпт | "Попробуйте переформулировать описание" |
| 401 | Неверный API ключ | Логировать, не показывать |
| 402 | Закончились кредиты | "Сервис временно недоступен" |
| 403 | Контент заблокирован | "Запрос отклонён, измените описание" |
| 429 | Rate limit | "Подождите минуту" |
| 500+ | Ошибка сервера | "Попробуйте позже" |

## Flow генерации
```
Пользователь          Бот                    Stability AI
     |                  |                         |
     |--[описание]----->|                         |
     |                  |--"⏳ Генерирую..."      |
     |                  |                         |
     |                  |--[POST form-data]------>|
     |                  |                         |
     |                  |<--[image bytes]---------|
     |                  |                         |
     |<--[фото]---------|                         |
```

## Промпт-инжиниринг

### Базовый шаблон
```python
f"{user_prompt}, logo design, {style_suffix}, "
"professional quality, centered composition, "
"white or transparent background, scalable vector style"
```

### Стили
```python
STYLES = {
    "minimal": "minimalist, clean lines, simple geometric shapes, flat design",
    "vintage": "vintage, retro style, distressed texture, classic typography",
    "tech": "modern tech, gradient colors, geometric, futuristic",
    "hand_drawn": "hand drawn, sketch style, artistic, organic shapes",
    "corporate": "professional corporate, business style, clean, trustworthy"
}
```

### Negative prompt
```
blurry, low quality, pixelated, text errors, watermark, 
multiple logos, cluttered background, realistic photo, 
human faces, nsfw, offensive content
```

## Команды разработки
```bash
# Установка
pip install -r requirements.txt
cp .env.example .env
# Заполнить .env реальными значениями

# Создать папку для агентов
mkdir -p .agent_output/{tasks,code,reviews,tests}

# Запуск
python main.py

# Линтер
ruff check .
ruff format .

# Тест API отдельно
python -c "import asyncio; from generator import test_api; asyncio.run(test_api())"
```

## requirements.txt
```
python-telegram-bot>=20.7
aiohttp>=3.9.0
python-dotenv>=1.0.0
```

## TODO

- [ ] Структура проекта и .gitignore
- [ ] config.py с загрузкой .env
- [ ] generator.py — интеграция Stability AI
- [ ] styles.py — система стилей
- [ ] handlers.py — команды /start, /help, /styles
- [ ] handlers.py — обработка текстовых сообщений
- [ ] Полная обработка ошибок API
- [ ] Логирование в файл
- [ ] README для пользователей
- [ ] Деплой

## Заметки для агента

**Критичное:**
- Секреты только из `.env` — никогда не хардкодить
- Stability AI возвращает байты — отправлять через `reply_photo(photo=bytes)`
- Использовать aiohttp, не requests
- python-telegram-bot 20+ полностью асинхронный

**Рекомендации:**
- Тестировать генерацию отдельным скриптом до интеграции с ботом
- Логотипы лучше с aspect_ratio 1:1
- "transparent background" в промпте работает не всегда
- При 429 ошибке — retry через 10 секунд

**Порядок разработки:**
1. config.py + .env
2. generator.py + тест отдельно
3. styles.py
4. handlers.py + main.py
5. Тестирование полного flow
6. Деплой