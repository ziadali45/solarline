"""Waste operations workflow gates assert outcomes."""

from solarline import services_wasteops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_panel_recycling_batch = _conftest.make_panel_recycling_batch
make_packaging_waste_record = _conftest.make_packaging_waste_record
make_hazardous_consignment_record = _conftest.make_hazardous_consignment_record
make_spill_response_drill = _conftest.make_spill_response_drill
make_waste_transfer_audit = _conftest.make_waste_transfer_audit


def test_complete_panel_recycling_batch_gate(seeded_engine: Engine) -> None:
    make_panel_recycling_batch(seeded_engine, "r10wasteops1bad", panels_recycled="120")
    with assert_refusal("panel_recycling_short"):
        services_wasteops.complete_panel_recycling_batch(seeded_engine, "r10wasteops1bad", "boss")
    make_panel_recycling_batch(seeded_engine, "r10wasteops1", due_on="2028-01-28")
    done = services_wasteops.complete_panel_recycling_batch(seeded_engine, "r10wasteops1", "boss")
    assert done["state"] == "completed"


def test_review_packaging_waste_record_gate(seeded_engine: Engine) -> None:
    make_packaging_waste_record(seeded_engine, "r10wasteops2bad", kg_diverted="1400")
    with assert_refusal("diverted_over_total"):
        services_wasteops.review_packaging_waste_record(seeded_engine, "r10wasteops2bad", "boss")
    make_packaging_waste_record(seeded_engine, "r10wasteops2", weighed_on="2028-01-12")
    done = services_wasteops.review_packaging_waste_record(seeded_engine, "r10wasteops2", "boss")
    assert done["state"] == "reviewed"


def test_complete_hazardous_consignment_record_gate(seeded_engine: Engine) -> None:
    make_hazardous_consignment_record(seeded_engine, "r10wasteops3bad", drums_shipped="9")
    with assert_refusal("consignment_short"):
        services_wasteops.complete_hazardous_consignment_record(
            seeded_engine, "r10wasteops3bad", "boss"
        )
    make_hazardous_consignment_record(seeded_engine, "r10wasteops3", due_on="2028-01-30")
    done = services_wasteops.complete_hazardous_consignment_record(
        seeded_engine, "r10wasteops3", "boss"
    )
    assert done["state"] == "completed"


def test_complete_spill_response_drill_gate(seeded_engine: Engine) -> None:
    make_spill_response_drill(seeded_engine, "r10wasteops4bad", actions_done="5")
    with assert_refusal("spill_drill_short"):
        services_wasteops.complete_spill_response_drill(seeded_engine, "r10wasteops4bad", "boss")
    make_spill_response_drill(seeded_engine, "r10wasteops4", due_on="2028-01-31")
    done = services_wasteops.complete_spill_response_drill(seeded_engine, "r10wasteops4", "boss")
    assert done["state"] == "completed"


def test_review_waste_transfer_audit_gate(seeded_engine: Engine) -> None:
    make_waste_transfer_audit(seeded_engine, "r10wasteops5bad", notes_missing="140")
    with assert_refusal("transfer_notes_over"):
        services_wasteops.review_waste_transfer_audit(seeded_engine, "r10wasteops5bad", "boss")
    make_waste_transfer_audit(seeded_engine, "r10wasteops5", audited_on="2028-01-16")
    done = services_wasteops.review_waste_transfer_audit(seeded_engine, "r10wasteops5", "boss")
    assert done["state"] == "reviewed"
