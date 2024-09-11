"""Safety records flow and refusals."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    make_incident_report,
    make_ppe_item,
    make_toolbox_talk,
    make_training_record,
)


def test_incident_investigation_flow(seeded_engine: Engine) -> None:
    make_incident_report(seeded_engine, "ir1", site_id="site1")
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
    make_toolbox_talk(seeded_engine, "tt1")
    assert seeded_engine.transition("toolbox_talk", "tt1", "held", "boss")["attendees"] == 4


def test_safety_refusals(seeded_engine: Engine) -> None:
    with pytest.raises(errors.InputError):
        make_incident_report(seeded_engine, "irx", kind="explosion", summary="Bad kind")
    with pytest.raises(errors.InputError):
        make_ppe_item(
            seeded_engine,
            "ppex",
            kind="jetpack",
            issued_on="2027-01-15",
            inspection_due_on="2027-07-15",
        )
