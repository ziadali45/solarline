"""End-of-life workflows: mass balance and restoration gates."""

import pytest

from solarline import errors, services_eol
from solarline.engine import Engine
from tests.conftest import (
    make_decommissioning_plan,
    make_material_recovery_record,
    make_recycling_batch,
    make_waste_transfer_note,
)


def test_recovery_bp_exact_and_capped() -> None:
    assert services_eol.recovery_bp(12000, 10800) == 9000
    with pytest.raises(errors.RefusalError) as caught:
        services_eol.recovery_bp(0, 0)
    assert caught.value.code == "recovery_no_input"
    with pytest.raises(errors.RefusalError) as caught:
        services_eol.recovery_bp(100, 101)
    assert caught.value.code == "recovery_exceeds_input"


def test_approve_and_complete_decommissioning(seeded_engine: Engine) -> None:
    make_decommissioning_plan(seeded_engine)
    assert services_eol.approve_decommissioning(seeded_engine, "decom1", "boss")["state"] == (
        "approved"
    )
    seeded_engine.transition("decommissioning_plan", "decom1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_eol.complete_decommissioning(seeded_engine, "decom1", "2047-10-01", "boss")
    assert caught.value.code == "restoration_late"
    done = services_eol.complete_decommissioning(seeded_engine, "decom1", "2047-08-15", "boss")
    assert done["state"] == "completed"


def test_process_recycling_batch_mass_balance(seeded_engine: Engine) -> None:
    make_recycling_batch(seeded_engine, mass_recovered_kg="13000")
    seeded_engine.transition("recycling_batch", "rec1", "in_transit", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_eol.process_recycling_batch(seeded_engine, "rec1", "boss")
    assert caught.value.code == "recovery_exceeds_input"
    make_recycling_batch(seeded_engine, "rec2", material="cable")
    seeded_engine.transition("recycling_batch", "rec2", "in_transit", "boss")
    assert services_eol.process_recycling_batch(seeded_engine, "rec2", "boss")["state"] == (
        "processed"
    )


def test_receive_waste_note_and_settle_recovery(seeded_engine: Engine) -> None:
    make_waste_transfer_note(seeded_engine)
    seeded_engine.transition("waste_transfer_note", "wtn1", "collected", "boss")
    assert services_eol.receive_waste_note(seeded_engine, "wtn1", "boss")["state"] == "received"
    make_material_recovery_record(seeded_engine)
    seeded_engine.transition("material_recovery_record", "mrr1", "invoiced", "boss")
    assert services_eol.settle_material_recovery(seeded_engine, "mrr1", "boss")["state"] == (
        "settled"
    )
