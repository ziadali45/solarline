"""Fleet operations workflow gates assert outcomes."""

from solarline import services_fleetops
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_driver_licence_check,
    make_fuel_log,
    make_vehicle_inspection,
    make_vehicle_service_record,
)


def test_pass_vehicle_inspection_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_vehicle_inspection,
        services_fleetops.pass_vehicle_inspection,
        "vehicle_inspection",
        "r8fleetops1bad",
        "r8fleetops1",
        "vehicle_defects_open",
        "passed",
        path=("inspected",),
        bad={"defect_count": "2"},
        good={"registration": "AB12 CDE-2"},
    )


def test_post_fuel_log_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_fuel_log,
        services_fleetops.post_fuel_log,
        "fuel_log",
        "r8fleetops2bad",
        "r8fleetops2",
        "fuel_log_empty",
        "posted",
        path=("checked",),
        bad={"litres_x10": "0"},
        good={"registration": "AB12 CDE-2"},
    )


def test_complete_licence_check_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_driver_licence_check,
        services_fleetops.complete_licence_check,
        "driver_licence_check",
        "r8fleetops3bad",
        "r8fleetops3",
        "licence_invalid",
        "checked",
        path=(),
        bad={"points": "12"},
        good={"licence_ref": "LIC-77-2"},
    )


def test_close_vehicle_service_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_vehicle_service_record,
        services_fleetops.close_vehicle_service,
        "vehicle_service_record",
        "r8fleetops4bad",
        "r8fleetops4",
        "service_dates_unordered",
        "closed",
        path=("serviced",),
        bad={"next_due_on": "2027-01-01"},
        good={"registration": "AB12 CDE-2"},
    )
