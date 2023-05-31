"""Commissioning pass/fail/retest and inspection flow."""

import pytest

from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import create, make_project


def test_failed_test_retests_to_pass(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "commissioning_test",
        "ct1",
        project_id="pr1",
        tester_id="boss",
        kind="insulation_resistance",
        measured_value="400",
        unit="kohm",
        pass_threshold="1000",
        tested_on="2027-02-10",
    )
    seeded_engine.transition("commissioning_test", "ct1", "failed", "boss")
    seeded_engine.transition("commissioning_test", "ct1", "retest", "boss")
    seeded_engine.update("commissioning_test", "ct1", {"measured_value": "2500"}, "boss")
    row = seeded_engine.transition("commissioning_test", "ct1", "passed", "boss")
    assert row["measured_value"] == 2500
    with pytest.raises(RefusalError):
        seeded_engine.transition("commissioning_test", "ct1", "failed", "boss")


def test_inspection_actions_flow(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "inspection",
        "in1",
        site_id="site1",
        inspector_id="boss",
        kind="handover",
        inspected_on="2027-02-12",
        soiling_loss_bp="200",
        hotspots_found="0",
    )
    seeded_engine.transition("inspection", "in1", "complete", "boss")
    assert seeded_engine.transition("inspection", "in1", "closed", "boss")["state"] == "closed"
