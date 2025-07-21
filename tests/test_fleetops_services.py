"""Fleet operations workflow gates assert outcomes."""

import pytest

from solarline import errors, services_fleetops
from solarline.engine import Engine
from tests.conftest import (
    make_driver_licence_check,
    make_fuel_log,
    make_vehicle_inspection,
    make_vehicle_service_record,
)


def test_pass_vehicle_inspection_gate(seeded_engine: Engine) -> None:
    make_vehicle_inspection(seeded_engine, "r8fleetops1bad", defect_count="2")
    seeded_engine.transition("vehicle_inspection", "r8fleetops1bad", "inspected", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fleetops.pass_vehicle_inspection(seeded_engine, "r8fleetops1bad", "boss")
    assert caught.value.code == "vehicle_defects_open"
    make_vehicle_inspection(seeded_engine, "r8fleetops1", registration="AB12 CDE-2")
    seeded_engine.transition("vehicle_inspection", "r8fleetops1", "inspected", "boss")
    done = services_fleetops.pass_vehicle_inspection(seeded_engine, "r8fleetops1", "boss")
    assert done["state"] == "passed"


def test_post_fuel_log_gate(seeded_engine: Engine) -> None:
    make_fuel_log(seeded_engine, "r8fleetops2bad", litres_x10="0")
    seeded_engine.transition("fuel_log", "r8fleetops2bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fleetops.post_fuel_log(seeded_engine, "r8fleetops2bad", "boss")
    assert caught.value.code == "fuel_log_empty"
    make_fuel_log(seeded_engine, "r8fleetops2", registration="AB12 CDE-2")
    seeded_engine.transition("fuel_log", "r8fleetops2", "checked", "boss")
    done = services_fleetops.post_fuel_log(seeded_engine, "r8fleetops2", "boss")
    assert done["state"] == "posted"


def test_complete_licence_check_gate(seeded_engine: Engine) -> None:
    make_driver_licence_check(seeded_engine, "r8fleetops3bad", points="12")
    with pytest.raises(errors.RefusalError) as caught:
        services_fleetops.complete_licence_check(seeded_engine, "r8fleetops3bad", "boss")
    assert caught.value.code == "licence_invalid"
    make_driver_licence_check(seeded_engine, "r8fleetops3", licence_ref="LIC-77-2")
    done = services_fleetops.complete_licence_check(seeded_engine, "r8fleetops3", "boss")
    assert done["state"] == "checked"


def test_close_vehicle_service_gate(seeded_engine: Engine) -> None:
    make_vehicle_service_record(seeded_engine, "r8fleetops4bad", next_due_on="2027-01-01")
    seeded_engine.transition("vehicle_service_record", "r8fleetops4bad", "serviced", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_fleetops.close_vehicle_service(seeded_engine, "r8fleetops4bad", "boss")
    assert caught.value.code == "service_dates_unordered"
    make_vehicle_service_record(seeded_engine, "r8fleetops4", registration="AB12 CDE-2")
    seeded_engine.transition("vehicle_service_record", "r8fleetops4", "serviced", "boss")
    done = services_fleetops.close_vehicle_service(seeded_engine, "r8fleetops4", "boss")
    assert done["state"] == "closed"
