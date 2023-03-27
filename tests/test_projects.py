"""Project, crew and assignment records."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError, RefusalError
from tests.conftest import make_project, seed_site


def test_project_to_handover(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    engine.create(
        "commissioning_test",
        "ct1",
        {
            "project_id": "pr1",
            "tester_id": "boss",
            "kind": "polarity",
            "measured_value": "1",
            "unit": "ok",
            "pass_threshold": "1",
            "tested_on": "2027-02-10",
        },
        "boss",
    )
    engine.transition("commissioning_test", "ct1", "passed", "boss")
    for target in ("scheduled", "installing", "commissioning", "handover", "complete"):
        row = engine.transition("project", "pr1", target, "boss")
    assert row["state"] == "complete"
    with pytest.raises(RefusalError):
        engine.transition("project", "pr1", "cancelled", "boss")


def test_crew_assignment(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    engine.create(
        "crew",
        "crew-a",
        {"name": "Alpha", "lead_id": "boss", "size": "4", "specialism": "roof"},
        "boss",
    )
    row = engine.create(
        "assignment",
        "as1",
        {
            "project_id": "pr1",
            "crew_id": "crew-a",
            "starts_on": "2027-02-01",
            "ends_on": "2027-02-05",
            "role": "install",
        },
        "boss",
    )
    assert row["state"] == "booked"
    engine.transition("assignment", "as1", "on_site", "boss")
    assert engine.transition("assignment", "as1", "done", "boss")["state"] == "done"


def test_progress_bp_bounded(engine: Engine) -> None:
    seed_site(engine)
    make_project(engine)
    row = engine.update("project", "pr1", {"progress_bp": "4500"}, "boss")
    assert row["progress_bp"] == 4500
    with pytest.raises(InputError):
        engine.update("project", "pr1", {"progress_bp": "10001"}, "boss")
