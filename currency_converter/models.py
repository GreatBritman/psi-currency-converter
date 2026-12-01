from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from .errors import UnknownCurrency

BASE_CURRENCY = "MDL"
BASE_NAME = "Молдавский Лей"
SOURCE_NAME = "Национальный банк Молдовы"


@dataclass(frozen=True)
class Rate:
    code: str
    name: str
    nominal: int
    value: Decimal

    @property
    def per_unit(self):
        return self.value / self.nominal


@dataclass(frozen=True)
class RateTable:
    date: date
    effective_from: date
    fetched_at: datetime
    rates: dict
    source: str = SOURCE_NAME
    from_cache: bool = False

    @property
    def currencies(self):
        return [BASE_CURRENCY, *self.rates]

    def per_unit(self, code):
        """Цена единицы валюты в леях."""
        if code == BASE_CURRENCY:
            return Decimal(1)
        try:
            return self.rates[code].per_unit
        except KeyError:
            raise UnknownCurrency(
                f"Валюты {code} нет в курсах на {self.date:%d.%m.%Y}.") from None
