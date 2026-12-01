"""Поиск курса на дату."""

from dataclasses import replace
from datetime import timedelta

from . import client, parser
from .errors import NoRates, SourceError

MAX_LOOKBACK_DAYS = 10


class RateService:
    def __init__(self, cache, fetch=client.fetch, parse=parser.parse):
        self.cache = cache
        self._fetch = fetch
        self._parse = parse

    def load(self, day):
        """Курс на дату или последний доступный за 10 дней до неё."""
        table = self._nearest(day)
        table = replace(table, effective_from=self._effective_from(table))
        self.cache.save(table)
        return table

    def cached(self):
        return self.cache.load()

    def _get(self, day):
        return self._parse(self._fetch(day))

    def _nearest(self, day):
        for back in range(MAX_LOOKBACK_DAYS + 1):
            try:
                return self._get(day - timedelta(days=back))
            except NoRates:
                continue
            except OverflowError:  # раньше 01.01.0001 дат нет
                break
        raise NoRates(
            f"На {day:%d.%m.%Y} и {MAX_LOOKBACK_DAYS} дней до этой даты курса нет.")

    def _effective_from(self, table):
        """С какого дня таблица не менялась (выходные и праздники)."""
        start = table.date
        for _ in range(MAX_LOOKBACK_DAYS):
            try:
                previous = self._get(start - timedelta(days=1))
            except SourceError:
                break
            if previous.rates != table.rates:
                break
            start -= timedelta(days=1)
        return start
