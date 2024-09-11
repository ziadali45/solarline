"""Exact worked examples for soiling, vegetation and cleaning."""

import pytest

from solarline import errors

from solarline import cleaning_math as cleaning
from solarline import soiling_math as soiling
from solarline import vegetation_math as vegetation


def test_soiling_worked_example() -> None:
    # Thirty days at ten basis points of dust a day.
    assert soiling.soiling_loss_bp(30, 10) == 300
    assert soiling.soiling_loss_bp(0, 10) == 0
    # A thousand panels at two and a half litres each.
    assert soiling.cleaning_water_litres(1000, 25) == 2500
    # Cleaning every thirty days is thirteen cleans a year, rounded up.
    assert soiling.cleaning_frequency_per_year(30) == 13
    assert soiling.cleaning_frequency_per_year(365) == 1
    # Recovering 90% of a 300 bp loss leaves 30 bp behind.
    assert soiling.residual_soiling_after_cleaning_bp(300, 9000) == 30
    assert soiling.residual_soiling_after_cleaning_bp(300, 10_000) == 0
    # Pollen season lifts a 200 bp base loss by half again and more.
    assert soiling.pollen_season_loss_bp(200, 15_000) == 500


def test_vegetation_worked_example() -> None:
    # Growth of 5 mm a day reaches 150 mm of allowable growth in a month.
    assert vegetation.mowing_interval_days(5, 150) == 30
    # One hectare at two litres of herbicide per hectare.
    assert vegetation.herbicide_dose_ml(10_000, 2000) == 2000
    # Five hectares stocked at a head per quarter hectare.
    assert vegetation.grazing_stocking_head(50_000, 2500) == 20
    # A 400 m fence cleared three metres wide.
    assert vegetation.fence_line_clearing_m2(400, 3000) == 1200
    # Half a kilogram per square metre over a hectare.
    assert vegetation.biomass_yield_kg(10_000, 500) == 5000
    # Regrowth from 100 mm to 400 mm at 5 mm a day.
    assert vegetation.regrowth_days(100, 400, 5) == 60
    with pytest.raises(errors.InputError):
        vegetation.regrowth_days(400, 400, 5)


def test_cleaning_worked_example() -> None:
    # Soiling falling from 300 bp to 30 bp is a 90% recovery.
    assert cleaning.soiling_recovery_bp(300, 30) == 9000
    assert cleaning.soiling_recovery_bp(0, 0) is None
    # A gain half again the cleaning cost.
    assert cleaning.cleaning_roi_bp(15_000, 10_000) == 5000
    assert cleaning.cleaning_roi_bp(0, 0) is None
    with pytest.raises(errors.InputError):
        cleaning.cleaning_roi_bp(15_000, 0)
    # Two and a half cubic metres across a thousand panels.
    assert cleaning.water_per_panel_ml(2_500_000, 1000) == 2500
    assert cleaning.water_per_panel_ml(0, 0) is None
    with pytest.raises(errors.InputError):
        cleaning.water_per_panel_ml(2_500_000, 0)
    # Ten basis points a day reaches the 300 bp ceiling in a month.
    assert cleaning.optimal_interval_days(10, 300) == 30
    # Detergent at 1% of 2,500 litres of wash water.
    assert cleaning.detergent_dosing_ml(2500, 100) == 25_000
    # A 100.00 clean gaining 5.00 a day breaks even in twenty days.
    assert cleaning.break_even_days(10_000, 500) == 20
    assert cleaning.break_even_days(0, 500) == 0


def test_cleaning_cost_worked_example() -> None:
    # A 250.00 clean across a thousand panels is 25 cents a panel.
    assert soiling.cleaning_cost_per_panel_cents(25_000, 1000) == 25
    # Rain of 10.0 mm recovering 200 bp of a 300 bp soiling loss.
    assert soiling.rain_wash_recovery_bp(100, 300) == 200
    # Cost per megawatt: 250.00 spread over 500 kW of capacity.
    assert cleaning.cost_per_mw_cents(25_000, 500) == 50_000
    # Rain resetting soiling by 20 bp per millimetre over 5 mm.
    assert cleaning.rain_reset_soiling_bp(300, 5, 20) == 200
    assert cleaning.rain_reset_soiling_bp(80, 5, 20) == 0


def test_field_operations_worked_example() -> None:
    # Mowing two hectares for 500.00 is 250.00 a hectare.
    assert vegetation.mowing_cost_per_hectare_cents(50_000, 20_000) == 25_000
    # A metre of fuel on flat ground needs a three-metre fire break.
    assert vegetation.fire_break_width_mm(1000, 0) == 3000
    # Panel edge at 800 mm, vegetation at 300 mm, 400 mm required.
    assert vegetation.clearance_margin_mm(800, 300, 400) == 100
    assert vegetation.clearance_margin_mm(800, 500, 400) == -100
    # Recovering 90% of a 300 bp loss on 1,000 kWh of expected yield.
    assert soiling.cleaning_recovery_wh(1_000_000, 300, 9000) == 27_000
    # That energy at 20 cents a kWh against a 250.00 clean.
    assert soiling.net_cleaning_benefit_cents(27_000, 20, 25_000) == -24_460
    # A clean that recovers 2,000 kWh at the same price pays.
    assert soiling.net_cleaning_benefit_cents(2_000_000, 20, 25_000) == 15_000


def test_soiling_bounds() -> None:
    # No days since cleaning means no accumulated soiling loss.
    assert soiling.soiling_loss_bp(0, 25) == 0
    # A full recovery leaves no residual loss behind.
    assert soiling.residual_soiling_after_cleaning_bp(450, 10_000) == 0
    # No recovery leaves the whole loss in place.
    assert soiling.residual_soiling_after_cleaning_bp(450, 0) == 450
    # Cleaning daily is 365 cleans a year.
    assert soiling.cleaning_frequency_per_year(1) == 365
    # Weekly cleaning rounds up to 53 cleans a year.
    assert soiling.cleaning_frequency_per_year(7) == 53


def test_vegetation_bounds() -> None:
    # No fence means no clearing area.
    assert vegetation.fence_line_clearing_m2(0, 3000) == 0
    # No area means no biomass yield.
    assert vegetation.biomass_yield_kg(0, 500) == 0
    # Exact clearance margin is zero, not unknown.
    assert vegetation.clearance_margin_mm(700, 300, 400) == 0
