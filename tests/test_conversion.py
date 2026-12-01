from decimal import Decimal

import pytest

from currency_converter.conversion import convert, format_amount, format_rate
from currency_converter.errors import UnknownCurrency


def test_to_leu_and_back(table):
    leu = convert(Decimal(100), "EUR", "MDL", table)
    assert leu == Decimal("2015.12")
    assert convert(leu, "MDL", "EUR", table) == Decimal(100)


def test_cross_rate_goes_through_leu(table):
    value = convert(Decimal(100), "EUR", "USD", table)
    assert value == Decimal(100) * Decimal("20.1512") / Decimal("18.4755")


@pytest.mark.parametrize("source, target", [
    ("EUR", "USD"), ("USD", "JPY"), ("JPY", "EUR"), ("MDL", "JPY")])
def test_reverse_returns_original(table, source, target):
    there = convert(Decimal("123.45"), source, target, table)
    back = convert(there, target, source, table)
    assert abs(back - Decimal("123.45")) < Decimal("0.01")


def test_nominal(table):
    assert convert(Decimal(1000), "JPY", "MDL", table) == Decimal("115.737")


@pytest.mark.parametrize("code", ["EUR", "MDL", "JPY"])
def test_same_currency(table, code):
    assert convert(Decimal("10.5"), code, code, table) == Decimal("10.5")


def test_unknown_currency(table):
    with pytest.raises(UnknownCurrency, match="XXX"):
        convert(Decimal(1), "XXX", "MDL", table)


@pytest.mark.parametrize("value, text", [
    ("2015.12", "2 015.12"), ("0.005", "0.005"), ("0.00012345678", "0.0001235"),
    ("1234567.895", "1 234 567.90"), ("0", "0.00"), ("100", "100.00")])
def test_format_amount(value, text):
    assert format_amount(Decimal(value)) == text


@pytest.mark.parametrize("value, text", [("1", "1"), ("100", "100"), ("0.0496248", "0.0496248"),
                                         ("20.1512", "20.1512")])
def test_format_rate(value, text):
    assert format_rate(Decimal(value)) == text
