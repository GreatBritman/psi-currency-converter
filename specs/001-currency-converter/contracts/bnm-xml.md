# Contract: XML НБМ

`GET https://www.bnm.md/en/official_exchange_rates?get_xml=1&date=DD.MM.YYYY`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<ValCurs Date="01.12.2026" name="Official exchange rate">
  <Valute ID="47">
    <NumCode>978</NumCode>
    <CharCode>EUR</CharCode>
    <Nominal>1</Nominal>
    <Name>Euro</Name>
    <Value>20.1512</Value>
  </Valute>
</ValCurs>
```

| Ответ | Значение |
|---|---|
| 200, есть `Valute` | таблица курсов |
| 200, нет `Valute` | курса на дату нет |
| 404 | курса на дату нет |
| 200, не XML, другой корень, нет `Date` | некорректный ответ |
| 5xx, таймаут, нет соединения | источник недоступен |

Запись `Valute` без обязательных полей или с неположительным числом пропускается. Если
корректных записей нет, хотя `Valute` есть, ответ некорректный.
