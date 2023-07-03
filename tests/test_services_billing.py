"""String check, milestone invoicing and payment settlement services."""

import pytest

from solarline import services
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import create, make_inverter, make_panel, make_project


def test_string_layout_checked_within_limits(seeded_engine: Engine) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    create(
        seeded_engine,
        "string_layout",
        "sl1",
        site_id="site1",
        panel_model_id="p550",
        inverter_model_id="inv10",
        panels_in_series="18",
        parallel_strings="1",
        string_voc_mv="896400",
        array_w="9900",
    )
    row = services.check_string_layout(seeded_engine, "sl1", "boss")
    assert row["state"] == "checked"


def test_string_overvoltage_refused(seeded_engine: Engine) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    create(
        seeded_engine,
        "string_layout",
        "sl1",
        site_id="site1",
        panel_model_id="p550",
        inverter_model_id="inv10",
        panels_in_series="20",
        parallel_strings="1",
        string_voc_mv="996000",
        array_w="11000",
    )
    with pytest.raises(RefusalError) as caught:
        services.check_string_layout(seeded_engine, "sl1", "boss")
    assert caught.value.code == "string_overvoltage"
    assert seeded_engine.show("string_layout", "sl1", "boss")["state"] == "draft"


def test_invoice_and_payment_settle_milestone(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    services.generate_milestones(
        seeded_engine,
        "pr1",
        [("All", 10000, "2027-02-12", "handover")],
        "boss",
    )
    seeded_engine.transition("milestone", "pr1-ms1", "reached", "boss")
    invoice = services.invoice_milestone(
        seeded_engine,
        "pr1-ms1",
        "inv1",
        "INV-001",
        2000,
        "2027-02-12",
        "2027-03-14",
        "boss",
    )
    assert invoice["total_cents"] == 1080000
    assert seeded_engine.show("milestone", "pr1-ms1", "boss")["state"] == "invoiced"
    services.record_payment(
        seeded_engine, "inv1", "pay1", 500000, "2027-02-20", "bank_transfer", "boss"
    )
    assert seeded_engine.show("invoice", "inv1", "boss")["state"] == "part_paid"
    services.record_payment(
        seeded_engine, "inv1", "pay2", 580000, "2027-02-25", "bank_transfer", "boss"
    )
    assert seeded_engine.show("invoice", "inv1", "boss")["state"] == "paid"
    assert seeded_engine.show("milestone", "pr1-ms1", "boss")["state"] == "paid"
