"""Boundary validation: money, dates, codes, ranges, booleans."""

import pytest

from solarline import errors, validation


@pytest.mark.parametrize(
    "text,expected",
    [("0", 0), ("0.01", 1), ("10.00", 1000), ("-5.50", -550), ("1234567.89", 123456789)],
)
def test_money_parsing_exact(text: str, expected: int) -> None:
    assert validation.parse_cents("amount", text) == expected


@pytest.mark.parametrize("text", ["10.001", "abc", "1,000.00", "", "10.5.0", "--5"])
def test_money_refused(text: str) -> None:
    with pytest.raises(errors.InputError):
        validation.parse_cents("amount", text)


@pytest.mark.parametrize("text,expected", [("0", 0), ("-3", -3), ("100000", 100000)])
def test_int_parsing(text: str, expected: int) -> None:
    assert validation.parse_int("n", text) == expected


@pytest.mark.parametrize("text", ["1.5", "abc", "", "1e3", "  "])
def test_int_refused(text: str) -> None:
    with pytest.raises(errors.InputError):
        validation.parse_int("n", text)


def test_date_validation() -> None:
    assert validation.parse_date("d", "2027-02-28") == "2027-02-28"
    for bad in ("2027-02-30", "28-02-2027", "2027/02/28", ""):
        with pytest.raises(errors.InputError):
            validation.parse_date("d", bad)


def test_code_and_text_validation() -> None:
    assert validation.parse_code("id", "site-1_a") == "site-1_a"
    for bad in ("has space", "", "semi;colon", "quote'x"):
        with pytest.raises(errors.InputError):
            validation.parse_code("id", bad)
    assert validation.parse_text("name", "  Acme  ") == "Acme"
    with pytest.raises(errors.InputError):
        validation.parse_text("name", "   ")


def test_bool_validation() -> None:
    assert validation.parse_bool("flag", "true") is True
    assert validation.parse_bool("flag", "false") is False
    assert validation.parse_bool("flag", "yes") is True
    for bad in ("maybe", "2", ""):
        with pytest.raises(errors.InputError):
            validation.parse_bool("flag", bad)


def test_range_validation() -> None:
    assert validation.check_range("bp", 5000, 0, 10000) == 5000
    with pytest.raises(errors.InputError):
        validation.check_range("bp", 10001, 0, 10000)
    with pytest.raises(errors.InputError):
        validation.check_range("bp", -1, 0, 10000)


def test_bp_and_like_escape() -> None:
    assert validation.parse_bp("rate", "8500") == 8500
    with pytest.raises(errors.InputError):
        validation.parse_bp("rate", "10001")
    assert validation.escape_like("50%_\\") == "50\\%\\_\\\\"


def test_non_negative_and_positive() -> None:
    assert validation.require_non_negative("n", 0) == 0
    assert validation.require_positive("n", 1) == 1
    with pytest.raises(errors.InputError):
        validation.require_non_negative("n", -1)
    with pytest.raises(errors.InputError):
        validation.require_positive("n", 0)


def test_format_cents_integer_exact() -> None:
    assert validation.format_cents(0) == "0.00"
    assert validation.format_cents(1) == "0.01"
    assert validation.format_cents(1080000) == "10800.00"
    assert validation.format_cents(-550) == "-5.50"
    for cents in (0, 99, 100, 123456789):
        assert validation.parse_cents("amount", validation.format_cents(cents)) == cents


def test_require_bp_band() -> None:
    from solarline.validation import require_bp

    assert require_bp("loss_bp", 10000) == 10000
    assert require_bp("loss_bp", 0) == 0
    for bad in (-1, 10001):
        try:
            require_bp("loss_bp", bad)
        except Exception as error:
            assert getattr(error, "code", "") in ("negative_loss_bp", "bad_value")
        else:  # pragma: no cover
            raise AssertionError("out-of-band bp accepted")
