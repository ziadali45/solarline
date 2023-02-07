"""Quote records, lines and acceptance flow."""

import pytest

from solarline.engine import Engine
from solarline.errors import RefusalError
from solarline.finance_math import line_total_cents, quote_total_cents
from tests.conftest import make_admin, make_customer, make_quote, make_site


def seeded(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)


def test_quote_total_matches_arithmetic(engine: Engine) -> None:
    seeded(engine)
    make_quote(engine)
    row = engine.show("quote", "q1", "boss")
    assert row["total_cents"] == quote_total_cents(1_000_000, 1000, 2000)


def test_quote_acceptance_flow(engine: Engine) -> None:
    seeded(engine)
    make_quote(engine)
    assert engine.transition("quote", "q1", "sent", "boss")["state"] == "sent"
    assert engine.transition("quote", "q1", "accepted", "boss")["state"] == "accepted"
    with pytest.raises(RefusalError):
        engine.transition("quote", "q1", "declined", "boss")


def test_quote_lines_sum_to_subtotal(engine: Engine) -> None:
    seeded(engine)
    make_quote(engine)
    lines = [
        ("panel", 19, "120.00"),
        ("inverter", 1, "1800.00"),
        ("labour", 1, "5920.00"),
    ]
    total = 0
    for index, (kind, quantity, unit) in enumerate(lines):
        unit_cents = int(float(unit) * 100)
        line_total = line_total_cents(quantity, unit_cents)
        total += line_total
        engine.create(
            "quote_line",
            f"ql{index}",
            {
                "quote_id": "q1",
                "kind": kind,
                "description": kind,
                "quantity": str(quantity),
                "unit_price_cents": unit,
                "line_total_cents": f"{line_total / 100:.2f}",
            },
            "boss",
        )
    assert total == 1_000_000
    assert len(engine.list("quote_line", "boss")) == 3
