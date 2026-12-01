from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from currency_converter.cache import Cache
from currency_converter.errors import BadResponse, NoRates, SourceUnavailable
from currency_converter.models import Rate
from currency_converter.service import MAX_LOOKBACK_DAYS, RateService

FRIDAY = date(2026, 11, 27)
SUNDAY = date(2026, 11, 29)


class FakeSource:
    """values: {дата: курс евро}; даты вне словаря не опубликованы."""

    def __init__(self, template, values):
        self.template = template
        self.values = values
        self.error = None
        self.calls = []

    def fetch(self, day):
        self.calls.append(day)
        if self.error:
            raise self.error
        if day not in self.values:
            raise NoRates("нет")
        return day

    def parse(self, day):
        rate = Rate("EUR", "Euro", 1, Decimal(self.values[day]))
        return replace(self.template, date=day, effective_from=day, rates={"EUR": rate})


@pytest.fixture
def source(table):
    return FakeSource(table, {
        date(2026, 11, 26): "20.1", FRIDAY: "20.2",
        date(2026, 11, 28): "20.2", SUNDAY: "20.2", date(2026, 11, 30): "20.3"})


@pytest.fixture
def service(tmp_path, source):
    return RateService(Cache(tmp_path / "rates.json"), source.fetch, source.parse)


def test_working_day(service):
    table = service.load(date(2026, 11, 30))
    assert table.date == table.effective_from == date(2026, 11, 30)


def test_weekend_rate_is_traced_to_friday(service):
    table = service.load(SUNDAY)
    assert table.date == SUNDAY
    assert table.effective_from == FRIDAY


def test_future_date_takes_last_available(service):
    table = service.load(date(2026, 12, 5))
    assert table.date == date(2026, 11, 30)


def test_lookback_is_limited(service, source):
    with pytest.raises(NoRates):
        service.load(date(2026, 11, 30) + timedelta(days=MAX_LOOKBACK_DAYS + 1))
    assert len(source.calls) == MAX_LOOKBACK_DAYS + 1


def test_lookback_limit_is_inclusive(service):
    day = date(2026, 11, 30) + timedelta(days=MAX_LOOKBACK_DAYS)
    assert service.load(day).date == date(2026, 11, 30)


def test_success_is_cached(service):
    table = service.load(SUNDAY)
    assert service.cached() == replace(table, from_cache=True)


@pytest.mark.parametrize("error", [SourceUnavailable("нет сети"), BadResponse("мусор"),
                                   NoRates("нет")])
def test_failure_keeps_cache(service, source, error):
    service.load(SUNDAY)
    before = service.cached()
    source.error = error
    with pytest.raises(type(error)):
        service.load(date(2026, 11, 30))
    assert service.cached() == before


def test_no_network_is_not_retried_on_other_dates(service, source):
    source.error = SourceUnavailable("нет сети")
    with pytest.raises(SourceUnavailable):
        service.load(SUNDAY)
    assert source.calls == [SUNDAY]


def test_first_possible_date_does_not_overflow(service):
    with pytest.raises(NoRates):
        service.load(date(1, 1, 3))


def test_no_cache(service):
    assert service.cached() is None
