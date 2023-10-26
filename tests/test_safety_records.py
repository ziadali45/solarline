"""Safety records flow and refusals."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError
from tests.conftest import create, make_incident_report, make_ppe_item, make_training_record


def test_incident_investigation_flow(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "incident_report",
        "ir1",
        site_id="site1",
        reported_by_id="boss",
        occurred_on="2027-02-03",
        kind="near_miss",
        severity="minor",
        summary="Dropped tool",
        lost_days="0",
    )
    seeded_engine.transition("incident_report", "ir1", "investigating", "boss")
    seeded_engine.transition("incident_report", "ir1", "actions_open", "boss")
    assert seeded_engine.transition("incident_report", "ir1", "closed", "boss")["state"]


def test_training_and_ppe_expiry_fields(seeded_engine: Engine) -> None:
    make_training_record(
        seeded_engine,
        "tr1",
        course="electrical_safety",
        completed_on="2027-01-10",
        expires_on="2030-01-10",
        provider="VoltSafe",
    )
    row = seeded_engine.transition("training_record", "tr1", "verified", "boss")
    assert row["passed"] in (1, True)
    make_ppe_item(seeded_engine, "ppe1", issued_on="2027-01-15", inspection_due_on="2027-07-15")
    seeded_engine.transition("ppe_item", "ppe1", "in_inspection", "boss")
    assert seeded_engine.transition("ppe_item", "ppe1", "issued", "boss")["state"] == "issued"


def test_toolbox_talk_held(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "toolbox_talk",
        "tt1",
        led_by_id="boss",
        held_on="2027-02-01",
        topic="Roof edge protection",
        attendees="4",
        signoff_complete="true",
    )
    assert seeded_engine.transition("toolbox_talk", "tt1", "held", "boss")["attendees"] == 4


def test_safety_refusals(seeded_engine: Engine) -> None:
    with pytest.raises(InputError):
        make_incident_report(seeded_engine, "irx", kind="explosion", summary="Bad kind")
    with pytest.raises(InputError):
        make_ppe_item(
            seeded_engine,
            "ppex",
            kind="jetpack",
            issued_on="2027-01-15",
            inspection_due_on="2027-07-15",
        )
