"""Exact-value, boundary and refusal tests for structural arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.structural_math import (
    anchor_pullout_factor_bp,
    ballast_kg_needed,
    dead_load_total_n,
    live_load_combination_n,
    mounting_clamp_count,
    rail_span_deflection_mm_x10,
    roof_load_kg_per_m2_x10,
    seismic_coefficient_bp,
    snow_load_n,
    torque_preload_n,
    uplift_margin_bp,
    wind_load_n,
)


def test_wind_load() -> None:
    assert wind_load_n(100, 500) == 5000
    assert wind_load_n(0, 500) == 0
    assert wind_load_n(100, 0) == 0
    with pytest.raises(InputError):
        wind_load_n(-1, 500)
    with pytest.raises(InputError):
        wind_load_n(100, -1)


def test_snow_load_with_slope_factor() -> None:
    assert snow_load_n(100, 400, 7500) == 3000
    assert snow_load_n(100, 400, 10000) == 4000
    assert snow_load_n(100, 400, 0) == 0
    with pytest.raises(InputError):
        snow_load_n(100, 400, 10001)


def test_ballast_needed() -> None:
    assert ballast_kg_needed(10000, 0, 15000) == 1530
    assert ballast_kg_needed(10000, 15000, 15000) == 0
    assert ballast_kg_needed(10000, 20000, 15000) == 0
    assert ballast_kg_needed(0, 0, 15000) == 0


def test_ballast_refusals() -> None:
    with pytest.raises(InputError):
        ballast_kg_needed(10000, 0, 0)
    with pytest.raises(InputError):
        ballast_kg_needed(10000, 0, 20001)
    with pytest.raises(InputError):
        ballast_kg_needed(-1, 0, 15000)


def test_uplift_margin_signed_and_none() -> None:
    assert uplift_margin_bp(15000, 10000) == 5000
    assert uplift_margin_bp(10000, 10000) == 0
    assert uplift_margin_bp(8000, 10000) == -2000
    assert uplift_margin_bp(100, 0) is None
    with pytest.raises(InputError):
        uplift_margin_bp(-1, 10000)


def test_roof_load_per_square_metre() -> None:
    assert roof_load_kg_per_m2_x10(500, 100) == 500
    assert roof_load_kg_per_m2_x10(0, 100) == 0
    with pytest.raises(InputError):
        roof_load_kg_per_m2_x10(500, 0)
    with pytest.raises(InputError):
        roof_load_kg_per_m2_x10(-1, 100)


def test_rail_span_deflection_stated_model() -> None:
    assert rail_span_deflection_mm_x10(1000, 480, 1_000_000_000) == 100
    assert rail_span_deflection_mm_x10(1000, 0, 1_000_000_000) == 0


def test_rail_span_deflection_refusals() -> None:
    with pytest.raises(InputError):
        rail_span_deflection_mm_x10(0, 480, 1_000_000_000)
    with pytest.raises(InputError):
        rail_span_deflection_mm_x10(1000, 480, 0)
    with pytest.raises(InputError):
        rail_span_deflection_mm_x10(1000, -1, 1_000_000_000)


def test_anchor_pullout_factor_and_none() -> None:
    assert anchor_pullout_factor_bp(15000, 10000) == 15000
    assert anchor_pullout_factor_bp(10000, 10000) == 10000
    assert anchor_pullout_factor_bp(5000, 10000) == 5000
    assert anchor_pullout_factor_bp(100, 0) is None
    with pytest.raises(InputError):
        anchor_pullout_factor_bp(-1, 10000)


def test_torque_preload() -> None:
    assert torque_preload_n(100, 10, 2000) == 5000
    assert torque_preload_n(0, 10, 2000) == 0
    with pytest.raises(InputError):
        torque_preload_n(100, 0, 2000)
    with pytest.raises(InputError):
        torque_preload_n(100, 10, 0)
    with pytest.raises(InputError):
        torque_preload_n(100, 10, 10001)


def test_dead_load_total() -> None:
    assert dead_load_total_n(100, 20, 30) == 1471
    assert dead_load_total_n(0, 0, 0) == 0
    assert dead_load_total_n(100, 0, 0) == 981
    with pytest.raises(InputError):
        dead_load_total_n(100, -1, 30)


def test_live_load_combination() -> None:
    assert live_load_combination_n(10000, 5000, 4000, 12000, 16000, 10000) == 24000
    assert live_load_combination_n(0, 0, 0, 12000, 16000, 10000) == 0


def test_live_load_combination_refusals() -> None:
    with pytest.raises(InputError):
        live_load_combination_n(10000, 5000, 4000, 20001, 16000, 10000)
    with pytest.raises(InputError):
        live_load_combination_n(-1, 5000, 4000, 12000, 16000, 10000)


def test_seismic_coefficient() -> None:
    assert seismic_coefficient_bp(2000, 12500) == 2500
    assert seismic_coefficient_bp(2000, 10000) == 2000
    assert seismic_coefficient_bp(0, 12500) == 0
    with pytest.raises(InputError):
        seismic_coefficient_bp(10001, 10000)
    with pytest.raises(InputError):
        seismic_coefficient_bp(2000, 0)


def test_mounting_clamp_count() -> None:
    assert mounting_clamp_count(10, 3) == 66
    assert mounting_clamp_count(1, 1) == 4
    with pytest.raises(InputError):
        mounting_clamp_count(0, 3)
    with pytest.raises(InputError):
        mounting_clamp_count(10, 0)
