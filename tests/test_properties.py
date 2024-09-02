"""Seeded property checks over parsers and exact arithmetic."""

import random

import pytest

from solarline import errors
from solarline.battery_math import usable_wh
from solarline.finance_math import quote_total_cents
from solarline.validation import parse_bp, parse_cents, parse_date
from solarline.yield_math import annual_yield_wh, apply_loss_bp

RNG = random.Random(20261226)


def test_cents_round_trip_property() -> None:
    for _ in range(300):
        cents = RNG.randint(-10_000_000, 10_000_000)
        text = f"{cents / 100:.2f}"
        assert parse_cents("amount", text) == cents


def test_fractional_cents_always_refused() -> None:
    for _ in range(100):
        whole = RNG.randint(0, 1000)
        thousandth = RNG.choice([1, 3, 7, 9])
        with pytest.raises(errors.InputError):
            parse_cents("amount", f"{whole}.00{thousandth}")


def test_bp_bounds_property() -> None:
    for _ in range(200):
        value = RNG.randint(0, 10000)
        assert parse_bp("rate", str(value)) == value
    for value in (-1, 10001, 99999):
        with pytest.raises(errors.InputError):
            parse_bp("rate", str(value))


def test_dates_round_trip_property() -> None:
    for _ in range(200):
        year = RNG.randint(2020, 2035)
        month = RNG.randint(1, 12)
        day = RNG.randint(1, 28)
        text = f"{year:04d}-{month:02d}-{day:02d}"
        assert parse_date("due", text) == text


def test_loss_never_increases_energy() -> None:
    for _ in range(300):
        gross = RNG.randint(0, 50_000_000)
        loss = RNG.randint(0, 10000)
        net = apply_loss_bp(gross, loss)
        assert 0 <= net <= gross


def test_yield_monotonic_in_capacity() -> None:
    previous = 0
    for capacity in range(1000, 20001, 1000):
        current = annual_yield_wh(capacity, 1500, 1000, 1400)
        assert current > previous
        previous = current


def test_quote_total_bounds() -> None:
    for _ in range(200):
        subtotal = RNG.randint(0, 5_000_000)
        discount = RNG.randint(0, 5000)
        tax = RNG.randint(0, 3000)
        total = quote_total_cents(subtotal, discount, tax)
        assert total >= subtotal * (10000 - discount) // 10000
        assert total <= subtotal * 13000 // 10000 + 1


def test_usable_never_exceeds_capacity() -> None:
    for _ in range(200):
        capacity = RNG.randint(1, 100_000)
        dod = RNG.randint(0, 10000)
        assert usable_wh(capacity, dod) <= capacity
