# Tasks: Конвертер валют

**Input**: Design documents from `/specs/001-currency-converter/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: обязательны по заданию, выполняются в отдельной ветке (фаза 7).

## Phase 1: Setup

- [x] T001 Создать пакет `currency_converter/`, `requirements.txt`, `pytest.ini`, `README.md`

## Phase 2: Foundational

- [x] T002 [P] Исключения в `currency_converter/errors.py`
- [x] T003 [P] `Rate` и `RateTable` в `currency_converter/models.py`
- [x] T004 Разбор XML по контракту в `currency_converter/parser.py` (T002, T003)
- [x] T005 HTTP-запрос с таймаутом и пределом размера в `currency_converter/client.py` (T002)

## Phase 3: User Story 1 - Пересчёт суммы (P1) 🎯 MVP

- [x] T006 [P] [US1] Расчёт и форматирование в `currency_converter/conversion.py`
- [x] T007 [US1] Загрузка таблицы на дату в `currency_converter/service.py` (T004, T005)
- [x] T008 [US1] Окно с полями, кнопкой, результатом и датой в `currency_converter/app.py`
- [x] T009 [US1] Запуск в `currency_converter/__main__.py`

## Phase 4: User Story 4 - Проверка ввода (P2)

- [x] T010 [P] [US4] Проверка суммы и даты в `currency_converter/validation.py`
- [x] T011 [US4] Вывод ошибок ввода в `currency_converter/app.py`

## Phase 5: User Story 2 - Работа без сети (P2)

- [x] T012 [P] [US2] Кэш с атомарной записью в `currency_converter/cache.py`
- [x] T013 [US2] Сохранение успешного ответа в `currency_converter/service.py`
- [x] T014 [US2] Сообщение, кнопки «Использовать курс от …» и «Повторить» в `currency_converter/app.py`

## Phase 6: User Story 3 - Дата без публикации (P3)

- [x] T015 [US3] Поиск назад до 10 дней и дата начала действия в `currency_converter/service.py`
- [x] T016 [US3] Пояснение о перенесённом курсе в `currency_converter/app.py`

## Phase 7: Тесты (отдельная ветка)

- [x] T017 [P] Разбор ответа, пустой и некорректный ответ в `tests/test_parser.py`
- [x] T018 [P] Расчёт в обе стороны, номинал, одинаковые валюты в `tests/test_conversion.py`
- [x] T019 [P] Проверка ввода в `tests/test_validation.py`
- [x] T020 [P] Кэш после перезапуска и повреждённый кэш в `tests/test_cache.py`
- [x] T021 [P] Выходные, будущая дата, нет сети в `tests/test_service.py`
- [x] T022 [P] Коды ответа и сетевые ошибки в `tests/test_client.py`

## Phase 8: Polish

- [x] T023 Пройти `quickstart.md` вручную
- [x] T024 Заполнить `REPORT.md`

## Dependencies & Execution Order

Фазы 1–2 блокируют остальные. Фазы 4–6 зависят от фазы 3. Фаза 7 начинается после
фазы 6, фаза 8 последняя. Задачи `[P]` одной фазы независимы.

## Implementation Strategy

Сначала MVP (фазы 1–3), затем проверка ввода, работа без сети и даты без публикации.
Коммит после каждой логической группы задач.
