"""Cleaning operations workflow gates assert outcomes."""

from solarline import services_cleaningops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_cleaning_contract_review,
    make_cleaning_water_account,
    make_robot_cleaner_service,
    make_soiling_recovery_check,
    make_wash_cycle,
)


def test_complete_wash_cycle_gate(seeded_engine: Engine) -> None:
    make_wash_cycle(seeded_engine, "r9cleaningops1bad", rows_washed="20")
    with assert_refusal("wash_cycle_short"):
        services_cleaningops.complete_wash_cycle(seeded_engine, "r9cleaningops1bad", "boss")
    make_wash_cycle(seeded_engine, "r9cleaningops1", washed_on="2027-10-06")
    done = services_cleaningops.complete_wash_cycle(seeded_engine, "r9cleaningops1", "boss")
    assert done["state"] == "completed"


def test_verify_soiling_recovery_check_gate(seeded_engine: Engine) -> None:
    make_soiling_recovery_check(seeded_engine, "r9cleaningops2bad", recovery_bp="300")
    with assert_refusal("soiling_recovery_short"):
        services_cleaningops.verify_soiling_recovery_check(
            seeded_engine, "r9cleaningops2bad", "boss"
        )
    make_soiling_recovery_check(seeded_engine, "r9cleaningops2", checked_on="2027-10-07")
    done = services_cleaningops.verify_soiling_recovery_check(
        seeded_engine, "r9cleaningops2", "boss"
    )
    assert done["state"] == "verified"


def test_accept_cleaning_water_account_gate(seeded_engine: Engine) -> None:
    make_cleaning_water_account(seeded_engine, "r9cleaningops3bad", litres_used="64000")
    with assert_refusal("cleaning_water_over"):
        services_cleaningops.accept_cleaning_water_account(
            seeded_engine, "r9cleaningops3bad", "boss"
        )
    make_cleaning_water_account(seeded_engine, "r9cleaningops3", accounted_on="2027-10-08")
    done = services_cleaningops.accept_cleaning_water_account(
        seeded_engine, "r9cleaningops3", "boss"
    )
    assert done["state"] == "accepted"


def test_complete_robot_cleaner_service_gate(seeded_engine: Engine) -> None:
    make_robot_cleaner_service(seeded_engine, "r9cleaningops4bad", robots_serviced="5")
    with assert_refusal("robot_service_short"):
        services_cleaningops.complete_robot_cleaner_service(
            seeded_engine, "r9cleaningops4bad", "boss"
        )
    make_robot_cleaner_service(seeded_engine, "r9cleaningops4", due_on="2027-11-10")
    done = services_cleaningops.complete_robot_cleaner_service(
        seeded_engine, "r9cleaningops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_cleaning_contract_review_gate(seeded_engine: Engine) -> None:
    make_cleaning_contract_review(seeded_engine, "r9cleaningops5bad", saving_bp="400")
    with assert_refusal("cleaning_saving_short"):
        services_cleaningops.accept_cleaning_contract_review(
            seeded_engine, "r9cleaningops5bad", "boss"
        )
    make_cleaning_contract_review(seeded_engine, "r9cleaningops5", reviewed_on="2027-10-09")
    done = services_cleaningops.accept_cleaning_contract_review(
        seeded_engine, "r9cleaningops5", "boss"
    )
    assert done["state"] == "accepted"
