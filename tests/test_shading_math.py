"""Exact-value, boundary and refusal tests for shading arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.shading_math import (
    annual_shading_derate_bp,
    obstruction_elevation_deg,
    row_spacing_to_avoid_shading_mm,
    shaded_fraction_bp,
    shading_loss_bp,
    shadow_length_mm,
)


def test_obstruction_elevation_exact_values() -> None:
    # Height equal to distance is the 45-degree reference point.
    assert obstruction_elevation_deg(3000, 3000) == 45
    # 90 * 6000 / 8000 = 67.5, floored to whole degrees.
    assert obstruction_elevation_deg(6000, 2000) == 67
    assert obstruction_elevation_deg(1000, 9000) == 9


def test_obstruction_elevation_boundaries() -> None:
    assert obstruction_elevation_deg(0, 5000) == 0
    # A tall obstruction close by approaches, but never reaches, 90.
    assert obstruction_elevation_deg(90000, 1000) == 89


def test_shadow_length_exact_values() -> None:
    assert shadow_length_mm(2000, 45) == 2000
    # Cotangent model at 30 degrees: (90 - 30) / 30 = 2.
    assert shadow_length_mm(2000, 30) == 4000
    assert shadow_length_mm(2000, 60) == 1000


def test_shadow_length_boundaries() -> None:
    assert shadow_length_mm(2000, 90) == 0
    assert shadow_length_mm(0, 10) == 0
    assert shadow_length_mm(1000, 1) == 89000


def test_shaded_fraction_exact_values() -> None:
    assert shaded_fraction_bp(500, 2000) == 2500
    assert shaded_fraction_bp(1, 3) == 3333
    assert shaded_fraction_bp(0, 2000) == 0


def test_shaded_fraction_full_panel() -> None:
    assert shaded_fraction_bp(2000, 2000) == 10000


def test_shading_loss_compounds_mismatch() -> None:
    # 2500 shaded plus 2000 bp of the surviving 7500 = 2500 + 1500.
    assert shading_loss_bp(2500, 2000) == 4000
    assert shading_loss_bp(0, 2000) == 2000
    assert shading_loss_bp(5000, 0) == 5000


def test_shading_loss_boundaries() -> None:
    assert shading_loss_bp(10000, 5000) == 10000
    assert shading_loss_bp(0, 0) == 0


def test_row_spacing_exact_value() -> None:
    # Footprint 1777 + shadow of the 1111 top edge at 20 degrees
    # (1111 * 70 / 20 = 3888) + 500 clearance.
    assert row_spacing_to_avoid_shading_mm(2000, 30, 20, 500) == 6165


def test_row_spacing_flat_and_vertical() -> None:
    assert row_spacing_to_avoid_shading_mm(2000, 0, 45, 0) == 2000
    # Vertical panel: no footprint, 2000 top edge, 45-degree shadow.
    assert row_spacing_to_avoid_shading_mm(2000, 90, 45, 100) == 2100


def test_row_spacing_tightens_with_higher_sun() -> None:
    low = row_spacing_to_avoid_shading_mm(2000, 30, 15, 0)
    high = row_spacing_to_avoid_shading_mm(2000, 30, 30, 0)
    assert low > high


def test_annual_derate_exact_values() -> None:
    # 4000 bp loss for 500 of 4000 daylight hours: 4000 / 8.
    assert annual_shading_derate_bp(4000, 500, 4000) == 500
    assert annual_shading_derate_bp(4000, 0, 4000) == 0


def test_annual_derate_boundaries() -> None:
    assert annual_shading_derate_bp(10000, 4380, 4380) == 10000
    assert annual_shading_derate_bp(0, 4380, 4380) == 0


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda: obstruction_elevation_deg(-1, 1000), "negative_obstruction_height_mm"),
        (lambda: obstruction_elevation_deg(1000, 0), "non_positive_distance_mm"),
        (lambda: obstruction_elevation_deg(None, 1000), "bad_value"),
        (lambda: shadow_length_mm(-1, 45), "negative_obstruction_height_mm"),
        (lambda: shadow_length_mm(1000, 0), "bad_value"),
        (lambda: shadow_length_mm(1000, 91), "bad_value"),
        (lambda: shadow_length_mm(1000, None), "bad_value"),
        (lambda: shaded_fraction_bp(2001, 2000), "bad_value"),
        (lambda: shaded_fraction_bp(-1, 2000), "negative_shadow_overlap_mm"),
        (lambda: shaded_fraction_bp(100, 0), "non_positive_panel_length_mm"),
        (lambda: shading_loss_bp(10001, 0), "bad_value"),
        (lambda: shading_loss_bp(0, -1), "negative_mismatch_bp"),
        (lambda: row_spacing_to_avoid_shading_mm(0, 30, 20, 0), "non_positive_panel_length_mm"),
        (lambda: row_spacing_to_avoid_shading_mm(2000, 91, 20, 0), "bad_value"),
        (lambda: row_spacing_to_avoid_shading_mm(2000, 30, 20, -1), "negative_clearance_mm"),
        (lambda: annual_shading_derate_bp(4000, 4001, 4000), "bad_value"),
        (lambda: annual_shading_derate_bp(4000, 10, 0), "non_positive_daylight_hours"),
        (lambda: annual_shading_derate_bp(None, 10, 4000), "bad_value"),
    ],
)
def test_refusals_carry_stable_codes(call, code) -> None:
    with pytest.raises(InputError) as raised:
        call()
    assert raised.value.code == code
