from datetime import date, datetime
from decimal import Decimal

import pytest

from currency_converter.models import Rate, RateTable


@pytest.fixture
def table():
    rates = [
        Rate("EUR", "Euro", 1, Decimal("20.1512")),
        Rate("USD", "US Dollar", 1, Decimal("18.4755")),
        Rate("JPY", "Japanese Yen", 100, Decimal("11.5737")),
    ]
    day = date(2026, 12, 1)
    return RateTable(day, day, datetime(2026, 12, 1, 12), {r.code: r for r in rates})
