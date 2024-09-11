"""Cleaning completion and vegetation action services."""

import pytest

from solarline import errors, services_fieldops
from solarline.engine import Engine
from tests.conftest import (
    RunCli,
    cli_create_attempt,
    cli_staff,
    make_cleaning_visit,
    make_vegetation_survey,
)


def test_complete_cleaning_records_recovery(seeded_engine: Engine) -> None:
    make_cleaning_visit(seeded_engine)
    row = services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 120, "boss")
    assert row["state"] == "completed"
    assert row["soiling_after_bp"] == 120
    assert row["completed_on"] == "2027-05-01"


def test_complete_cleaning_refusals(seeded_engine: Engine) -> None:
    make_cleaning_visit(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-04-30", 120, "boss")
    assert caught.value.code == "completed_before_scheduled"
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 700, "boss")
    assert caught.value.code == "soiling_worsened"
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 10001, "boss")
    assert caught.value.code == "bad_value"
    services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-02", 100, "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-03", 90, "boss")
    assert caught.value.code == "visit_not_open"


def test_open_vegetation_action_creates_task(seeded_engine: Engine) -> None:
    make_vegetation_survey(seeded_engine, shading_loss_bp="650")
    seeded_engine.transition("vegetation_survey", "vs1", "issued", "boss")
    task = services_fieldops.open_vegetation_action(
        seeded_engine, "vs1", "t-veg", "2027-05-20", "boss"
    )
    assert task["priority"] == "high"
    assert "trim" in str(task["title"])
    survey = seeded_engine.show("vegetation_survey", "vs1", "boss")
    assert survey["state"] == "action_open"


def test_open_vegetation_action_refusals(seeded_engine: Engine) -> None:
    make_vegetation_survey(seeded_engine, action="monitor")
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.open_vegetation_action(seeded_engine, "vs1", "t1", "2027-05-20", "boss")
    assert caught.value.code == "survey_not_issued"
    seeded_engine.transition("vegetation_survey", "vs1", "issued", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.open_vegetation_action(seeded_engine, "vs1", "t1", "2027-05-20", "boss")
    assert caught.value.code == "no_action_required"
    make_vegetation_survey(seeded_engine, "vs2")
    seeded_engine.transition("vegetation_survey", "vs2", "issued", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fieldops.open_vegetation_action(seeded_engine, "vs2", "t2", "2027-05-01", "boss")
    assert caught.value.code == "due_before_survey"


def test_fieldops_cli_commands(run_cli: RunCli) -> None:
    assert run_cli("init")[0] == 0
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_create_attempt(run_cli, "customer", "acme")
    cli_create_attempt(run_cli, "site", "site1")
    cli_create_attempt(run_cli, "cleaning_visit", "cv1")
    code, out, _ = run_cli(
        "complete-cleaning", "cv1", "--completed-on", "2027-05-01", "--soiling-after-bp", "100"
    )
    assert code == 0
    assert "state=completed" in out
    code, _, err = run_cli(
        "complete-cleaning", "ghost", "--completed-on", "2027-05-01", "--soiling-after-bp", "100"
    )
    assert code == 1
    assert "not_found" in err
