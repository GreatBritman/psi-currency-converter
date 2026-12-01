# Конвертер валют

Лабораторная работа №3 по PSI (семинары), Британ Д., гр. TI-235.

Настольное приложение по официальному курсу Национального банка Молдовы. Собрано по
спецификациям GitHub Spec Kit (`specs/001-currency-converter`), отчёт о работе —
[REPORT.md](REPORT.md).

## Установка и запуск

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m currency_converter
```

Последний успешный ответ хранится в `%LOCALAPPDATA%\PsiCurrencyConverter\rates.json`.

## Тесты

```powershell
.venv\Scripts\python -m pytest
```
