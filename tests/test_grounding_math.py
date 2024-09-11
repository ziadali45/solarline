"""Exact-value, boundary and refusal tests for earthing arithmetic."""

import pytest

from solarline import errors
from solarline.grounding_math import (
    conductor_mass_grams,
    earth_electrode_resistance_milliohms,
    next_standard_conductor_mm2,
    parallel_electrodes_resistance_milliohms,
    required_conductor_area_mm2_hundredths,
    touch_voltage_mv,
)


def test_single_rod_resistance_exact_value() -> None:
    # 100 ohm-m soil, 3 m rod of 16 mm diameter: near 16 ohms.
    # Exact quotient is 16233.76... milliohms; safety rounds up.
    assert earth_electrode_resistance_milliohms(100, 3_000, 16) == 16_234


def test_longer_rod_in_better_soil_resists_less() -> None:
    assert earth_electrode_resistance_milliohms(50, 6_000, 20) == 4_099
    assert earth_electrode_resistance_milliohms(200, 3_000, 16) == 32_468


def test_rod_inputs_outside_model_band_refused() -> None:
    with pytest.raises(errors.InputError):
        earth_electrode_resistance_milliohms(0, 3_000, 16)
    with pytest.raises(errors.InputError):
        earth_electrode_resistance_milliohms(100, 499, 16)
    with pytest.raises(errors.InputError):
        earth_electrode_resistance_milliohms(100, 3_000, 7)
    with pytest.raises(errors.InputError) as caught:
        earth_electrode_resistance_milliohms(-100, 3_000, 16)
    assert caught.value.code == "non_positive_soil_resistivity_ohm_m"


def test_parallel_rods_with_utilisation_discount() -> None:
    assert parallel_electrodes_resistance_milliohms(16_234, 4, 8_000) == 5_074
    assert parallel_electrodes_resistance_milliohms(16_234, 1, 10_000) == 16_234
    assert parallel_electrodes_resistance_milliohms(10_000, 2, 10_000) == 5_000


def test_parallel_rods_refuse_impossible_utilisation() -> None:
    with pytest.raises(errors.InputError):
        parallel_electrodes_resistance_milliohms(16_234, 4, 10_001)
    with pytest.raises(errors.InputError):
        parallel_electrodes_resistance_milliohms(16_234, 0, 8_000)
    with pytest.raises(errors.InputError) as caught:
        parallel_electrodes_resistance_milliohms(-1, 4, 8_000)
    assert caught.value.code == "non_positive_single_electrode_milliohms"


def test_adiabatic_area_for_copper_fault() -> None:
    # 10 kA for one second in copper (k=143): 69.94 mm2.
    assert required_conductor_area_mm2_hundredths(10_000, 1_000, 143) == 6_994


def test_adiabatic_area_scales_with_material_and_time() -> None:
    assert required_conductor_area_mm2_hundredths(5_000, 500, 94) == 3_762
    assert required_conductor_area_mm2_hundredths(20_000, 200, 52) == 17_201
    shorter = required_conductor_area_mm2_hundredths(10_000, 250, 143)
    assert shorter < required_conductor_area_mm2_hundredths(10_000, 1_000, 143)


def test_adiabatic_area_refusals() -> None:
    with pytest.raises(errors.InputError):
        required_conductor_area_mm2_hundredths(0, 1_000, 143)
    with pytest.raises(errors.InputError):
        required_conductor_area_mm2_hundredths(10_000, 10_001, 143)
    with pytest.raises(errors.InputError) as caught:
        required_conductor_area_mm2_hundredths(-10_000, 1_000, 143)
    assert caught.value.code == "non_positive_fault_current_a"


def test_next_standard_size_steps_up() -> None:
    assert next_standard_conductor_mm2(6_994) == 70
    assert next_standard_conductor_mm2(1_601) == 25
    assert next_standard_conductor_mm2(17_201) == 185


def test_next_standard_size_exact_fit_stays() -> None:
    assert next_standard_conductor_mm2(7_000) == 70
    assert next_standard_conductor_mm2(1_600) == 16
    assert next_standard_conductor_mm2(30_000) == 300
    assert next_standard_conductor_mm2(1) == 16


def test_next_standard_size_beyond_range_refused() -> None:
    with pytest.raises(errors.InputError):
        next_standard_conductor_mm2(30_001)
    with pytest.raises(errors.InputError):
        next_standard_conductor_mm2(0)
    with pytest.raises(errors.InputError):
        next_standard_conductor_mm2(-700)


def test_touch_voltage_fraction_of_earth_rise() -> None:
    # 100 A through 10 ohms is a 1000 V rise; a quarter is touched.
    assert touch_voltage_mv(100, 10_000, 2_500) == 250_000
    assert touch_voltage_mv(250, 16_234, 10_000) == 4_058_500


def test_touch_voltage_zero_fault_and_rounding() -> None:
    assert touch_voltage_mv(0, 10_000, 2_500) == 0
    assert touch_voltage_mv(1, 1, 1) == 1
    assert touch_voltage_mv(100, 10_000, 0) == 0


def test_touch_voltage_refusals_carry_stable_codes() -> None:
    with pytest.raises(errors.InputError) as caught:
        touch_voltage_mv(-100, 10_000, 2_500)
    assert caught.value.code == "negative_fault_current_a"
    with pytest.raises(errors.InputError):
        touch_voltage_mv(100, 0, 2_500)
    with pytest.raises(errors.InputError):
        touch_voltage_mv(100, 10_000, 10_001)


def test_conductor_mass_from_geometry() -> None:
    # 10 m of 70 mm2 copper at 8.96 g/cm3.
    assert conductor_mass_grams(10_000, 7_000, 896) == 6_272
    # 5 m of 25 mm2 aluminium at 2.70 g/cm3.
    assert conductor_mass_grams(5_000, 2_500, 270) == 338
    assert conductor_mass_grams(1, 100, 896) == 1
    assert conductor_mass_grams(20_000, 7_000, 896) == 12_544


def test_conductor_mass_refusals() -> None:
    with pytest.raises(errors.InputError):
        conductor_mass_grams(0, 7_000, 896)
    with pytest.raises(errors.InputError):
        conductor_mass_grams(10_000, -7_000, 896)
    with pytest.raises(errors.InputError) as caught:
        conductor_mass_grams(10_000, 7_000, -896)
    assert caught.value.code == "non_positive_density_g_per_cm3_hundredths"
