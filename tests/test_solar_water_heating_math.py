"""Exact-value and refusal tests for solar water heating arithmetic."""

from solarline.solar_water_heating_math import (
    annual_solar_yield_wh,
    backup_cost_cents,
    backup_energy_wh,
    collector_area_dm2,
    collector_yield_per_dm2_wh,
    daily_hot_water_energy_wh,
    freeze_protection_glycol_litres,
    lifetime_net_saving_cents,
    payback_months,
    required_backup_power_w,
    solar_fraction_bp,
    specific_collector_cost_cents_per_dm2,
    tank_volume_litres,
)
from tests.conftest import refuses


def test_daily_energy_scales_with_litres_and_lift() -> None:
    assert daily_hot_water_energy_wh(200, 400) == 9_304
    assert daily_hot_water_energy_wh(150, 350) == 6_105
    assert daily_hot_water_energy_wh(0, 400) == 0


def test_collector_area_rounds_up_to_whole_dm2() -> None:
    assert collector_area_dm2(9_304, 5_000, 5_000) == 373
    assert collector_area_dm2(10_000, 4_000, 4_500) == 556
    assert collector_area_dm2(0, 5_000, 5_000) == 0


def test_tank_volume_for_autonomy_never_short() -> None:
    assert tank_volume_litres(200, 15) == 300
    assert tank_volume_litres(201, 15) == 302
    assert tank_volume_litres(200, 0) == 0


def test_solar_fraction_and_backup_share_the_load() -> None:
    assert solar_fraction_bp(7_000, 10_000) == 7_000
    assert solar_fraction_bp(0, 0) is None
    assert backup_energy_wh(10_000, 7_000) == 3_000
    assert backup_energy_wh(10_000, 10_000) == 0


def test_backup_cost_rounds_up_started_kwh() -> None:
    assert backup_cost_cents(3_000, 30) == 90
    assert backup_cost_cents(1_501, 30) == 46
    assert backup_cost_cents(0, 30) == 0


def test_annual_yield_and_density() -> None:
    assert annual_solar_yield_wh(400, 5_000, 5_000, 365) == 3_650_000
    assert annual_solar_yield_wh(333, 4_321, 4_567, 300) == 1_971_427
    assert collector_yield_per_dm2_wh(365_000, 400) == 912
    assert collector_yield_per_dm2_wh(365_000, 0) is None


def test_glycol_mix_rounds_up() -> None:
    assert freeze_protection_glycol_litres(80, 4_000) == 32
    assert freeze_protection_glycol_litres(81, 3_333) == 27


def test_payback_months_and_unknown_without_saving() -> None:
    assert payback_months(120_000, 10_000) == 12
    assert payback_months(120_001, 10_000) == 13
    assert payback_months(120_000, 0) is None


def test_lifetime_saving_stays_signed_after_upkeep() -> None:
    assert lifetime_net_saving_cents(50_000, 5_000, 20) == 900_000
    assert lifetime_net_saving_cents(4_000, 5_000, 20) == -20_000


def test_specific_cost_and_backup_power() -> None:
    assert specific_collector_cost_cents_per_dm2(400_001, 400) == 1_000
    assert specific_collector_cost_cents_per_dm2(400_000, 0) is None
    assert required_backup_power_w(3_000, 2) == 1_500
    assert required_backup_power_w(3_001, 2) == 1_501


def test_solar_above_load_is_refused() -> None:
    refuses(lambda: backup_energy_wh(10_000, 10_001))
    refuses(lambda: solar_fraction_bp(10_001, 10_000))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: daily_hot_water_energy_wh(-1, 400))
    refuses(lambda: daily_hot_water_energy_wh(200, 901))
    refuses(lambda: collector_area_dm2(9_304, 0, 5_000))
    refuses(lambda: collector_area_dm2(9_304, 5_000, 0))
    refuses(lambda: tank_volume_litres(200, 101))
    refuses(lambda: annual_solar_yield_wh(400, 5_000, 10_001, 365))
    refuses(lambda: annual_solar_yield_wh(400, 5_000, 5_000, 367))


def test_money_rates_and_windows_are_refused_when_invalid() -> None:
    refuses(lambda: backup_cost_cents(-1, 30))
    refuses(lambda: freeze_protection_glycol_litres(80, 10_001))
    refuses(lambda: payback_months(120_000, -1))
    refuses(lambda: lifetime_net_saving_cents(50_000, 5_000, 51))
    refuses(lambda: required_backup_power_w(3_000, 0))
