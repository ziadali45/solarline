"""Cross-record invariants also bind updates, with rollback."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import make_quote


def test_update_quote_line_quantity_without_total_refuses(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    seeded_engine.create(
        "quote_line",
        "ql1",
        {
            "quote_id": "q1",
            "kind": "panel",
            "description": "panel",
            "quantity": "2",
            "unit_price_cents": "120.00",
            "line_total_cents": "240.00",
        },
        "boss",
    )
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("quote_line", "ql1", {"quantity": "3"}, "boss")
    assert caught.value.code == "quote_line_total_mismatch"
    assert seeded_engine.show("quote_line", "ql1", "boss")["quantity"] == 2


def test_update_quote_line_unrelated_field_allowed(seeded_engine: Engine) -> None:
    make_quote(seeded_engine)
    seeded_engine.create(
        "quote_line",
        "ql1",
        {
            "quote_id": "q1",
            "kind": "panel",
            "description": "panel",
            "quantity": "2",
            "unit_price_cents": "120.00",
            "line_total_cents": "240.00",
        },
        "boss",
    )
    row = seeded_engine.update(
        "quote_line", "ql1", {"description": "panel array"}, "boss"
    )
    assert row["description"] == "panel array"
    assert row["line_total_cents"] == 24000
