"""Exact-value and refusal tests for battery dispatch arithmetic."""

from __future__ import annotations

import pytest

from solarline.dispatch_math import (
    autonomy_hours_x10,
    autonomy_with_degradation_hours_x10,
    charge_from_surplus_wh,
    degradation_cost_cents_per_kwh,
    discharge_to_load_wh,
    equivalent_full_cycles_x100,
    export_after_battery_wh,
    grid_import_after_battery_wh,
    headroom_wh,
    optimal_reserve_wh,
    peak_shaving_wh,
    reserve_floor_wh,
    round_trip_loss_wh,
    round_trip_output_wh,
    solar_fraction_bp,
    state_of_charge_bp,
    time_to_full_minutes,
    usable_above_reserve_wh,
)
from solarline.errors import InputError


def test_charge_from_surplus_takes_tightest_bound() -> None:
    assert charge_from_surplus_wh(5000, 3000, 4000) == 3000
    assert charge_from_surplus_wh(2000, 3000, 4000) == 2000
    assert charge_from_surplus_wh(5000, 3000, 1000) == 1000
    assert charge_from_surplus_wh(0, 3000, 4000) == 0


def test_discharge_to_load_takes_tightest_bound() -> None:
    assert discharge_to_load_wh(5000, 8000, 3000) == 3000
    assert discharge_to_load_wh(2000, 8000, 3000) == 2000
    assert discharge_to_load_wh(5000, 1000, 3000) == 1000


def test_reserve_floor_and_usable_above_it() -> None:
    assert reserve_floor_wh(10000, 2000) == 2000
    assert reserve_floor_wh(10000, 0) == 0
    assert usable_above_reserve_wh(8000, 10000, 2000) == 6000
    assert usable_above_reserve_wh(2000, 10000, 2000) == 0
    assert usable_above_reserve_wh(1000, 10000, 2000) == 0


def test_peak_shaving_energy() -> None:
    assert peak_shaving_wh(8000, 5000, 30) == 1500
    assert peak_shaving_wh(8000, 5000, 60) == 3000
    assert peak_shaving_wh(4000, 5000, 30) == 0
    assert peak_shaving_wh(5000, 5000, 30) == 0


def test_grid_import_after_battery() -> None:
    assert grid_import_after_battery_wh(10000, 4000, 3000) == 3000
    assert grid_import_after_battery_wh(5000, 4000, 3000) == 0
    assert grid_import_after_battery_wh(0, 0, 0) == 0


def test_export_after_battery() -> None:
    assert export_after_battery_wh(10000, 4000, 3000) == 3000
    assert export_after_battery_wh(5000, 4000, 3000) == 0
    assert export_after_battery_wh(0, 0, 0) == 0


def test_equivalent_full_cycles() -> None:
    assert equivalent_full_cycles_x100(250000, 10000) == 2500
    assert equivalent_full_cycles_x100(5000, 10000) == 50
    assert equivalent_full_cycles_x100(0, 10000) == 0


def test_degradation_cost_per_kwh() -> None:
    assert degradation_cost_cents_per_kwh(500000, 10000, 4000) == 12
    assert degradation_cost_cents_per_kwh(0, 10000, 4000) == 0


def test_optimal_reserve_for_outage() -> None:
    assert optimal_reserve_wh(4, 500, 10000) == 2000
    assert optimal_reserve_wh(0, 500, 10000) == 0
    assert optimal_reserve_wh(20, 500, 10000) == 10000


def test_solar_fraction_and_unknown() -> None:
    assert solar_fraction_bp(6000, 10000) == 6000
    assert solar_fraction_bp(10000, 10000) == 10000
    assert solar_fraction_bp(0, 0) is None


def test_autonomy_hours_and_unknown() -> None:
    assert autonomy_hours_x10(5000, 400) == 125
    assert autonomy_hours_x10(0, 400) == 0
    assert autonomy_hours_x10(5000, 0) is None


def test_autonomy_with_degradation_and_reserve() -> None:
    assert autonomy_with_degradation_hours_x10(10000, 2000, 2500, 500) == 120
    assert autonomy_with_degradation_hours_x10(10000, 0, 0, 500) == 200
    assert autonomy_with_degradation_hours_x10(10000, 10000, 2500, 500) == 0
    assert autonomy_with_degradation_hours_x10(10000, 2000, 2500, 0) is None


def test_round_trip_loss_and_output() -> None:
    assert round_trip_loss_wh(10000, 9000) == 1000
    assert round_trip_output_wh(10000, 9000) == 9000
    assert round_trip_loss_wh(10000, 10000) == 0
    assert round_trip_output_wh(10000, 0) == 0


def test_state_of_charge_and_headroom() -> None:
    assert state_of_charge_bp(7500, 10000) == 7500
    assert state_of_charge_bp(10000, 10000) == 10000
    assert state_of_charge_bp(0, 10000) == 0
    assert headroom_wh(7500, 10000) == 2500
    assert headroom_wh(10000, 10000) == 0


def test_time_to_full_and_unknown() -> None:
    assert time_to_full_minutes(3000, 2000) == 90
    assert time_to_full_minutes(0, 2000) == 0
    assert time_to_full_minutes(3000, 0) is None


def test_negative_flows_are_refused() -> None:
    with pytest.raises(InputError):
        charge_from_surplus_wh(-1, 3000, 4000)
    with pytest.raises(InputError):
        discharge_to_load_wh(5000, -1, 3000)
    with pytest.raises(InputError):
        grid_import_after_battery_wh(10000, -1, 3000)
    with pytest.raises(InputError):
        export_after_battery_wh(10000, 4000, -1)


def test_stored_beyond_capacity_is_refused() -> None:
    with pytest.raises(InputError):
        state_of_charge_bp(11000, 10000)
    with pytest.raises(InputError):
        headroom_wh(11000, 10000)
    with pytest.raises(InputError):
        usable_above_reserve_wh(11000, 10000, 2000)
    with pytest.raises(InputError):
        state_of_charge_bp(0, 0)


def test_reserve_beyond_capacity_is_refused() -> None:
    with pytest.raises(InputError):
        optimal_reserve_wh(30, 500, 10000)
    with pytest.raises(InputError):
        reserve_floor_wh(10000, 10001)
    with pytest.raises(InputError):
        reserve_floor_wh(0, 2000)


def test_share_and_efficiency_bounds_are_refused() -> None:
    with pytest.raises(InputError):
        solar_fraction_bp(11000, 10000)
    with pytest.raises(InputError):
        round_trip_loss_wh(10000, 10001)
    with pytest.raises(InputError):
        equivalent_full_cycles_x100(250000, 0)
    with pytest.raises(InputError):
        degradation_cost_cents_per_kwh(500000, 10000, 0)
