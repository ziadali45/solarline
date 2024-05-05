"""Exact-value, boundary and refusal tests for microgrid arithmetic."""

from solarline.microgrid_math import (
    battery_discharge_needed_w,
    black_start_energy_wh,
    critical_load_share_bp,
    curtailment_needed_w,
    fuel_runtime_minutes,
    generation_headroom_w,
    generator_fuel_ml,
    island_autonomy_minutes,
    islanding_success_bp,
    peak_shaving_saving_cents,
    reconnection_ramp_minutes,
    renewable_share_bp,
    reserve_energy_wh,
    sheddable_load_w,
    unserved_energy_wh,
)
from tests.conftest import refuses


def test_island_autonomy_floors_partial_minute() -> None:
    assert island_autonomy_minutes(20000, 4000) == 300
    assert island_autonomy_minutes(10000, 3000) == 200
    assert island_autonomy_minutes(1000, 700) == 85
    assert island_autonomy_minutes(0, 4000) == 0
    refuses(lambda: island_autonomy_minutes(20000, 0))


def test_critical_share_and_sheddable_load() -> None:
    assert critical_load_share_bp(4000, 10000) == 4000
    assert critical_load_share_bp(0, 0) is None
    refuses(lambda: critical_load_share_bp(10001, 10000))
    assert sheddable_load_w(10000, 4000) == 6000
    assert sheddable_load_w(10000, 10000) == 0
    refuses(lambda: sheddable_load_w(10000, 10001))


def test_generation_headroom_is_signed() -> None:
    assert generation_headroom_w(12000, 10000) == 2000
    assert generation_headroom_w(10000, 10000) == 0
    assert generation_headroom_w(8000, 10000) == -2000
    refuses(lambda: generation_headroom_w(-1, 10000))


def test_battery_discharge_only_for_shortfall() -> None:
    assert battery_discharge_needed_w(10000, 8000) == 2000
    assert battery_discharge_needed_w(8000, 10000) == 0
    assert battery_discharge_needed_w(10000, 10000) == 0
    refuses(lambda: battery_discharge_needed_w(-1, 8000))


def test_reserve_energy_rounds_up() -> None:
    assert reserve_energy_wh(4000, 90) == 6000
    assert reserve_energy_wh(4001, 1) == 67
    assert reserve_energy_wh(4000, 0) == 0
    refuses(lambda: reserve_energy_wh(4000, -1))


def test_fuel_runtime_and_generator_fuel() -> None:
    assert fuel_runtime_minutes(50000, 10000) == 300
    assert fuel_runtime_minutes(1000, 700) == 85
    refuses(lambda: fuel_runtime_minutes(50000, 0))
    assert generator_fuel_ml(20000, 300, 5) == 30000
    assert generator_fuel_ml(0, 300, 5) == 0
    refuses(lambda: generator_fuel_ml(20000, 300, 0))


def test_unserved_energy_gap() -> None:
    assert unserved_energy_wh(50000, 42000) == 8000
    assert unserved_energy_wh(50000, 50000) == 0
    refuses(lambda: unserved_energy_wh(50000, 50001))


def test_islanding_success_share() -> None:
    assert islanding_success_bp(19, 20) == 9500
    assert islanding_success_bp(20, 20) == 10000
    assert islanding_success_bp(0, 0) is None
    refuses(lambda: islanding_success_bp(21, 20))


def test_black_start_energy_through_inverter() -> None:
    assert black_start_energy_wh(5000, 30, 9000) == 2778
    assert black_start_energy_wh(5000, 30, 10000) == 2500
    assert black_start_energy_wh(0, 30, 9000) == 0
    refuses(lambda: black_start_energy_wh(5000, 30, 0))


def test_curtailment_only_for_unabsorbable_excess() -> None:
    assert curtailment_needed_w(15000, 10000, 3000) == 2000
    assert curtailment_needed_w(13000, 10000, 3000) == 0
    assert curtailment_needed_w(12000, 10000, 3000) == 0
    refuses(lambda: curtailment_needed_w(15000, 10000, -1))


def test_reconnection_ramp_rounds_up() -> None:
    assert reconnection_ramp_minutes(0, 10000, 500) == 20
    assert reconnection_ramp_minutes(0, 10001, 500) == 21
    assert reconnection_ramp_minutes(5000, 5000, 500) == 0
    refuses(lambda: reconnection_ramp_minutes(5000, 4000, 500))
    refuses(lambda: reconnection_ramp_minutes(0, 10000, 0))


def test_renewable_share_of_generation() -> None:
    assert renewable_share_bp(60000, 100000) == 6000
    assert renewable_share_bp(0, 0) is None
    refuses(lambda: renewable_share_bp(100001, 100000))


def test_peak_shaving_saving() -> None:
    assert peak_shaving_saving_cents(50000, 1200) == 60000
    assert peak_shaving_saving_cents(12345, 100) == 1234
    assert peak_shaving_saving_cents(0, 1200) == 0
    refuses(lambda: peak_shaving_saving_cents(-1, 1200))


def test_reserve_and_fuel_cover_the_outage() -> None:
    # A reserve sized for five hours carries the critical load
    # for exactly those five hours, and the fuel burned carrying
    # a 20 kW load for five hours lasts five hours at 6 L/h.
    reserve_wh = reserve_energy_wh(4000, 300)
    assert reserve_wh == 20000
    assert island_autonomy_minutes(reserve_wh, 4000) == 300
    assert fuel_runtime_minutes(generator_fuel_ml(20000, 300, 5), 6000) == 300
    refuses(lambda: reserve_energy_wh(-1, 300))
