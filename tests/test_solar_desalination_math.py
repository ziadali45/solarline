"""Exact-value and refusal tests for solar desalination arithmetic."""

from solarline.solar_desalination_math import (
    annual_output_litres,
    brine_concentration_ppm,
    brine_volume_litres,
    cleaning_interval_days,
    daily_water_output_litres,
    membrane_area_dm2,
    membrane_count,
    recovery_ratio_bp,
    salt_removal_bp,
    solar_energy_needed_wh,
    specific_energy_wh_per_m3,
    storage_tank_litres,
    water_cost_cents_per_m3,
)
from tests.conftest import refuses


def test_daily_output_at_recovery() -> None:
    assert daily_water_output_litres(10_000, 4_500) == 4_500
    assert daily_water_output_litres(9_999, 3_333) == 3_332
    assert daily_water_output_litres(10_000, 0) == 0


def test_recovery_ratio_and_brine_remainder() -> None:
    assert recovery_ratio_bp(4_500, 10_000) == 4_500
    assert recovery_ratio_bp(0, 0) is None
    assert brine_volume_litres(10_000, 4_500) == 5_500
    assert brine_volume_litres(10_000, 10_000) == 0


def test_brine_concentrates_as_recovery_rises() -> None:
    assert brine_concentration_ppm(35_000, 4_500) == 63_636
    assert brine_concentration_ppm(10_000, 5_000) == 20_000
    assert brine_concentration_ppm(35_000, 0) == 35_000


def test_specific_energy_and_unknown_without_output() -> None:
    assert specific_energy_wh_per_m3(13_500, 4_500) == 3_000
    assert specific_energy_wh_per_m3(10_000, 3_000) == 3_333
    assert specific_energy_wh_per_m3(13_500, 0) is None


def test_membrane_area_and_whole_modules() -> None:
    assert membrane_area_dm2(4_500, 150) == 3_000
    assert membrane_area_dm2(4_501, 150) == 3_001
    assert membrane_count(3_000, 700) == 5
    assert membrane_count(2_800, 700) == 4


def test_solar_energy_needed_rounds_up() -> None:
    assert solar_energy_needed_wh(4_500, 3_000) == 13_500
    assert solar_energy_needed_wh(4_501, 3_000) == 13_503


def test_salt_removal_share_and_unknown() -> None:
    assert salt_removal_bp(35_000, 500) == 9_857
    assert salt_removal_bp(10_000, 333) == 9_667
    assert salt_removal_bp(0, 0) is None


def test_water_cost_per_m3_rounds_up() -> None:
    assert water_cost_cents_per_m3(9_000, 4_500) == 2_000
    assert water_cost_cents_per_m3(9_001, 4_500) == 2_001
    assert water_cost_cents_per_m3(9_000, 0) is None


def test_storage_tank_with_reserve_margin() -> None:
    assert storage_tank_litres(4_500, 20, 1_000) == 9_900
    assert storage_tank_litres(1_000, 15, 3_333) == 2_000


def test_annual_output_and_cleaning_interval() -> None:
    assert annual_output_litres(4_500, 330) == 1_485_000
    assert cleaning_interval_days(120, 3_000) == 25
    assert cleaning_interval_days(130, 3_000) == 24


def test_product_beyond_feed_is_refused() -> None:
    refuses(lambda: brine_volume_litres(10_000, 10_001))
    refuses(lambda: recovery_ratio_bp(10_001, 10_000))
    refuses(lambda: salt_removal_bp(35_000, 35_001))


def test_full_recovery_and_salt_bands_are_refused() -> None:
    refuses(lambda: brine_concentration_ppm(35_000, 10_000))
    refuses(lambda: brine_concentration_ppm(100_001, 4_500))
    refuses(lambda: daily_water_output_litres(10_000, 10_001))


def test_negative_zero_flux_and_day_counts_are_refused() -> None:
    refuses(lambda: membrane_area_dm2(4_500, 0))
    refuses(lambda: membrane_count(3_000, 0))
    refuses(lambda: solar_energy_needed_wh(-1, 3_000))
    refuses(lambda: storage_tank_litres(4_500, 301, 1_000))
    refuses(lambda: annual_output_litres(4_500, 367))
    refuses(lambda: cleaning_interval_days(0, 3_000))


def test_no_feed_and_no_operating_days_edges() -> None:
    assert daily_water_output_litres(0, 4_500) == 0
    assert annual_output_litres(4_500, 0) == 0
