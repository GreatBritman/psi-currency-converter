# Implementation Plan: Конвертер валют

**Branch**: `001-currency-converter` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-currency-converter/spec.md`

## Summary

Настольное приложение с одним окном. Курсы берутся из XML НБМ в фоновом потоке,
последний успешный ответ хранится в JSON, расчёт идёт в `Decimal`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: customtkinter 6.0.0

**Storage**: JSON-файл `%LOCALAPPDATA%\PsiCurrencyConverter\rates.json`

**Testing**: pytest

**Target Platform**: Windows 10/11

**Project Type**: desktop-app

**Performance Goals**: окно отвечает во время загрузки; таймаут запроса 10 с

**Constraints**: работа без сети по кэшу; тесты без сети

**Scale/Scope**: одно окно, около 40 валют

## Constitution Check

| Принцип | Как соблюдён |
|---|---|
| I. Спецификация раньше кода | реализация в отдельной ветке после спецификаций |
| II. Честность данных | `RateTable` хранит три даты и признак кэша, окно показывает их |
| III. Отказ без падения | все ошибки источника — потомки `SourceError` |
| IV. Логика отдельно от окна | GUI только в `app.py` |
| V. Точная арифметика | `Decimal` от разбора до вывода |
| VI. Простота | одна внешняя зависимость |

Нарушений нет.

## Project Structure

### Documentation (this feature)

```text
specs/001-currency-converter/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/bnm-xml.md
├── tasks.md
└── analysis.md
```

### Source Code (repository root)

```text
currency_converter/
├── __init__.py
├── __main__.py      # запуск
├── errors.py        # исключения с текстом для пользователя
├── models.py        # Rate, RateTable
├── parser.py        # XML НБМ -> RateTable
├── client.py        # HTTP-запрос
├── cache.py         # последний успешный ответ
├── service.py       # поиск курса на дату, перенос, кэш
├── conversion.py    # расчёт и форматирование
├── validation.py    # сумма и дата
└── app.py           # окно
tests/
├── test_parser.py
├── test_conversion.py
├── test_validation.py
├── test_cache.py
├── test_service.py
└── test_client.py
```

**Structure Decision**: один пакет без слоёв `models/services`, так как модулей мало.

## Complexity Tracking

Нарушений конституции нет.
