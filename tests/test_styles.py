"""
Тесты для модуля styles.py.

Покрывает:
- get_style()
- get_style_suffix()
- list_styles()
- format_styles_list()
- is_valid_style()
"""

import pytest

from styles import (
    DEFAULT_STYLE_NAME,
    STYLES,
    Style,
    format_styles_list,
    get_style,
    get_style_suffix,
    is_valid_style,
    list_styles,
)


class TestGetStyle:
    """Тесты для get_style()."""

    def test_get_existing_style(self):
        """Возвращает существующий стиль."""
        style = get_style("minimal")
        assert isinstance(style, Style)
        assert style.name == "minimal"

    def test_get_style_case_insensitive(self):
        """Имя стиля не зависит от регистра."""
        style_lower = get_style("minimal")
        style_upper = get_style("MINIMAL")
        style_mixed = get_style("Minimal")

        assert style_lower == style_upper == style_mixed

    def test_get_nonexistent_style_raises_keyerror(self):
        """KeyError при несуществующем стиле."""
        with pytest.raises(KeyError):
            get_style("nonexistent")

    @pytest.mark.parametrize("style_name", ["minimal", "vintage", "tech", "hand_drawn", "corporate"])
    def test_all_documented_styles_exist(self, style_name):
        """Все задокументированные стили доступны."""
        style = get_style(style_name)
        assert style.name == style_name


class TestGetStyleSuffix:
    """Тесты для get_style_suffix()."""

    def test_get_existing_style_suffix(self):
        """Возвращает суффикс существующего стиля."""
        suffix = get_style_suffix("minimal")
        assert "minimalist" in suffix
        assert "clean lines" in suffix

    def test_get_style_suffix_case_insensitive(self):
        """Имя стиля не зависит от регистра."""
        suffix_lower = get_style_suffix("tech")
        suffix_upper = get_style_suffix("TECH")

        assert suffix_lower == suffix_upper

    def test_nonexistent_style_returns_default(self):
        """Несуществующий стиль возвращает дефолтный суффикс."""
        default_suffix = get_style_suffix(DEFAULT_STYLE_NAME)
        unknown_suffix = get_style_suffix("unknown_style")

        assert unknown_suffix == default_suffix

    def test_suffix_is_nonempty_string(self):
        """Суффикс - непустая строка."""
        for style_name in STYLES:
            suffix = get_style_suffix(style_name)
            assert isinstance(suffix, str)
            assert len(suffix) > 0


class TestListStyles:
    """Тесты для list_styles()."""

    def test_returns_list_of_styles(self):
        """Возвращает список объектов Style."""
        styles = list_styles()
        assert isinstance(styles, list)
        assert all(isinstance(s, Style) for s in styles)

    def test_contains_all_styles(self):
        """Содержит все стили из STYLES."""
        styles = list_styles()
        style_names = {s.name for s in styles}

        assert style_names == set(STYLES.keys())

    def test_at_least_five_styles(self):
        """Минимум 5 стилей (согласно документации)."""
        styles = list_styles()
        assert len(styles) >= 5


class TestFormatStylesList:
    """Тесты для format_styles_list()."""

    def test_returns_string(self):
        """Возвращает строку."""
        result = format_styles_list()
        assert isinstance(result, str)

    def test_contains_header(self):
        """Содержит заголовок."""
        result = format_styles_list()
        assert "Доступные стили" in result

    def test_contains_all_style_names(self):
        """Содержит имена всех стилей."""
        result = format_styles_list()

        for style_name in STYLES:
            assert f"/style {style_name}" in result

    def test_contains_display_names(self):
        """Содержит display_name для стилей."""
        result = format_styles_list()

        for style in STYLES.values():
            assert style.display_name in result

    def test_contains_descriptions(self):
        """Содержит описания стилей."""
        result = format_styles_list()

        for style in STYLES.values():
            assert style.description in result


class TestIsValidStyle:
    """Тесты для is_valid_style()."""

    def test_valid_style_returns_true(self):
        """True для существующего стиля."""
        assert is_valid_style("minimal") is True

    def test_invalid_style_returns_false(self):
        """False для несуществующего стиля."""
        assert is_valid_style("nonexistent") is False

    def test_case_insensitive(self):
        """Не зависит от регистра."""
        assert is_valid_style("MINIMAL") is True
        assert is_valid_style("Minimal") is True
        assert is_valid_style("minimal") is True

    def test_empty_string_returns_false(self):
        """False для пустой строки."""
        assert is_valid_style("") is False

    @pytest.mark.parametrize("style_name", ["minimal", "vintage", "tech", "hand_drawn", "corporate"])
    def test_all_documented_styles_valid(self, style_name):
        """Все задокументированные стили валидны."""
        assert is_valid_style(style_name) is True


class TestStyleStructure:
    """Тесты структуры Style и STYLES."""

    def test_style_has_required_fields(self):
        """Style имеет все обязательные поля."""
        for style in STYLES.values():
            assert hasattr(style, "name")
            assert hasattr(style, "display_name")
            assert hasattr(style, "suffix")
            assert hasattr(style, "description")

    def test_style_fields_are_nonempty(self):
        """Все поля Style непустые."""
        for style in STYLES.values():
            assert style.name
            assert style.display_name
            assert style.suffix
            assert style.description

    def test_default_style_exists(self):
        """Дефолтный стиль существует."""
        assert DEFAULT_STYLE_NAME in STYLES
