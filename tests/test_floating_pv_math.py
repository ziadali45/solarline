"""Floating PV arithmetic: exact values and refusals."""

import pytest

from solarline import errors
from solarline import floating_pv_math as fpv


def test_array_mass_and_displacement() -> None:
    assert fpv.array_mass_grams(100, 25000, 15000) == 4_000_000
    assert fpv.displaced_litres(4_000_000) == 4000
    assert fpv.displaced_litres(1500) == 2


def test_buoyancy_margin_signed() -> None:
    assert fpv.buoyancy_margin_grams(5000, 4000) == 1000
    assert fpv.buoyancy_margin_grams(3000, 4000) == -1000


def test_draft_and_freeboard() -> None:
    assert fpv.draft_mm(4_000_000, 200) == 20
    assert fpv.draft_mm(1000, 0) is None
    assert fpv.freeboard_mm(300, 20) == 280
    assert fpv.freeboard_mm(100, 150) == -50


def test_float_count_rounds_up() -> None:
    assert fpv.float_count_needed(4001, 1000) == 5
    with pytest.raises(errors.InputError):
        fpv.float_count_needed(4000, 0)


def test_coverage_and_evaporation() -> None:
    assert fpv.reservoir_coverage_bp(200, 1000) == 2000
    assert fpv.reservoir_coverage_bp(0, 0) is None
    assert fpv.evaporation_saved_litres(200, 5, 30) == 30000


def test_density_and_cooling_gain() -> None:
    assert fpv.panel_density_w_per_m2(100000, 500) == 200
    assert fpv.panel_density_w_per_m2(100000, 0) is None
    assert fpv.water_cooling_gain_bp(50, 40) == 200


def test_tilt_factor() -> None:
    assert fpv.tilt_yield_factor_bp(15, 15) == 10000
    assert fpv.tilt_yield_factor_bp(10, 15) == 9990
    with pytest.raises(errors.InputError):
        fpv.tilt_yield_factor_bp(91, 15)


def test_mooring_and_wave() -> None:
    assert fpv.mooring_load_newtons(500, 200) == 100000
    assert fpv.wave_clearance_mm(280, 200) == 80
    assert fpv.wave_clearance_mm(100, 200) == -100
    assert fpv.wind_fetch_exposure_bp(2000, 1000) == 20000
    assert fpv.wind_fetch_exposure_bp(2000, 0) is None
