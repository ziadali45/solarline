"""Exact-value, boundary and refusal tests for cable arithmetic."""

import pytest

from solarline.cable_math import (
    ac_three_phase_drop_mv,
    cable_loss_wh,
    conduit_fill_bp,
    dc_pair_loss_wh,
    earth_conductor_mm2,
    insulation_test_voltage_v,
    parallel_run_current_ma,
    required_conductor_mm2,
    temperature_correction_factor_bp,
    termination_torque_adequacy_bp,
    tray_loading_g_per_m,
    voltage_drop_mv,
)
from solarline.errors import InputError


def test_voltage_drop_round_trip() -> None:
    assert voltage_drop_mv(10, 10000, 5) == 1000
    assert voltage_drop_mv(0, 10000, 5) == 0
    assert voltage_drop_mv(10, 0, 5) == 0


def test_voltage_drop_refuses_negative_inputs() -> None:
    with pytest.raises(InputError):
        voltage_drop_mv(-1, 10000, 5)
    with pytest.raises(InputError):
        voltage_drop_mv(10, -1, 5)
    with pytest.raises(InputError):
        voltage_drop_mv(10, 10000, -1)


def test_cable_loss_energy() -> None:
    assert cable_loss_wh(10, 10000, 5, 5) == 50
    assert cable_loss_wh(10, 10000, 5, 0) == 0
    with pytest.raises(InputError):
        cable_loss_wh(10, 10000, 5, -1)


def test_required_conductor_rounds_up() -> None:
    assert required_conductor_mm2(10, 10000, 1000, 175) == 4
    assert required_conductor_mm2(10, 10000, 500, 175) == 7


def test_required_conductor_refuses_zero_limits() -> None:
    with pytest.raises(InputError):
        required_conductor_mm2(0, 10000, 1000, 175)
    with pytest.raises(InputError):
        required_conductor_mm2(10, 10000, 0, 175)
    with pytest.raises(InputError):
        required_conductor_mm2(10, 10000, 1000, 0)


def test_parallel_run_sharing_rounds_up() -> None:
    assert parallel_run_current_ma(10001, 3) == 3334
    assert parallel_run_current_ma(9000, 3) == 3000
    assert parallel_run_current_ma(0, 3) == 0
    with pytest.raises(InputError):
        parallel_run_current_ma(9000, 0)


def test_conduit_fill_and_overfill_refusal() -> None:
    assert conduit_fill_bp(300, 1000) == 3000
    assert conduit_fill_bp(1000, 1000) == 10000
    assert conduit_fill_bp(0, 1000) == 0
    with pytest.raises(InputError):
        conduit_fill_bp(1001, 1000)
    with pytest.raises(InputError):
        conduit_fill_bp(300, 0)


def test_tray_loading() -> None:
    assert tray_loading_g_per_m(50, 20) == 2500
    assert tray_loading_g_per_m(0, 20) == 0
    with pytest.raises(InputError):
        tray_loading_g_per_m(50, 0)
    with pytest.raises(InputError):
        tray_loading_g_per_m(-1, 20)


def test_termination_torque_adequacy_keeps_over_torque() -> None:
    assert termination_torque_adequacy_bp(45, 50) == 9000
    assert termination_torque_adequacy_bp(50, 50) == 10000
    assert termination_torque_adequacy_bp(60, 50) == 12000
    with pytest.raises(InputError):
        termination_torque_adequacy_bp(45, 0)


def test_insulation_test_voltage() -> None:
    assert insulation_test_voltage_v(1000) == 3000
    assert insulation_test_voltage_v(10000) == 21000
    with pytest.raises(InputError):
        insulation_test_voltage_v(0)
    with pytest.raises(InputError):
        insulation_test_voltage_v(10001)


def test_earth_conductor_stepped_rule_boundaries() -> None:
    assert earth_conductor_mm2(10) == 10
    assert earth_conductor_mm2(16) == 16
    assert earth_conductor_mm2(25) == 16
    assert earth_conductor_mm2(35) == 16
    assert earth_conductor_mm2(50) == 25
    assert earth_conductor_mm2(51) == 26
    with pytest.raises(InputError):
        earth_conductor_mm2(0)


def test_dc_pair_loss() -> None:
    assert dc_pair_loss_wh(1000, 10000, 5) == 50
    assert dc_pair_loss_wh(0, 10000, 5) == 0
    with pytest.raises(InputError):
        dc_pair_loss_wh(-1, 10000, 5)


def test_ac_three_phase_drop() -> None:
    assert ac_three_phase_drop_mv(10, 10000, 5, 10000) == 866
    assert ac_three_phase_drop_mv(10, 10000, 5, 8000) == 692
    assert ac_three_phase_drop_mv(10, 10000, 5, 0) == 0
    with pytest.raises(InputError):
        ac_three_phase_drop_mv(10, 10000, 5, 10001)


def test_temperature_correction_factor() -> None:
    assert temperature_correction_factor_bp(45, 30, 50) == 9250
    assert temperature_correction_factor_bp(30, 30, 50) == 10000
    assert temperature_correction_factor_bp(20, 30, 50) == 10000
    assert temperature_correction_factor_bp(-40, 30, 50) == 10000


def test_temperature_correction_refusals() -> None:
    with pytest.raises(InputError):
        temperature_correction_factor_bp(101, 30, 50)
    with pytest.raises(InputError):
        temperature_correction_factor_bp(-41, 30, 50)
    with pytest.raises(InputError):
        temperature_correction_factor_bp(45, 30, 1000)
    with pytest.raises(InputError):
        temperature_correction_factor_bp(45, -1, 50)
