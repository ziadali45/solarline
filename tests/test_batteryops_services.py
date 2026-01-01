"""Battery operations workflow gates assert outcomes."""

from solarline import services_batteryops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_battery_augmentation,
    make_battery_cycle_record,
    make_battery_thermal_check,
    make_state_of_health_test,
)


def test_review_battery_cycles_gate(seeded_engine: Engine) -> None:
    make_battery_cycle_record(seeded_engine, "r8batteryops1bad", cycles="7000")
    with assert_refusal("battery_cycles_over_warranty"):
        services_batteryops.review_battery_cycles(seeded_engine, "r8batteryops1bad", "boss")
    make_battery_cycle_record(seeded_engine, "r8batteryops1", recorded_on="2027-08-15")
    done = services_batteryops.review_battery_cycles(seeded_engine, "r8batteryops1", "boss")
    assert done["state"] == "reviewed"


def test_close_thermal_check_gate(seeded_engine: Engine) -> None:
    make_battery_thermal_check(seeded_engine, "r8batteryops2bad", max_temp_c="52")
    seeded_engine.transition("battery_thermal_check", "r8batteryops2bad", "checked", "boss")
    with assert_refusal("thermal_verdict_mismatch"):
        services_batteryops.close_thermal_check(seeded_engine, "r8batteryops2bad", "boss")
    make_battery_thermal_check(seeded_engine, "r8batteryops2", checked_on="2027-08-15")
    seeded_engine.transition("battery_thermal_check", "r8batteryops2", "checked", "boss")
    done = services_batteryops.close_thermal_check(seeded_engine, "r8batteryops2", "boss")
    assert done["state"] == "closed"


def test_accept_health_test_gate(seeded_engine: Engine) -> None:
    make_state_of_health_test(seeded_engine, "r8batteryops3bad", health_bp="7200")
    seeded_engine.transition("state_of_health_test", "r8batteryops3bad", "tested", "boss")
    with assert_refusal("battery_health_below_minimum"):
        services_batteryops.accept_health_test(seeded_engine, "r8batteryops3bad", "boss")
    make_state_of_health_test(seeded_engine, "r8batteryops3", tested_on="2027-08-15")
    seeded_engine.transition("state_of_health_test", "r8batteryops3", "tested", "boss")
    done = services_batteryops.accept_health_test(seeded_engine, "r8batteryops3", "boss")
    assert done["state"] == "accepted"


def test_approve_augmentation_gate(seeded_engine: Engine) -> None:
    make_battery_augmentation(seeded_engine, "r8batteryops4bad", added_kwh="200")
    with assert_refusal("augmentation_short"):
        services_batteryops.approve_augmentation(seeded_engine, "r8batteryops4bad", "boss")
    make_battery_augmentation(seeded_engine, "r8batteryops4", due_on="2027-08-15")
    done = services_batteryops.approve_augmentation(seeded_engine, "r8batteryops4", "boss")
    assert done["state"] == "approved"
