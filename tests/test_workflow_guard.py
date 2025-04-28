"""Workflow guard: actor, seat and transaction stated once."""

import pytest

from solarline import errors, workflow
from solarline.engine import Engine
from tests.conftest import make_staff_member


def test_guarded_yields_checked_actor(seeded_engine: Engine) -> None:
    with workflow.guarded(seeded_engine, "boss", "ops.write") as actor:
        assert actor == "boss"


def test_guarded_refuses_blank_actor(seeded_engine: Engine) -> None:
    with pytest.raises(errors.InputError), workflow.guarded(seeded_engine, "  ", "ops.write"):
        pass


def test_guarded_refuses_wrong_seat(seeded_engine: Engine) -> None:
    make_staff_member(seeded_engine, "viewer1", "Vera Viewer", "viewer")
    with (
        pytest.raises(errors.PermissionDeniedError),
        workflow.guarded(seeded_engine, "viewer1", "ops.write"),
    ):
        pass


def test_guarded_rolls_back_on_failure(seeded_engine: Engine) -> None:
    with pytest.raises(RuntimeError), workflow.guarded(seeded_engine, "boss", "ops.write"):
        seeded_engine.create(
            "vehicle",
            "van9",
            {
                "registration": "SL27 VAN",
                "kind": "van",
                "odometer_km": "100",
                "mot_due_on": "2027-11-01",
                "insured_until": "2027-12-01",
            },
            "boss",
        )
        raise RuntimeError("boom")
    assert seeded_engine.store.fetch("vehicle", "van9") is None


def test_require_state_refuses_by_code(seeded_engine: Engine) -> None:
    from tests.conftest import make_vehicle

    make_vehicle(seeded_engine)
    row = seeded_engine.show("vehicle", "van1", "boss")
    assert workflow.require_state(row, "vehicle", "active", "vehicle_not_active") is row
    with pytest.raises(errors.RefusalError) as caught:
        workflow.require_state(row, "vehicle", "retired", "vehicle_not_retired")
    assert caught.value.code == "vehicle_not_retired"


def test_fetch_in_state_missing_record(seeded_engine: Engine) -> None:
    with pytest.raises(errors.NotFoundError):
        workflow.fetch_in_state(seeded_engine, "vehicle", "nope", "active", "vehicle_not_active")
