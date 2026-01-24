"""
Тесты для модуля utils.py.

Покрывает:
- truncate_text()
- sanitize_prompt()
- format_error_message()
- log_user_action()
"""

import logging

import pytest

from utils import (
    format_error_message,
    log_user_action,
    sanitize_prompt,
    truncate_text,
)


class TestTruncateText:
    """Тесты для truncate_text()."""

    def test_short_text_unchanged(self):
        """Короткий текст не обрезается."""
        text = "Hello"
        result = truncate_text(text, max_length=10)
        assert result == "Hello"

    def test_exact_length_unchanged(self):
        """Текст точно по длине не обрезается."""
        text = "1234567890"
        result = truncate_text(text, max_length=10)
        assert result == "1234567890"

    def test_long_text_truncated_with_ellipsis(self):
        """Длинный текст обрезается с многоточием."""
        text = "This is a very long text"
        result = truncate_text(text, max_length=10)
        assert result == "This is..."
        assert len(result) == 10

    def test_default_max_length_is_100(self):
        """По умолчанию max_length = 100."""
        text = "a" * 150
        result = truncate_text(text)
        assert len(result) == 100
        assert result.endswith("...")

    def test_empty_text(self):
        """Пустой текст остаётся пустым."""
        result = truncate_text("", max_length=10)
        assert result == ""

    def test_unicode_text(self):
        """Работает с unicode символами."""
        text = "Привет мир, это тест"
        result = truncate_text(text, max_length=10)
        assert result == "Привет ..."
        assert len(result) == 10


class TestSanitizePrompt:
    """Тесты для sanitize_prompt()."""

    def test_removes_extra_spaces(self):
        """Удаляет лишние пробелы."""
        text = "hello    world"
        result = sanitize_prompt(text)
        assert result == "hello world"

    def test_removes_leading_trailing_spaces(self):
        """Удаляет пробелы в начале и конце."""
        text = "   hello world   "
        result = sanitize_prompt(text)
        assert result == "hello world"

    def test_removes_newlines(self):
        """Заменяет переносы строк на пробелы."""
        text = "hello\nworld\n\ntest"
        result = sanitize_prompt(text)
        assert result == "hello world test"

    def test_removes_tabs(self):
        """Заменяет табы на пробелы."""
        text = "hello\tworld"
        result = sanitize_prompt(text)
        assert result == "hello world"

    def test_truncates_to_500_chars(self):
        """Обрезает текст до 500 символов."""
        text = "a" * 600
        result = sanitize_prompt(text)
        assert len(result) == 500

    def test_exactly_500_chars_unchanged(self):
        """Текст ровно 500 символов не обрезается."""
        text = "a" * 500
        result = sanitize_prompt(text)
        assert len(result) == 500

    def test_empty_input(self):
        """Пустой ввод возвращает пустую строку."""
        result = sanitize_prompt("")
        assert result == ""

    def test_only_spaces(self):
        """Только пробелы возвращают пустую строку."""
        result = sanitize_prompt("     ")
        assert result == ""


class TestFormatErrorMessage:
    """Тесты для format_error_message()."""

    def test_error_type_only(self):
        """Сообщение только с типом ошибки."""
        result = format_error_message("NetworkError")
        assert result == "Произошла ошибка: NetworkError"

    def test_error_with_details(self):
        """Сообщение с деталями."""
        result = format_error_message("NetworkError", "Connection refused")
        assert result == "Произошла ошибка: NetworkError\nConnection refused"

    def test_empty_details_ignored(self):
        """Пустые детали игнорируются (None)."""
        result = format_error_message("Error", None)
        assert result == "Произошла ошибка: Error"

    def test_unicode_error_type(self):
        """Работает с unicode в типе ошибки."""
        result = format_error_message("Ошибка сети")
        assert result == "Произошла ошибка: Ошибка сети"


class TestLogUserAction:
    """Тесты для log_user_action()."""

    def test_logs_action(self, caplog):
        """Логирует действие пользователя."""
        with caplog.at_level(logging.INFO):
            log_user_action(123, "test_action")

        assert "User action: test_action" in caplog.text

    def test_logs_action_with_details(self, caplog):
        """Логирует действие с деталями."""
        with caplog.at_level(logging.INFO):
            log_user_action(123, "generate", {"prompt": "test"})

        assert "User action: generate" in caplog.text

    def test_handles_none_details(self, caplog):
        """Работает с None в деталях."""
        with caplog.at_level(logging.INFO):
            log_user_action(123, "action", None)

        assert "User action: action" in caplog.text

    def test_handles_empty_details(self, caplog):
        """Работает с пустым словарём деталей."""
        with caplog.at_level(logging.INFO):
            log_user_action(123, "action", {})

        assert "User action: action" in caplog.text
