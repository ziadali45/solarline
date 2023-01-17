"""Boundary parsing: exact money, dates, codes and refusals."""

import pytest

from solarline.errors import InputError
from solarline.validation import (
    escape_like,
    parse_bool,
    parse_bp,
    parse_cents,
    parse_code,
    parse_date,
    parse_int,
    parse_text,
)


def test_cents_exact_conversion() -> None:
    assert parse_cents("price", "1234.56") == 123456
    assert parse_cents("price", "0.01") == 1
    assert parse_cents("price", "-5") == -500
    assert parse_cents("price", "10.5") == 1050


def test_fractional_cents_refused_not_rounded() -> None:
    with pytest.raises(InputError) as caught:
        parse_cents("price", "1.005")
    assert caught.value.code == "bad_value"
    assert caught.value.exit_code == 2


def test_cents_garbage_refused() -> None:
    with pytest.raises(InputError):
        parse_cents("price", "lots")


def test_int_refuses_decimal_and_text() -> None:
    assert parse_int("watts", " 550 ") == 550
    for raw in ("5.5", "five", ""):
        with pytest.raises(InputError):
            parse_int("watts", raw)


def test_bp_bounds() -> None:
    assert parse_bp("rate", "0") == 0
    assert parse_bp("rate", "10000") == 10000
    for raw in ("-1", "10001"):
        with pytest.raises(InputError):
            parse_bp("rate", raw)


def test_date_must_be_real() -> None:
    assert parse_date("due", "2026-02-28") == "2026-02-28"
    with pytest.raises(InputError) as caught:
        parse_date("due", "2026-02-30")
    assert caught.value.code == "bad_date"


def test_code_shape() -> None:
    assert parse_code("id", "SITE-01_a") == "SITE-01_a"
    for raw in ("has space", "", "-leading", "x" * 65):
        with pytest.raises(InputError):
            parse_code("id", raw)


def test_text_blank_refused_and_trimmed() -> None:
    assert parse_text("name", "  Acme  ") == "Acme"
    with pytest.raises(InputError):
        parse_text("name", "   ")


def test_bool_spellings() -> None:
    assert parse_bool("flag", "YES") is True
    assert parse_bool("flag", "0") is False
    with pytest.raises(InputError):
        parse_bool("flag", "maybe")


def test_escape_like_neutralises_wildcards() -> None:
    assert escape_like("50%_\\") == "50\\%\\_\\\\"
