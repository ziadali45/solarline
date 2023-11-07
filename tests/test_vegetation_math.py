"""Vegetation growth, clearance and land-management tests."""

from tests.conftest import refuses
from solarline.vegetation_math import (
    biomass_yield_kg,
    clearance_margin_mm,
    days_to_shading_height,
    fence_line_clearing_m2,
    fire_break_width_mm,
    grazing_stocking_head,
    herbicide_dose_ml,
    mowing_cost_per_hectare_cents,
    mowing_interval_days,
    regrowth_days,
    root_setback_margin_mm,
    vegetation_shading_loss_bp,
)


def test_growth_timing() -> None:
    assert days_to_shading_height(200, 500, 10) == 30
    assert days_to_shading_height(205, 500, 10) == 30
    assert days_to_shading_height(500, 500, 10) == 0
    assert days_to_shading_height(600, 500, 10) == 0
    assert days_to_shading_height(0, 1, 10) == 1
    assert mowing_interval_days(10, 150) == 15
    assert mowing_interval_days(20, 150) == 7
    assert mowing_interval_days(200, 150) == 0
    assert regrowth_days(50, 350, 12) == 25
    assert regrowth_days(50, 51, 12) == 1
    refuses(lambda: days_to_shading_height(200, 500, 0))
    refuses(lambda: mowing_interval_days(0, 150))
    refuses(lambda: regrowth_days(350, 350, 12))
    refuses(lambda: regrowth_days(400, 350, 12))


def test_clearance_and_setback_margins() -> None:
    assert clearance_margin_mm(800, 300, 200) == 300
    assert clearance_margin_mm(500, 300, 200) == 0
    assert clearance_margin_mm(500, 400, 200) == -100
    assert root_setback_margin_mm(2000, 1200, 500) == 300
    assert root_setback_margin_mm(1700, 1200, 500) == 0
    assert root_setback_margin_mm(1000, 1200, 500) == -700
    refuses(lambda: clearance_margin_mm(-1, 300, 200))
    refuses(lambda: clearance_margin_mm(800, -1, 200))
    refuses(lambda: root_setback_margin_mm(2000, 1200, -1))


def test_shading_loss() -> None:
    assert vegetation_shading_loss_bp(25, 100, 8000) == 2000
    assert vegetation_shading_loss_bp(100, 100, 8000) == 8000
    assert vegetation_shading_loss_bp(0, 100, 8000) == 0
    assert vegetation_shading_loss_bp(0, 0, 8000) is None
    assert vegetation_shading_loss_bp(1, 3, 10_000) == 3333
    refuses(lambda: vegetation_shading_loss_bp(101, 100, 8000))
    refuses(lambda: vegetation_shading_loss_bp(25, 100, 10_001))
    refuses(lambda: vegetation_shading_loss_bp(-1, 100, 8000))


def test_treatment_and_grazing() -> None:
    assert herbicide_dose_ml(5000, 2000) == 1000
    assert herbicide_dose_ml(3333, 1000) == 334
    assert herbicide_dose_ml(0, 1000) == 0
    assert herbicide_dose_ml(10_000, 1500) == 1500
    assert grazing_stocking_head(50_000, 2500) == 20
    assert grazing_stocking_head(4999, 2500) == 1
    assert grazing_stocking_head(0, 2500) == 0
    refuses(lambda: herbicide_dose_ml(-1, 1000))
    refuses(lambda: grazing_stocking_head(50_000, 0))
    refuses(lambda: grazing_stocking_head(-1, 2500))


def test_fence_fire_break_and_biomass() -> None:
    assert fence_line_clearing_m2(500, 2000) == 1000
    assert fence_line_clearing_m2(333, 1500) == 499
    assert fence_line_clearing_m2(0, 2000) == 0
    assert fire_break_width_mm(1000, 2000) == 3600
    assert fire_break_width_mm(1000, 0) == 3000
    assert fire_break_width_mm(333, 0) == 999
    assert fire_break_width_mm(1, 1) == 4
    assert biomass_yield_kg(10_000, 450) == 4500
    assert biomass_yield_kg(333, 100) == 33
    assert biomass_yield_kg(0, 450) == 0
    refuses(lambda: fence_line_clearing_m2(-1, 2000))
    refuses(lambda: fire_break_width_mm(1000, 10_001))
    refuses(lambda: biomass_yield_kg(100, -1))


def test_mowing_cost_per_hectare() -> None:
    assert mowing_cost_per_hectare_cents(300_000, 15_000) == 200_000
    assert mowing_cost_per_hectare_cents(100_001, 3) == 333_336_666
    assert mowing_cost_per_hectare_cents(0, 15_000) == 0
    assert mowing_cost_per_hectare_cents(50_000, 10_000) == 50_000
    refuses(lambda: mowing_cost_per_hectare_cents(100, 0))
    refuses(lambda: mowing_cost_per_hectare_cents(-100, 15_000))


def test_boundary_values_across_vegetation() -> None:
    assert days_to_shading_height(499, 500, 100) == 1
    assert mowing_interval_days(1, 0) == 0
    assert clearance_margin_mm(0, 0, 0) == 0
    assert herbicide_dose_ml(1, 1) == 1
    assert grazing_stocking_head(2499, 2500) == 0
    assert vegetation_shading_loss_bp(50, 50, 10_000) == 10_000
    assert fence_line_clearing_m2(1, 999) == 0
    assert root_setback_margin_mm(0, 0, 1) == -1
    assert fire_break_width_mm(0, 5000) == 0
    assert biomass_yield_kg(1, 999) == 0
    assert regrowth_days(0, 100, 100) == 1
    refuses(lambda: days_to_shading_height(-1, 500, 10))
    refuses(lambda: herbicide_dose_ml(100, -1))
