from datetime import date
from decimal import Decimal

import pytest

from currency_converter.errors import InputError
from currency_converter.validation import parse_amount, parse_date


@pytest.mark.parametrize("text, value", [
    ("100", "100"), (" 1 234,56 ", "1234.56"), ("1234.56", "1234.56"),
    ("1 000", "1000"), ("0.01", "0.01"), ("+5", "5")])
def test_valid_amount(text, value):
    assert parse_amount(text) == Decimal(value)


@pytest.mark.parametrize("text, reason", [
    ("", "Введите"), ("   ", "Введите"), ("-5", "отрицательной"), ("0", "больше нуля"),
    ("0,00", "больше нуля"), ("-0", "больше нуля"), ("abc", "числом"), ("12a", "числом"),
    ("1e5", "числом"), ("1 2", "числом"), ("12 34", "числом"), ("NaN", "числом"), ("1,2,3", "числом"), (".", "числом"),
    ("٣", "числом"), ("9999999999999", "слишком")])
def test_invalid_amount(text, reason):
    with pytest.raises(InputError, match=reason):
        parse_amount(text)


def test_valid_date():
    assert parse_date(" 01.12.2026 ") == date(2026, 12, 1)


@pytest.mark.parametrize("text", ["", "31.02.2026", "2026-12-01", "abc"])
def test_invalid_date(text):
    with pytest.raises(InputError):
        parse_date(text)
