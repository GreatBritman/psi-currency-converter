import http.client
import io
import urllib.error
from datetime import date

import pytest

from currency_converter.client import MAX_BYTES, TIMEOUT_SECONDS, fetch
from currency_converter.errors import BadResponse, NoRates, SourceUnavailable

DAY = date(2026, 12, 1)


def failing(error):
    def opener(*_args, **_kwargs):
        raise error

    return opener


def test_request(monkeypatch):
    seen = {}

    def opener(request, timeout):
        seen.update(url=request.full_url, timeout=timeout)
        return io.BytesIO(b"<x/>")

    assert fetch(DAY, opener) == b"<x/>"
    assert seen["url"].endswith("get_xml=1&date=01.12.2026")
    assert seen["timeout"] == TIMEOUT_SECONDS


def test_404_means_no_rates():
    with pytest.raises(NoRates):
        fetch(DAY, failing(urllib.error.HTTPError("u", 404, "nf", {}, None)))


@pytest.mark.parametrize("error", [
    urllib.error.HTTPError("u", 503, "down", {}, None),
    urllib.error.URLError("no network"), TimeoutError(), ConnectionResetError(),
    http.client.IncompleteRead(b"")])
def test_unavailable(error):
    with pytest.raises(SourceUnavailable):
        fetch(DAY, failing(error))


def test_huge_response():
    with pytest.raises(BadResponse):
        fetch(DAY, lambda *_a, **_k: io.BytesIO(b"x" * (MAX_BYTES + 1)))
