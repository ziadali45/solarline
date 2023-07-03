"""Battery usable energy, cycles and health arithmetic."""

from solarline.battery_math import (
    autonomy_hours,
    charge_time_minutes,
    cycles_used,
    remaining_cycles,
    round_trip_wh,
    state_of_health_bp,
    usable_wh,
)


def test_usable_and_autonomy() -> None:
    assert usable_wh(10240, 9000) == 9216
    assert autonomy_hours(9216, 1000) == 9


def test_round_trip_and_cycles() -> None:
    assert round_trip_wh(10000, 9200) == 9200
    assert cycles_used(921600, 9216) == 100
    assert remaining_cycles(6000, 921600, 9216) == 5900
    assert remaining_cycles(50, 921600, 9216) == 0


def test_health_and_charge_time() -> None:
    assert state_of_health_bp(9216, 10240) == 9000
    assert charge_time_minutes(5000, 2500) == 120
    assert charge_time_minutes(5001, 2500) == 121
