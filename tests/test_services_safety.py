"""Incident closure guard and training expiry sweep."""

import pytest

from solarline import services_safety
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import create


def _incident(engine: Engine) -> None:
    create(
        engine,
        "incident_report",
        "ir1",
        reported_by_id="boss",
        occurred_on="2027-02-03",
        kind="near_miss",
        severity="minor",
        summary="Dropped tool",
        lost_days="0",
    )


def test_close_incident_requires_actions_open(seeded_engine: Engine) -> None:
    _incident(seeded_engine)
    with pytest.raises(RefusalError):
        services_safety.close_incident(seeded_engine, "ir1", "boss")
    seeded_engine.transition("incident_report", "ir1", "investigating", "boss")
    seeded_engine.transition("incident_report", "ir1", "actions_open", "boss")
    closed = services_safety.close_incident(seeded_engine, "ir1", "boss")
    assert closed["state"] == "closed"


def test_expire_training_sweep(seeded_engine: Engine) -> None:
    create(
        seeded_engine,
        "training_record",
        "tr1",
        staff_id="boss",
        course="first_aid",
        completed_on="2026-01-10",
        expires_on="2027-01-10",
        provider="MedSafe",
        passed="true",
    )
    create(
        seeded_engine,
        "training_record",
        "tr2",
        staff_id="boss",
        course="working_at_height",
        completed_on="2027-01-10",
        expires_on="2028-01-10",
        provider="MedSafe",
        passed="true",
    )
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    seeded_engine.transition("training_record", "tr2", "verified", "boss")
    result = services_safety.expire_training(seeded_engine, "2027-02-01", "boss")
    assert result["expired"] == ["tr1"]
    assert seeded_engine.show("training_record", "tr2", "boss")["state"] == "verified"


def test_safety_service_commands_cli(run_cli: object) -> None:
    from tests.conftest import RunCli, bootstrap_cli

    cli: RunCli = run_cli  # type: ignore[assignment]
    bootstrap_cli(cli)
    code, _, err = cli("close-incident", "missing")
    assert code == 1
    assert "not_found" in err
    code, out, _ = cli("--json", "expire-training", "--as-of", "2027-02-01")
    assert code == 0
    assert '"count": 0' in out
