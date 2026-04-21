"""Tests for the log parser. Run: pytest tests/ -v"""
from analyzer.parser import parse_line


def test_parse_valid_line():
    line = "[2024-01-15 14:23:01] ERROR /api/v1/customers 500 1243ms"
    entry = parse_line(line)
    assert entry is not None
    assert entry.level == "ERROR"
    assert entry.endpoint == "/api/v1/customers"
    assert entry.status_code == 500
    assert entry.response_time_ms == 1243


def test_parse_info_line():
    line = "[2024-01-15 08:00:12] INFO /api/v1/invoices 200 45ms"
    entry = parse_line(line)
    assert entry is not None
    assert entry.level == "INFO"
    assert entry.status_code == 200


def test_parse_invalid_line():
    assert parse_line("This is just some random text") is None


def test_parse_empty_line():
    assert parse_line("") is None
    assert parse_line("   ") is None
