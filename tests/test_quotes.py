"""Quote records, lines and acceptance flow."""

import pytest

from solarline import errors
from solarline.engine import Engine
from solarline import validation
from solarline.finance_math import line_total_cents, quote_total_cents
from tests.conftest import make_quote


def test_quote_total_matches_arithmetic(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    row = seeded_engine.show("quote", "q1", "boss")
    assert row["total_cents"] == quote_total_cents(1_000_000, 1000, 2000)


def test_quote_acceptance_flow(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    assert seeded_engine.transition("quote", "q1", "sent", "boss")["state"] == "sent"
    assert seeded_engine.transition("quote", "q1", "accepted", "boss")["state"] == "accepted"
    with pytest.raises(errors.RefusalError):
        seeded_engine.transition("quote", "q1", "declined", "boss")


def test_quote_lines_sum_to_subtotal(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    lines = [
        ("panel", 19, "120.00"),
        ("inverter", 1, "1800.00"),
        ("labour", 1, "5920.00"),
    ]
    total = 0
    for index, (kind, quantity, unit) in enumerate(lines):
        unit_cents = validation.parse_cents("unit_price_cents", unit)
        line_total = line_total_cents(quantity, unit_cents)
        total += line_total
        seeded_engine.create(
            "quote_line",
            f"ql{index}",
            {
                "quote_id": "q1",
                "kind": kind,
                "description": kind,
                "quantity": str(quantity),
                "unit_price_cents": unit,
                "line_total_cents": validation.format_cents(line_total),
            },
            "boss",
        )
    assert total == 1_000_000
    assert len(seeded_engine.list("quote_line", "boss")) == 3
