from datetime import date
from decimal import Decimal

import pytest

from currency_converter.errors import BadResponse, NoRates
from currency_converter.parser import parse

EUR = ("<Valute ID='47'><NumCode>978</NumCode><CharCode>EUR</CharCode>"
       "<Nominal>1</Nominal><Name>Euro</Name><Value>20.1512</Value></Valute>")
JPY = ("<Valute><CharCode>JPY</CharCode><Nominal>100</Nominal>"
       "<Name>Japanese Yen</Name><Value>11.5737</Value></Valute>")


def xml(*items, day="01.12.2026"):
    text = f'<?xml version="1.0" encoding="UTF-8"?><ValCurs Date="{day}">{"".join(items)}</ValCurs>'
    return text.encode()


def test_parses_date_and_rates():
    table = parse(xml(EUR, JPY))
    assert table.date == date(2026, 12, 1)
    assert list(table.rates) == ["EUR", "JPY"]
    assert table.rates["EUR"].value == Decimal("20.1512")
    assert table.rates["EUR"].name == "Euro"


def test_nominal_is_applied():
    assert parse(xml(JPY)).per_unit("JPY") == Decimal("0.115737")


@pytest.mark.parametrize("content", [b"", b"  \n", xml()])
def test_empty_response(content):
    with pytest.raises(NoRates):
        parse(content)


@pytest.mark.parametrize("content", [
    b"<html>",
    b"not xml",
    xml(EUR)[:60],
    b"<Other Date='01.12.2026'/>",
    xml(EUR, day="2026-12-01"),
    xml(EUR, day=""),
    b'<!DOCTYPE x [<!ENTITY a "b">]><ValCurs Date="01.12.2026"/>',
])
def test_bad_response(content):
    with pytest.raises(BadResponse):
        parse(content)


@pytest.mark.parametrize("old, new", [
    ("20.1512", "0"), ("20.1512", "-1"), ("20.1512", "abc"), ("20.1512", "NaN"),
    ("20.1512", ""), ("<Nominal>1", "<Nominal>0"), ("<Nominal>1", "<Nominal>x"),
    ("EUR", "EURO"), ("<Name>Euro</Name>", ""),
])
def test_broken_item_is_skipped(old, new):
    broken = EUR.replace(old, new)
    assert list(parse(xml(broken, JPY)).rates) == ["JPY"]
    with pytest.raises(BadResponse):
        parse(xml(broken))
