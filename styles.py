"""
Пресеты стилей и промпт-инжиниринг.

Отвечает за формирование промптов.
Не выполняет I/O операции.
"""

from typing import NamedTuple


class Style(NamedTuple):
    """Описание стиля логотипа."""

    name: str
    display_name: str
    suffix: str
    description: str


# Доступные стили логотипов
STYLES: dict[str, Style] = {
    "minimal": Style(
        name="minimal",
        display_name="Минимализм",
        suffix="minimalist, clean lines, simple geometric shapes, flat design",
        description="Чистые линии, простые формы",
    ),
    "vintage": Style(
        name="vintage",
        display_name="Винтаж",
        suffix="vintage, retro style, distressed texture, classic typography",
        description="Ретро-стиль, классика",
    ),
    "tech": Style(
        name="tech",
        display_name="Тех",
        suffix="modern tech, gradient colors, geometric, futuristic",
        description="Современный, футуристичный",
    ),
    "hand_drawn": Style(
        name="hand_drawn",
        display_name="Рисованный",
        suffix="hand drawn, sketch style, artistic, organic shapes",
        description="Как нарисованный от руки",
    ),
    "corporate": Style(
        name="corporate",
        display_name="Корпоративный",
        suffix="professional corporate, business style, clean, trustworthy",
        description="Деловой, профессиональный",
    ),
}

# Стиль по умолчанию
DEFAULT_STYLE_NAME = "minimal"


def get_style(name: str) -> Style:
    """
    Возвращает стиль по имени.

    Args:
        name: Имя стиля (minimal, vintage, tech, hand_drawn, corporate)

    Returns:
        Style: Объект стиля

    Raises:
        KeyError: Если стиль не найден
    """
    return STYLES[name.lower()]


def get_style_suffix(name: str) -> str:
    """
    Возвращает суффикс промпта для стиля.

    Args:
        name: Имя стиля

    Returns:
        str: Суффикс для добавления в промпт
    """
    try:
        return STYLES[name.lower()].suffix
    except KeyError:
        return STYLES[DEFAULT_STYLE_NAME].suffix


def list_styles() -> list[Style]:
    """Возвращает список всех доступных стилей."""
    return list(STYLES.values())


def format_styles_list() -> str:
    """
    Форматирует список стилей для отображения пользователю.

    Returns:
        str: Отформатированный список стилей
    """
    lines = ["Доступные стили:\n"]

    for style in STYLES.values():
        lines.append(f"• /style {style.name} — {style.display_name}")
        lines.append(f"  {style.description}\n")

    return "\n".join(lines)


def is_valid_style(name: str) -> bool:
    """Проверяет, существует ли стиль с указанным именем."""
    return name.lower() in STYLES
