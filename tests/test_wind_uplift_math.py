"""Exact-value and refusal tests for wind uplift arithmetic."""

from solarline.wind_uplift_math import (
    ballast_needed_newtons,
    edge_zone_area_m2,
    edge_zone_pressure_newtons_per_m2,
    edge_zone_share_bp,
    fastener_count_required,
    fastener_load_newtons,
    fastener_utilisation_bp,
    net_uplift_newtons,
    overturning_margin_bp,
    overturning_moment_newton_mm,
    peak_pressure_newtons_per_m2,
    restoring_moment_newton_mm,
    total_uplift_newtons,
    uplift_pressure_newtons_per_m2,
    velocity_pressure_newtons_per_m2,
)
from tests.conftest import refuses


def test_velocity_pressure_grows_with_speed_squared() -> None:
    assert velocity_pressure_newtons_per_m2(30) == 540
    assert velocity_pressure_newtons_per_m2(25) == 375
    assert velocity_pressure_newtons_per_m2(0) == 0


def test_uplift_and_edge_and_gust_pressures() -> None:
    assert uplift_pressure_newtons_per_m2(540, 15_000) == 810
    assert uplift_pressure_newtons_per_m2(999, 3_333) == 332
    assert edge_zone_pressure_newtons_per_m2(810, 20_000) == 1_620
    assert peak_pressure_newtons_per_m2(810, 14_000) == 1_134


def test_total_and_net_uplift() -> None:
    assert total_uplift_newtons(1_620, 200) == 324_000
    assert net_uplift_newtons(324_000, 200_000) == 124_000
    assert net_uplift_newtons(100_000, 200_000) == -100_000


def test_fastener_count_rounds_up_and_skips_held_arrays() -> None:
    assert fastener_count_required(124_000, 5_000) == 25
    assert fastener_count_required(125_001, 5_000) == 26
    assert fastener_count_required(0, 5_000) == 0
    assert fastener_count_required(-5_000, 5_000) == 0


def test_fastener_load_and_utilisation() -> None:
    assert fastener_load_newtons(324_000, 80) == 4_050
    assert fastener_load_newtons(1_000, 3) == 333
    assert fastener_load_newtons(324_000, 0) is None
    assert fastener_utilisation_bp(4_050, 5_000) == 8_100
    assert fastener_utilisation_bp(6_000, 5_000) == 12_000
    assert fastener_utilisation_bp(4_050, 0) is None


def test_overturning_and_restoring_moments() -> None:
    assert overturning_moment_newton_mm(324_000, 1_500) == 486_000_000
    assert restoring_moment_newton_mm(200_000, 3_000) == 300_000_000
    assert restoring_moment_newton_mm(999, 1_001) == 499_999


def test_overturning_margin_is_signed() -> None:
    assert overturning_margin_bp(600_000, 486_000) == 2_345
    assert overturning_margin_bp(300_000_000, 486_000_000) == -3_827
    assert overturning_margin_bp(486_000, 486_000) == 0
    assert overturning_margin_bp(600_000, 0) is None


def test_edge_zone_area_and_share() -> None:
    assert edge_zone_area_m2(120, 1_500) == 180
    assert edge_zone_area_m2(101, 999) == 100
    assert edge_zone_share_bp(180, 800) == 2_250
    assert edge_zone_share_bp(0, 0) is None


def test_ballast_needed_for_factored_uplift() -> None:
    assert ballast_needed_newtons(324_000, 200_000, 15_000) == 286_000
    assert ballast_needed_newtons(100_000, 200_000, 15_000) == 0
    assert ballast_needed_newtons(0, 0, 15_000) == 0


def test_speed_outside_the_model_is_refused() -> None:
    refuses(lambda: velocity_pressure_newtons_per_m2(81))
    refuses(lambda: velocity_pressure_newtons_per_m2(-1))


def test_coefficients_beyond_their_band_are_refused() -> None:
    refuses(lambda: uplift_pressure_newtons_per_m2(540, 30_001))
    refuses(lambda: edge_zone_pressure_newtons_per_m2(810, 40_001))
    refuses(lambda: peak_pressure_newtons_per_m2(810, -1))
    refuses(lambda: ballast_needed_newtons(1, 0, 30_001))


def test_negative_forces_and_bad_counts_are_refused() -> None:
    refuses(lambda: total_uplift_newtons(-1, 200))
    refuses(lambda: net_uplift_newtons(1, -1))
    refuses(lambda: fastener_count_required(124_000, 0))
    refuses(lambda: fastener_load_newtons(324_000, -1))
    refuses(lambda: edge_zone_share_bp(801, 800))
