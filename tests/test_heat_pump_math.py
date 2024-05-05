"""Exact-value, boundary and refusal tests for heat pump arithmetic."""

from solarline.heat_pump_math import (
    aux_heater_share_bp,
    backup_heat_wh,
    buffer_tank_wh,
    cop_x100,
    degree_day_heat_wh,
    derated_capacity_w,
    electricity_for_heat_wh,
    flow_rate_litres_per_hour_x10,
    grid_electricity_wh,
    heat_output_wh,
    net_heat_after_defrost_wh,
    pv_array_w_for_load,
    pv_coverage_bp,
    running_cost_cents,
    saving_vs_boiler_cents,
)
from tests.conftest import refuses


def test_heat_output_and_electricity_for_heat() -> None:
    assert heat_output_wh(10000, 350) == 35000
    assert heat_output_wh(3333, 310) == 10332
    refuses(lambda: heat_output_wh(10000, 0))
    refuses(lambda: heat_output_wh(10000, 2001))
    assert electricity_for_heat_wh(35000, 350) == 10000
    assert electricity_for_heat_wh(35001, 350) == 10001
    refuses(lambda: electricity_for_heat_wh(-1, 350))


def test_measured_cop_below_and_above_one() -> None:
    assert cop_x100(34000, 10000) == 340
    assert cop_x100(8000, 10000) == 80
    assert cop_x100(5000, 0) is None
    refuses(lambda: cop_x100(5000, -1))


def test_degree_day_heat_demand() -> None:
    assert degree_day_heat_wh(250, 2000) == 12000000
    assert degree_day_heat_wh(250, 0) == 0
    refuses(lambda: degree_day_heat_wh(0, 2000))


def test_pv_coverage_and_grid_electricity() -> None:
    assert pv_coverage_bp(6000, 15000) == 4000
    assert pv_coverage_bp(0, 0) is None
    refuses(lambda: pv_coverage_bp(15001, 15000))
    assert grid_electricity_wh(15000, 6000) == 9000
    assert grid_electricity_wh(15000, 15000) == 0
    refuses(lambda: grid_electricity_wh(15000, 15001))


def test_running_cost_prices_kilowatt_hours() -> None:
    assert running_cost_cents(15000, 30) == 450
    assert running_cost_cents(12345, 33) == 407
    refuses(lambda: running_cost_cents(15000, -1))


def test_saving_vs_boiler_is_signed() -> None:
    # 12 MWh of heat: 4 MWh of electricity at 30c is 120000c;
    # gas at 90% efficiency and 12c costs 160000c, at 8c 106666c.
    assert saving_vs_boiler_cents(12000000, 300, 30, 9000, 12) == 40000
    assert saving_vs_boiler_cents(12000000, 300, 30, 9000, 8) == -13334
    refuses(lambda: saving_vs_boiler_cents(12000000, 300, 30, 0, 12))
    refuses(lambda: saving_vs_boiler_cents(12000000, 0, 30, 9000, 12))


def test_backup_heat_only_for_shortfall() -> None:
    assert backup_heat_wh(12000, 8000, 5) == 20000
    assert backup_heat_wh(8000, 12000, 5) == 0
    assert backup_heat_wh(10000, 10000, 5) == 0
    refuses(lambda: backup_heat_wh(12000, 8000, 0))


def test_derated_capacity_at_design_temperature() -> None:
    assert derated_capacity_w(10000, 7, -3, 200) == 8000
    assert derated_capacity_w(10000, 7, 7, 200) == 10000
    refuses(lambda: derated_capacity_w(10000, 7, 8, 200))
    refuses(lambda: derated_capacity_w(10000, 7, -43, 200))
    refuses(lambda: derated_capacity_w(10000, 61, 7, 200))


def test_net_heat_after_defrost() -> None:
    assert net_heat_after_defrost_wh(100000, 500) == 95000
    assert net_heat_after_defrost_wh(100000, 0) == 100000
    assert net_heat_after_defrost_wh(100000, 10000) == 0
    refuses(lambda: net_heat_after_defrost_wh(100000, 10001))


def test_buffer_tank_storage() -> None:
    assert buffer_tank_wh(500, 100) == 5815
    assert buffer_tank_wh(200, 50) == 1163
    refuses(lambda: buffer_tank_wh(0, 100))
    refuses(lambda: buffer_tank_wh(500, 0))


def test_flow_rate_for_temperature_drop() -> None:
    assert flow_rate_litres_per_hour_x10(10000, 50) == 17196
    assert flow_rate_litres_per_hour_x10(0, 50) == 0
    refuses(lambda: flow_rate_litres_per_hour_x10(10000, 0))


def test_pv_array_sized_to_load() -> None:
    assert pv_array_w_for_load(4000000, 1100) == 3637
    assert pv_array_w_for_load(3300000, 1100) == 3000
    refuses(lambda: pv_array_w_for_load(4000000, 0))


def test_aux_heater_share_of_heat() -> None:
    assert aux_heater_share_bp(5000, 100000) == 500
    assert aux_heater_share_bp(0, 100000) == 0
    assert aux_heater_share_bp(0, 0) is None
    refuses(lambda: aux_heater_share_bp(100001, 100000))


def test_seasonal_figures_round_trip() -> None:
    # Degree-day demand at SCOP 3.00 needs 4 MWh of electricity,
    # and that electricity at the same COP returns the demand.
    heat_wh = degree_day_heat_wh(250, 2000)
    electricity_wh = electricity_for_heat_wh(heat_wh, 300)
    assert electricity_wh == 4000000
    assert heat_output_wh(electricity_wh, 300) == heat_wh
    assert cop_x100(heat_wh, electricity_wh) == 300
    refuses(lambda: heat_output_wh(-1, 350))
