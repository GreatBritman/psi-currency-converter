"""HTTP-запрос к НБМ."""

import http.client
import urllib.error
import urllib.request

from .errors import BadResponse, NoRates, SourceUnavailable

URL = "https://www.bnm.md/en/official_exchange_rates?get_xml=1&date={:%d.%m.%Y}"
TIMEOUT_SECONDS = 10
MAX_BYTES = 1_000_000


def fetch(day, opener=urllib.request.urlopen):
    """Вернуть тело ответа на дату."""
    request = urllib.request.Request(URL.format(day), headers={"User-Agent": "Mozilla/5.0"})
    try:
        with opener(request, timeout=TIMEOUT_SECONDS) as response:
            content = response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise NoRates(f"Курс на {day:%d.%m.%Y} не опубликован.") from error
        raise SourceUnavailable(f"Сервер НБМ ответил ошибкой {error.code}.") from error
    except (OSError, http.client.HTTPException) as error:
        raise SourceUnavailable(
            "Нет связи с сервером НБМ. Проверьте подключение к интернету.") from error
    if len(content) > MAX_BYTES:
        raise BadResponse("Ответ источника слишком большой.")
    return content
