import re
from datetime import datetime
from decimal import Decimal

from .errors import InputError

# Пробелы допустимы только между группами по три цифры.
NUMBER = re.compile(r"^[+-]?(?:\d+|\d{1,3}(?: \d{3})+)(?:[.,]\d+)?$", re.ASCII)
MAX_AMOUNT = Decimal("1e12")


def parse_amount(text):
    cleaned = re.sub(r"[  ]", " ", text).strip()
    if not cleaned:
        raise InputError("Введите сумму.")
    if not NUMBER.match(cleaned):
        raise InputError("Сумма должна быть числом, например 100 или 99,50.")
    amount = Decimal(cleaned.replace(" ", "").replace(",", "."))
    if amount < 0:
        raise InputError("Сумма не может быть отрицательной.")
    if amount == 0:
        raise InputError("Сумма должна быть больше нуля.")
    if amount > MAX_AMOUNT:
        raise InputError("Сумма слишком большая.")
    return amount


def parse_date(text):
    cleaned = text.strip()
    if not cleaned:
        raise InputError("Введите дату.")
    try:
        return datetime.strptime(cleaned, "%d.%m.%Y").date()
    except ValueError:
        raise InputError("Дата должна быть в виде ДД.ММ.ГГГГ.") from None
