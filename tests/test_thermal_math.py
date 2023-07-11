"""Exact-value and refusal tests for thermal arithmetic."""

from __future__ import annotations

import pytest

from solarline.errors import InputError
from solarline.thermal_math import (
    battery_thermal_window_adequacy_bp,
    cable_ampacity_derate_bp,
    cell_temperature_x10,
    cold_voc_rise_bp,
    derated_ampacity_ma,
    enclosure_airflow_m3_per_hour,
    freeze_protection_energy_wh,
    heatsink_rise_x10,
    heatwave_yield_loss_bp,
    inverter_output_after_thermal_w,
    inverter_thermal_derate_bp,
    temperature_derate_bp,
    thermal_loss_wh,
    vmp_at_temperature_mv,
    voc_at_temperature_mv,
)


def test_cell_temperature_noct_model() -> None:
    assert cell_temperature_x10(250, 800, 450) == 500
    assert cell_temperature_x10(300, 1000, 450) == 612
    assert cell_temperature_x10(200, 0, 450) == 200
    assert cell_temperature_x10(-100, 800, 450) == 150


def test_temperature_derate_above_reference_only() -> None:
    assert temperature_derate_bp(500, 40) == 1000
    assert temperature_derate_bp(250, 40) == 0
    assert temperature_derate_bp(100, 40) == 0
    assert temperature_derate_bp(500, 0) == 0


def test_hot_voltages_fall_with_cell_heat() -> None:
    assert voc_at_temperature_mv(40000, 500, 30) == 37000
    assert vmp_at_temperature_mv(34000, 500, 40) == 30600
    assert voc_at_temperature_mv(40000, 250, 30) == 40000


def test_cold_voltage_rises() -> None:
    assert voc_at_temperature_mv(40000, 0, 30) == 43000
    assert cold_voc_rise_bp(0, 30) == 750
    assert cold_voc_rise_bp(250, 30) == 0
    assert cold_voc_rise_bp(500, 30) == 0


def test_inverter_thermal_derate_ramp() -> None:
    assert inverter_thermal_derate_bp(400, 450, 650) == 0
    assert inverter_thermal_derate_bp(450, 450, 650) == 0
    assert inverter_thermal_derate_bp(550, 450, 650) == 5000
    assert inverter_thermal_derate_bp(650, 450, 650) == 10000
    assert inverter_thermal_derate_bp(700, 450, 650) == 10000


def test_inverter_output_after_thermal_derate() -> None:
    assert inverter_output_after_thermal_w(5000, 550, 450, 650) == 2500
    assert inverter_output_after_thermal_w(5000, 400, 450, 650) == 5000
    assert inverter_output_after_thermal_w(5000, 700, 450, 650) == 0


def test_cable_ampacity_derate() -> None:
    assert cable_ampacity_derate_bp(500, 300, 50) == 1000
    assert cable_ampacity_derate_bp(300, 300, 50) == 0
    assert derated_ampacity_ma(32000, 500, 300, 50) == 28800
    assert derated_ampacity_ma(32000, 200, 300, 50) == 32000


def test_battery_thermal_window_adequacy() -> None:
    assert battery_thermal_window_adequacy_bp(250, 0, 450) == 10000
    assert battery_thermal_window_adequacy_bp(0, 0, 450) == 10000
    assert battery_thermal_window_adequacy_bp(-50, 0, 450) == 5000
    assert battery_thermal_window_adequacy_bp(500, 0, 450) == 5000
    assert battery_thermal_window_adequacy_bp(600, 0, 450) == 0


def test_heatsink_rise() -> None:
    assert heatsink_rise_x10(50, 150) == 750
    assert heatsink_rise_x10(0, 150) == 0
    assert heatsink_rise_x10(10, 100) == 100


def test_enclosure_airflow() -> None:
    assert enclosure_airflow_m3_per_hour(1000, 100) == 300
    assert enclosure_airflow_m3_per_hour(500, 50) == 300
    assert enclosure_airflow_m3_per_hour(0, 100) == 0


def test_freeze_protection_energy() -> None:
    assert freeze_protection_energy_wh(200, 10, 5000) == 1000
    assert freeze_protection_energy_wh(200, 10, 10000) == 2000
    assert freeze_protection_energy_wh(200, 0, 5000) == 0


def test_heatwave_yield_loss_is_incremental() -> None:
    assert heatwave_yield_loss_bp(500, 650, 40) == 600
    assert heatwave_yield_loss_bp(650, 500, 40) == 0
    assert heatwave_yield_loss_bp(500, 500, 40) == 0


def test_thermal_loss_wh() -> None:
    assert thermal_loss_wh(10000, 500, 40) == 1000
    assert thermal_loss_wh(10000, 250, 40) == 0
    assert thermal_loss_wh(0, 500, 40) == 0


def test_cell_temperature_inputs_are_refused_out_of_range() -> None:
    with pytest.raises(InputError):
        cell_temperature_x10(700, 800, 450)
    with pytest.raises(InputError):
        cell_temperature_x10(250, 1501, 450)
    with pytest.raises(InputError):
        cell_temperature_x10(250, -1, 450)
    with pytest.raises(InputError):
        cell_temperature_x10(250, 800, 299)


def test_coefficients_are_refused_out_of_range() -> None:
    with pytest.raises(InputError):
        temperature_derate_bp(500, 201)
    with pytest.raises(InputError):
        temperature_derate_bp(500, -1)
    with pytest.raises(InputError):
        cold_voc_rise_bp(0, 500)


def test_inverted_windows_are_refused() -> None:
    with pytest.raises(InputError):
        inverter_thermal_derate_bp(500, 650, 450)
    with pytest.raises(InputError):
        inverter_thermal_derate_bp(500, 450, 450)
    with pytest.raises(InputError):
        battery_thermal_window_adequacy_bp(250, 450, 0)


def test_non_positive_equipment_values_are_refused() -> None:
    with pytest.raises(InputError):
        voc_at_temperature_mv(0, 500, 30)
    with pytest.raises(InputError):
        inverter_output_after_thermal_w(0, 550, 450, 650)
    with pytest.raises(InputError):
        enclosure_airflow_m3_per_hour(1000, 0)
    with pytest.raises(InputError):
        heatsink_rise_x10(50, 0)


def test_negative_energy_and_duty_are_refused() -> None:
    with pytest.raises(InputError):
        freeze_protection_energy_wh(-200, 10, 5000)
    with pytest.raises(InputError):
        freeze_protection_energy_wh(200, 10, 10001)
    with pytest.raises(InputError):
        thermal_loss_wh(-1, 500, 40)
