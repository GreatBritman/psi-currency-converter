"""Ошибки, текст которых можно показать пользователю."""


class SourceError(Exception):
    """Базовая ошибка получения курса."""


class SourceUnavailable(SourceError):
    """Нет сети, таймаут или сбой сервера."""


class BadResponse(SourceError):
    """Ответ получен, но разобрать его нельзя."""


class NoRates(SourceError):
    """Источник ответил, что курса на дату нет."""


class InputError(ValueError):
    """Пользователь ввёл недопустимое значение."""


class UnknownCurrency(ValueError):
    """Валюты нет в таблице на выбранную дату."""
