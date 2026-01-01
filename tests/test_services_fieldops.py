"""Cleaning completion and vegetation action services."""

from solarline import services_fieldops
from solarline.engine import Engine
from tests.conftest import (
    RunCli,
    assert_refusal,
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
    with assert_refusal("completed_before_scheduled"):
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-04-30", 120, "boss")
    with assert_refusal("soiling_worsened"):
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 700, "boss")
    with assert_refusal("bad_value"):
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 10001, "boss")
    services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-02", 100, "boss")
    with assert_refusal("visit_not_open"):
        services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-03", 90, "boss")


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
    with assert_refusal("survey_not_issued"):
        services_fieldops.open_vegetation_action(seeded_engine, "vs1", "t1", "2027-05-20", "boss")
    seeded_engine.transition("vegetation_survey", "vs1", "issued", "boss")
    with assert_refusal("no_action_required"):
        services_fieldops.open_vegetation_action(seeded_engine, "vs1", "t1", "2027-05-20", "boss")
    make_vegetation_survey(seeded_engine, "vs2")
    seeded_engine.transition("vegetation_survey", "vs2", "issued", "boss")
    with assert_refusal("due_before_survey"):
        services_fieldops.open_vegetation_action(seeded_engine, "vs2", "t2", "2027-05-01", "boss")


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
