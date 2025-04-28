"""Repowering workflows: uplift proof and programme closure."""

import pytest

from solarline import errors, services_repowering
from solarline.engine import Engine
from tests.conftest import (
    make_inverter_upgrade,
    make_module_replacement_programme,
    make_repowering_assessment,
    make_yield_uplift_record,
)


def test_uplift_bp_exact() -> None:
    assert services_repowering.uplift_bp(3900000, 4780000) == 2256
    assert services_repowering.uplift_bp(0, 100) is None
    assert services_repowering.uplift_bp(1000, 900) == -1000


def test_issue_assessment_needs_uplift(seeded_engine: Engine) -> None:
    make_repowering_assessment(seeded_engine, projected_yield_kwh="3800000")
    seeded_engine.transition("repowering_assessment", "rep1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_repowering.issue_repowering_assessment(seeded_engine, "rep1", "boss")
    assert caught.value.code == "no_projected_uplift"
    make_repowering_assessment(seeded_engine, "rep2", assessed_on="2027-12-11")
    seeded_engine.transition("repowering_assessment", "rep2", "in_progress", "boss")
    issued = services_repowering.issue_repowering_assessment(seeded_engine, "rep2", "boss")
    assert issued["state"] == "issued"


def test_replacement_progress_and_completion(seeded_engine: Engine) -> None:
    make_module_replacement_programme(seeded_engine)
    seeded_engine.transition("module_replacement_programme", "mrp1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_repowering.record_modules_replaced(seeded_engine, "mrp1", 4201, "boss")
    assert caught.value.code == "replaced_exceeds_planned"
    services_repowering.record_modules_replaced(seeded_engine, "mrp1", 2000, "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_repowering.record_modules_replaced(seeded_engine, "mrp1", 1500, "boss")
    assert caught.value.code == "replaced_goes_backwards"
    with pytest.raises(errors.RefusalError) as caught:
        services_repowering.complete_replacement_programme(seeded_engine, "mrp1", "boss")
    assert caught.value.code == "programme_incomplete"
    services_repowering.record_modules_replaced(seeded_engine, "mrp1", 4200, "boss")
    done = services_repowering.complete_replacement_programme(seeded_engine, "mrp1", "boss")
    assert done["state"] == "completed"


def test_commission_upgrade_and_verify_uplift(seeded_engine: Engine) -> None:
    make_inverter_upgrade(seeded_engine)
    seeded_engine.transition("inverter_upgrade", "invup1", "installed", "boss")
    commissioned = services_repowering.commission_inverter_upgrade(seeded_engine, "invup1", "boss")
    assert commissioned["state"] == "commissioned"
    make_yield_uplift_record(seeded_engine)
    seeded_engine.transition("yield_uplift_record", "uplift1", "reported", "boss")
    verified = services_repowering.verify_yield_uplift(seeded_engine, "uplift1", "boss")
    assert verified["state"] == "verified"
    assert verified["actual_kwh"] == 4780000
