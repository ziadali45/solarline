"""Project, crew and assignment records."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    assert_input_error,
    make_assignment,
    make_commissioning_test,
    make_crew,
    make_project,
)


def test_project_to_handover(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    make_commissioning_test(seeded_engine, "ct1")
    seeded_engine.transition("commissioning_test", "ct1", "passed", "boss")
    for target in ("scheduled", "installing", "commissioning", "handover", "complete"):
        row = seeded_engine.transition("project", "pr1", target, "boss")
    assert row["state"] == "complete"
    with pytest.raises(errors.RefusalError):
        seeded_engine.transition("project", "pr1", "cancelled", "boss")


def test_crew_assignment(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    make_crew(seeded_engine, "crew-a")
    row = make_assignment(seeded_engine, "as1")
    assert row["state"] == "booked"
    seeded_engine.transition("assignment", "as1", "on_site", "boss")
    assert seeded_engine.transition("assignment", "as1", "done", "boss")["state"] == "done"


def test_progress_bp_bounded(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    row = seeded_engine.update("project", "pr1", {"progress_bp": "4500"}, "boss")
    assert row["progress_bp"] == 4500
    with assert_input_error():
        seeded_engine.update("project", "pr1", {"progress_bp": "10001"}, "boss")
