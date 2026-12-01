from dataclasses import replace

import pytest

from currency_converter.cache import Cache


def test_survives_restart(tmp_path, table):
    path = tmp_path / "sub" / "rates.json"
    assert Cache(path).save(table)
    assert Cache(path).load() == replace(table, from_cache=True)


def test_missing_file(tmp_path):
    assert Cache(tmp_path / "no.json").load() is None


@pytest.mark.parametrize("text", [
    "", "{", "[]", "null", '{"date": "2026-12-01"}',
    '{"date":"x","effective_from":"x","fetched_at":"x","source":"s","rates":[]}',
    '{"date":"2026-12-01","effective_from":"2026-12-01","fetched_at":"2026-12-01T10:00:00",'
    '"source":"s","rates":[["EUR","Euro",0,"1"]]}',
    '{"date":"2026-12-01","effective_from":"2026-12-01","fetched_at":"2026-12-01T10:00:00",'
    '"source":"s","rates":[["EUR","Euro",1,"NaN"]]}',
])
def test_damaged_file_is_ignored(tmp_path, text):
    path = tmp_path / "rates.json"
    path.write_text(text, encoding="utf-8")
    assert Cache(path).load() is None


def test_not_utf8(tmp_path):
    path = tmp_path / "rates.json"
    path.write_bytes(b"\xff\xfe\x00")
    assert Cache(path).load() is None


def test_write_failure_is_not_fatal(tmp_path, table):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    assert Cache(blocker / "rates.json").save(table) is False
