"""Exact-value, boundary and refusal tests for inverter arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.inverter_math import (
    clipping_energy_wh,
    efficiency_at_load_bp,
    export_limit_headroom_w,
    fan_derated_output_w,
    firmware_update_downtime_minutes,
    mppt_window_adequacy_bp,
    night_tare_wh,
    oversizing_headroom_w,
    power_factor_correction_kvar_x10,
    reactive_power_kvar_x10,
    standby_consumption_wh,
    start_voltage_margin_v,
)


def test_clipping_energy() -> None:
    assert clipping_energy_wh(6000, 5000, 500, 5000) == 2500
    assert clipping_energy_wh(5000, 5000, 500, 5000) == 0
    assert clipping_energy_wh(4000, 5000, 500, 5000) == 0
    assert clipping_energy_wh(6000, 5000, 0, 5000) == 0


def test_clipping_refusals() -> None:
    with pytest.raises(InputError):
        clipping_energy_wh(0, 5000, 500, 5000)
    with pytest.raises(InputError):
        clipping_energy_wh(6000, 5000, 500, 10001)
    with pytest.raises(InputError):
        clipping_energy_wh(6000, 5000, -1, 5000)


def test_oversizing_headroom_is_signed() -> None:
    assert oversizing_headroom_w(5000, 4000) == 1000
    assert oversizing_headroom_w(5000, 5000) == 0
    assert oversizing_headroom_w(5000, 6000) == -1000
    with pytest.raises(InputError):
        oversizing_headroom_w(0, 4000)


def test_mppt_window_adequacy() -> None:
    assert mppt_window_adequacy_bp(400, 200, 600) == 5000
    assert mppt_window_adequacy_bp(200, 200, 600) == 0
    assert mppt_window_adequacy_bp(600, 200, 600) == 0
    assert mppt_window_adequacy_bp(700, 200, 600) == -2500


def test_mppt_window_refusals() -> None:
    with pytest.raises(InputError):
        mppt_window_adequacy_bp(400, 600, 200)
    with pytest.raises(InputError):
        mppt_window_adequacy_bp(400, 200, 200)
    with pytest.raises(InputError):
        mppt_window_adequacy_bp(0, 200, 600)


def test_start_voltage_margin_is_signed() -> None:
    assert start_voltage_margin_v(150, 120) == 30
    assert start_voltage_margin_v(120, 120) == 0
    assert start_voltage_margin_v(100, 120) == -20
    with pytest.raises(InputError):
        start_voltage_margin_v(150, 0)


def test_efficiency_curve_points_and_interpolation() -> None:
    assert efficiency_at_load_bp(0) == 0
    assert efficiency_at_load_bp(500) == 8500
    assert efficiency_at_load_bp(750) == 8850
    assert efficiency_at_load_bp(1000) == 9200
    assert efficiency_at_load_bp(3750) == 9675
    assert efficiency_at_load_bp(5000) == 9750
    assert efficiency_at_load_bp(10000) == 9600


def test_efficiency_refuses_out_of_range_load() -> None:
    with pytest.raises(InputError):
        efficiency_at_load_bp(-1)
    with pytest.raises(InputError):
        efficiency_at_load_bp(10001)


def test_standby_and_night_tare() -> None:
    assert standby_consumption_wh(5, 24) == 120
    assert standby_consumption_wh(0, 24) == 0
    assert night_tare_wh(8, 125) == 100
    assert night_tare_wh(8, 0) == 0
    with pytest.raises(InputError):
        standby_consumption_wh(5, -1)
    with pytest.raises(InputError):
        night_tare_wh(-1, 125)


def test_fan_derated_output() -> None:
    assert fan_derated_output_w(5000, 55, 45, 100) == 4500
    assert fan_derated_output_w(5000, 45, 45, 100) == 5000
    assert fan_derated_output_w(5000, 40, 45, 100) == 5000


def test_fan_derating_refusals() -> None:
    with pytest.raises(InputError):
        fan_derated_output_w(5000, 100, 45, 200)
    with pytest.raises(InputError):
        fan_derated_output_w(5000, 101, 45, 100)
    with pytest.raises(InputError):
        fan_derated_output_w(0, 55, 45, 100)


def test_reactive_power_triangle() -> None:
    assert reactive_power_kvar_x10(50, 30) == 40
    assert reactive_power_kvar_x10(50, 50) == 0
    assert reactive_power_kvar_x10(0, 0) == 0
    with pytest.raises(InputError):
        reactive_power_kvar_x10(30, 50)
    with pytest.raises(InputError):
        reactive_power_kvar_x10(-1, 0)


def test_power_factor_correction() -> None:
    assert power_factor_correction_kvar_x10(100, 8000, 10000) == 75
    assert power_factor_correction_kvar_x10(100, 8000, 8000) == 0
    assert power_factor_correction_kvar_x10(0, 8000, 10000) == 0


def test_power_factor_correction_refusals() -> None:
    with pytest.raises(InputError):
        power_factor_correction_kvar_x10(100, 9000, 8000)
    with pytest.raises(InputError):
        power_factor_correction_kvar_x10(100, 0, 8000)
    with pytest.raises(InputError):
        power_factor_correction_kvar_x10(100, 8000, 10001)


def test_export_limit_headroom_is_signed() -> None:
    assert export_limit_headroom_w(5000, 4200) == 800
    assert export_limit_headroom_w(5000, 5000) == 0
    assert export_limit_headroom_w(5000, 5300) == -300
    with pytest.raises(InputError):
        export_limit_headroom_w(0, 4200)
    with pytest.raises(InputError):
        export_limit_headroom_w(5000, -1)


def test_firmware_update_downtime_rounds_up() -> None:
    assert firmware_update_downtime_minutes(120, 50, 5) == 8
    assert firmware_update_downtime_minutes(100, 50, 0) == 2
    assert firmware_update_downtime_minutes(1, 50, 0) == 1
    with pytest.raises(InputError):
        firmware_update_downtime_minutes(0, 50, 5)
    with pytest.raises(InputError):
        firmware_update_downtime_minutes(120, 0, 5)
