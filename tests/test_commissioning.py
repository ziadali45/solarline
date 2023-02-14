"""Commissioning pass/fail/retest and inspection flow."""

import pytest

from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import make_admin, make_customer, make_project, make_site


def seeded(engine: Engine) -> None:
    make_admin(engine)
    make_customer(engine)
    make_site(engine)
    make_project(engine)


def test_failed_test_retests_to_pass(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "commissioning_test",
        "ct1",
        {
            "project_id": "pr1",
            "tester_id": "boss",
            "kind": "insulation_resistance",
            "measured_value": "400",
            "unit": "kohm",
            "pass_threshold": "1000",
            "tested_on": "2027-02-10",
        },
        "boss",
    )
    engine.transition("commissioning_test", "ct1", "failed", "boss")
    engine.transition("commissioning_test", "ct1", "retest", "boss")
    engine.update("commissioning_test", "ct1", {"measured_value": "2500"}, "boss")
    row = engine.transition("commissioning_test", "ct1", "passed", "boss")
    assert row["measured_value"] == 2500
    with pytest.raises(RefusalError):
        engine.transition("commissioning_test", "ct1", "failed", "boss")


def test_inspection_actions_flow(engine: Engine) -> None:
    seeded(engine)
    engine.create(
        "inspection",
        "in1",
        {
            "site_id": "site1",
            "inspector_id": "boss",
            "kind": "handover",
            "inspected_on": "2027-02-12",
            "soiling_loss_bp": "200",
            "hotspots_found": "0",
        },
        "boss",
    )
    engine.transition("inspection", "in1", "complete", "boss")
    assert engine.transition("inspection", "in1", "closed", "boss")["state"] == "closed"
