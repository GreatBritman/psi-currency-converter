"""Разбор XML НБМ (contracts/bnm-xml.md)."""

import re
import xml.etree.ElementTree as ET
from datetime import datetime
from decimal import Decimal, InvalidOperation

from .errors import BadResponse, NoRates
from .models import Rate, RateTable

CODE = re.compile(r"^[A-Z]{3}$")


def parse(content, fetched_at=None):
    """Превратить ответ источника (bytes) в RateTable."""
    if not content.strip():
        raise NoRates("Источник вернул пустой ответ.")
    if b"<!DOCTYPE" in content or b"<!ENTITY" in content:
        raise BadResponse("Ответ источника содержит недопустимые объявления.")
    try:
        root = ET.fromstring(content)
    except (ET.ParseError, ValueError, LookupError) as error:
        raise BadResponse("Ответ источника не является XML.") from error
    if root.tag != "ValCurs":
        raise BadResponse("Ответ источника имеет неизвестный формат.")
    try:
        day = datetime.strptime(root.get("Date", ""), "%d.%m.%Y").date()
    except ValueError as error:
        raise BadResponse("В ответе источника нет даты курса.") from error

    nodes = root.findall("Valute")
    if not nodes:
        raise NoRates(f"Курс на {day:%d.%m.%Y} не опубликован.")
    rates = {rate.code: rate for rate in map(_rate, nodes) if rate}
    if not rates:
        raise BadResponse("В ответе источника нет ни одного корректного курса.")
    return RateTable(day, day, fetched_at or datetime.now(), rates)


def _rate(node):
    code = (node.findtext("CharCode") or "").strip()
    name = (node.findtext("Name") or "").strip()
    try:
        nominal = int(node.findtext("Nominal") or "")
        value = Decimal((node.findtext("Value") or "").strip())
    except (ValueError, InvalidOperation):
        return None
    if not CODE.match(code) or not name or nominal <= 0:
        return None
    if not value.is_finite() or value <= 0:
        return None
    return Rate(code, name, nominal, value)
