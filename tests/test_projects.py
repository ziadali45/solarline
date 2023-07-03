"""Project, crew and assignment records."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError, RefusalError
from tests.conftest import create, make_project


def test_project_to_handover(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "commissioning_test",
        "ct1",
        project_id="pr1",
        tester_id="boss",
        kind="polarity",
        measured_value="1",
        unit="ok",
        pass_threshold="1",
        tested_on="2027-02-10",
    )
    seeded_engine.transition("commissioning_test", "ct1", "passed", "boss")
    for target in ("scheduled", "installing", "commissioning", "handover", "complete"):
        row = seeded_engine.transition("project", "pr1", target, "boss")
    assert row["state"] == "complete"
    with pytest.raises(RefusalError):
        seeded_engine.transition("project", "pr1", "cancelled", "boss")


def test_crew_assignment(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine, "crew", "crew-a", name="Alpha", lead_id="boss", size="4", specialism="roof"
    )
    row = create(
        seeded_engine,
        "assignment",
        "as1",
        project_id="pr1",
        crew_id="crew-a",
        starts_on="2027-02-01",
        ends_on="2027-02-05",
        role="install",
    )
    assert row["state"] == "booked"
    seeded_engine.transition("assignment", "as1", "on_site", "boss")
    assert seeded_engine.transition("assignment", "as1", "done", "boss")["state"] == "done"


def test_progress_bp_bounded(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    row = seeded_engine.update("project", "pr1", {"progress_bp": "4500"}, "boss")
    assert row["progress_bp"] == 4500
    with pytest.raises(InputError):
        seeded_engine.update("project", "pr1", {"progress_bp": "10001"}, "boss")
