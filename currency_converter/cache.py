"""Последний успешный ответ источника в JSON-файле."""

import json
import os
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .models import Rate, RateTable


def default_path():
    base = os.environ.get("LOCALAPPDATA") or Path.home()
    return Path(base) / "PsiCurrencyConverter" / "rates.json"


class Cache:
    def __init__(self, path=None):
        self.path = Path(path) if path else default_path()

    def save(self, table):
        """Записать таблицу; сбой диска не должен мешать работе."""
        data = {
            "date": table.date.isoformat(),
            "effective_from": table.effective_from.isoformat(),
            "fetched_at": table.fetched_at.isoformat(),
            "source": table.source,
            "rates": [[r.code, r.name, r.nominal, str(r.value)] for r in table.rates.values()],
        }
        temp = self.path.with_suffix(".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            os.replace(temp, self.path)
        except OSError:
            return False
        return True

    def load(self):
        """Вернуть сохранённую таблицу или None, если её нет или она повреждена."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            rates = {
                code: Rate(code, name, int(nominal), Decimal(value))
                for code, name, nominal, value in data["rates"]
            }
            if not rates or any(r.nominal <= 0 or not r.value > 0 for r in rates.values()):
                return None
            return RateTable(
                date.fromisoformat(data["date"]),
                date.fromisoformat(data["effective_from"]),
                datetime.fromisoformat(data["fetched_at"]),
                rates,
                data["source"],
                from_cache=True,
            )
        except (OSError, ValueError, KeyError, TypeError, InvalidOperation):
            return None
