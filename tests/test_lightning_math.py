"""Exact-value, boundary and refusal tests for lightning arithmetic."""

import pytest

from solarline import errors
from solarline.lightning_math import (
    expected_strikes_micro_per_year,
    lightning_risk_index_bp,
    separation_distance_mm,
    strike_collection_area_m2,
    surge_arrester_energy_rating_joules,
    surge_arrester_uc_mv,
)


def test_collection_area_for_array_block() -> None:
    # 100 m by 50 m block, 10 m tall: footprint, border, corners.
    assert strike_collection_area_m2(100_000, 50_000, 10_000) == 16_828


def test_collection_area_smaller_structure() -> None:
    assert strike_collection_area_m2(20_000, 10_000, 5_000) == 1_807


def test_collection_area_flat_structure_is_footprint() -> None:
    assert strike_collection_area_m2(10_000, 10_000, 0) == 100
    assert strike_collection_area_m2(1_000, 1_000, 0) == 1


def test_collection_area_grows_with_height() -> None:
    low = strike_collection_area_m2(20_000, 10_000, 1_000)
    high = strike_collection_area_m2(20_000, 10_000, 5_000)
    assert high > low > 200


def test_collection_area_refusals() -> None:
    with pytest.raises(errors.InputError):
        strike_collection_area_m2(0, 50_000, 10_000)
    with pytest.raises(errors.InputError) as caught:
        strike_collection_area_m2(100_000, 50_000, -1)
    assert caught.value.code == "negative_height_mm"
    with pytest.raises(errors.InputError):
        strike_collection_area_m2(100_000, 50_000, 200_001)


def test_expected_strikes_exact_value() -> None:
    # 2.00 strikes/km2/year over 16_828 m2, fully exposed.
    assert expected_strikes_micro_per_year(200, 16_828, 10_000) == 33_656


def test_expected_strikes_location_factor_discounts() -> None:
    assert expected_strikes_micro_per_year(150, 10_000, 5_000) == 7_500
    assert expected_strikes_micro_per_year(0, 16_828, 10_000) == 0
    sheltered = expected_strikes_micro_per_year(200, 16_828, 2_500)
    assert sheltered == 8_414


def test_expected_strikes_refusals() -> None:
    with pytest.raises(errors.InputError):
        expected_strikes_micro_per_year(200, 16_828, 10_001)
    with pytest.raises(errors.InputError):
        expected_strikes_micro_per_year(200, 0, 10_000)
    with pytest.raises(errors.InputError) as caught:
        expected_strikes_micro_per_year(-200, 16_828, 10_000)
    assert caught.value.code == "negative_ground_flash_density_hundredths"


def test_risk_index_above_tolerance_not_capped() -> None:
    # Expectation 3.3656 times the tolerable frequency.
    assert lightning_risk_index_bp(33_656, 10_000) == 33_656


def test_risk_index_at_and_below_tolerance() -> None:
    assert lightning_risk_index_bp(10_000, 10_000) == 10_000
    assert lightning_risk_index_bp(5_000, 10_000) == 5_000
    assert lightning_risk_index_bp(0, 10_000) == 0
    assert lightning_risk_index_bp(1, 3) == 3_333


def test_risk_index_refusals() -> None:
    with pytest.raises(errors.InputError):
        lightning_risk_index_bp(33_656, 0)
    with pytest.raises(errors.InputError) as caught:
        lightning_risk_index_bp(-1, 10_000)
    assert caught.value.code == "negative_expected_micro_per_year"


def test_arrester_uc_adds_design_margin() -> None:
    # 1500 V bus with a 25% margin needs an 1875 V rating.
    assert surge_arrester_uc_mv(1_500_000, 2_500) == 1_875_000
    assert surge_arrester_uc_mv(1_500_000, 0) == 1_500_000
    assert surge_arrester_uc_mv(1_000_000, 5_000) == 1_500_000


def test_arrester_uc_rounds_up_and_refuses() -> None:
    assert surge_arrester_uc_mv(1, 1) == 2
    with pytest.raises(errors.InputError):
        surge_arrester_uc_mv(1_500_000, 5_001)
    with pytest.raises(errors.InputError) as caught:
        surge_arrester_uc_mv(-1_500_000, 2_500)
    assert caught.value.code == "non_positive_system_voltage_mv"


def test_arrester_energy_rectangular_model() -> None:
    # 20 kA clamped at 1500 V for 20 us.
    assert surge_arrester_energy_rating_joules(20_000, 1_500_000, 20) == 600
    # 10 kA at 1000 V for a 350 us long-duration impulse.
    assert surge_arrester_energy_rating_joules(10_000, 1_000_000, 350) == 3_500


def test_arrester_energy_rounds_up_and_refuses() -> None:
    assert surge_arrester_energy_rating_joules(1, 1, 1) == 1
    with pytest.raises(errors.InputError):
        surge_arrester_energy_rating_joules(20_000, 1_500_000, 1_001)
    with pytest.raises(errors.InputError):
        surge_arrester_energy_rating_joules(-20_000, 1_500_000, 20)


def test_separation_distance_exact_values() -> None:
    # 10 m conductor, ki 0.08, half the current, through air.
    assert separation_distance_mm(10_000, 800, 5_000, 10_000) == 400
    # Same idea through masonry (km 0.5) needs a wider gap.
    assert separation_distance_mm(15_000, 600, 6_600, 5_000) == 1_188


def test_separation_distance_scales_with_length() -> None:
    assert separation_distance_mm(20_000, 800, 5_000, 10_000) == 800
    assert separation_distance_mm(10_000, 800, 10_000, 10_000) == 800


def test_separation_distance_refusals() -> None:
    with pytest.raises(errors.InputError):
        separation_distance_mm(10_000, 800, 5_000, 0)
    with pytest.raises(errors.InputError):
        separation_distance_mm(10_000, 10_001, 5_000, 10_000)
    with pytest.raises(errors.InputError) as caught:
        separation_distance_mm(-10_000, 800, 5_000, 10_000)
    assert caught.value.code == "non_positive_conductor_length_mm"
