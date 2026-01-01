"""Fleet operations workflow gates assert outcomes."""

from solarline import services_fleetops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_driver_licence_check,
    make_fuel_log,
    make_vehicle_inspection,
    make_vehicle_service_record,
)


def test_pass_vehicle_inspection_gate(seeded_engine: Engine) -> None:
    make_vehicle_inspection(seeded_engine, "r8fleetops1bad", defect_count="2")
    seeded_engine.transition("vehicle_inspection", "r8fleetops1bad", "inspected", "boss")
    with assert_refusal("vehicle_defects_open"):
        services_fleetops.pass_vehicle_inspection(seeded_engine, "r8fleetops1bad", "boss")
    make_vehicle_inspection(seeded_engine, "r8fleetops1", registration="AB12 CDE-2")
    seeded_engine.transition("vehicle_inspection", "r8fleetops1", "inspected", "boss")
    done = services_fleetops.pass_vehicle_inspection(seeded_engine, "r8fleetops1", "boss")
    assert done["state"] == "passed"


def test_post_fuel_log_gate(seeded_engine: Engine) -> None:
    make_fuel_log(seeded_engine, "r8fleetops2bad", litres_x10="0")
    seeded_engine.transition("fuel_log", "r8fleetops2bad", "checked", "boss")
    with assert_refusal("fuel_log_empty"):
        services_fleetops.post_fuel_log(seeded_engine, "r8fleetops2bad", "boss")
    make_fuel_log(seeded_engine, "r8fleetops2", registration="AB12 CDE-2")
    seeded_engine.transition("fuel_log", "r8fleetops2", "checked", "boss")
    done = services_fleetops.post_fuel_log(seeded_engine, "r8fleetops2", "boss")
    assert done["state"] == "posted"


def test_complete_licence_check_gate(seeded_engine: Engine) -> None:
    make_driver_licence_check(seeded_engine, "r8fleetops3bad", points="12")
    with assert_refusal("licence_invalid"):
        services_fleetops.complete_licence_check(seeded_engine, "r8fleetops3bad", "boss")
    make_driver_licence_check(seeded_engine, "r8fleetops3", licence_ref="LIC-77-2")
    done = services_fleetops.complete_licence_check(seeded_engine, "r8fleetops3", "boss")
    assert done["state"] == "checked"


def test_close_vehicle_service_gate(seeded_engine: Engine) -> None:
    make_vehicle_service_record(seeded_engine, "r8fleetops4bad", next_due_on="2027-01-01")
    seeded_engine.transition("vehicle_service_record", "r8fleetops4bad", "serviced", "boss")
    with assert_refusal("service_dates_unordered"):
        services_fleetops.close_vehicle_service(seeded_engine, "r8fleetops4bad", "boss")
    make_vehicle_service_record(seeded_engine, "r8fleetops4", registration="AB12 CDE-2")
    seeded_engine.transition("vehicle_service_record", "r8fleetops4", "serviced", "boss")
    done = services_fleetops.close_vehicle_service(seeded_engine, "r8fleetops4", "boss")
    assert done["state"] == "closed"
