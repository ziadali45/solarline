"""Exact-value and refusal tests for flood depth and recovery arithmetic."""

from solarline.flood_math import (
    access_road_passability_margin_mm,
    cable_trench_water_ingress_litres,
    drainage_channel_capacity_litres_per_second,
    elevation_certificate_margin_mm,
    flood_depth_at_inverter_mm,
    flood_insurance_premium_cents,
    flood_recovery_cost_cents,
    flood_return_period_risk_bp,
    flood_warning_lead_time_minutes,
    freeboard_margin_mm,
    panel_inundation_loss_bp,
    scour_depth_proxy_mm,
)
from tests.conftest import refuses


def test_depth_at_the_inverter_signs_against_dry_clearance() -> None:
    assert flood_depth_at_inverter_mm(1_200, 900) == 300
    assert flood_depth_at_inverter_mm(900, 900) == 0
    assert flood_depth_at_inverter_mm(800, 900) == -100


def test_freeboard_margin_is_the_plinth_shortfall() -> None:
    assert freeboard_margin_mm(2_000, 1_500, 300) == 200
    assert freeboard_margin_mm(1_800, 1_500, 300) == 0
    assert freeboard_margin_mm(1_700, 1_500, 300) == -100


def test_channel_capacity_is_area_times_flow_speed() -> None:
    assert drainage_channel_capacity_litres_per_second(1_000, 500, 1_000) == 500
    assert drainage_channel_capacity_litres_per_second(2_000, 1_000, 500) == 1_000
    assert drainage_channel_capacity_litres_per_second(1_000, 500, 0) == 0


def test_inundation_share_and_the_empty_array_unknown() -> None:
    assert panel_inundation_loss_bp(45, 300) == 1_500
    assert panel_inundation_loss_bp(300, 300) == 10_000
    assert panel_inundation_loss_bp(0, 0) is None


def test_horizon_risk_compounds_below_the_naive_multiple() -> None:
    assert flood_return_period_risk_bp(10, 1) == 1_000
    assert flood_return_period_risk_bp(10, 2) == 1_900
    assert flood_return_period_risk_bp(2, 3) == 8_750


def test_no_horizon_means_no_risk_window() -> None:
    assert flood_return_period_risk_bp(100, 0) == 0
    assert flood_return_period_risk_bp(1, 5) == 10_000


def test_trench_ingress_is_the_volume_to_pump_out() -> None:
    assert cable_trench_water_ingress_litres(100, 500, 200) == 10_000
    assert cable_trench_water_ingress_litres(10, 1_000, 100) == 1_000


def test_road_passability_signs_when_water_defeats_the_vehicle() -> None:
    cases = [(600, 450, 150), (450, 450, 0), (400, 650, -250)]
    for wading, depth, expected in cases:
        assert access_road_passability_margin_mm(wading, depth) == expected


def test_premium_applies_the_elevation_credit_to_the_rate() -> None:
    assert flood_insurance_premium_cents(10_000_000, 300, 100) == 200_000
    assert flood_insurance_premium_cents(10_000_000, 300, 300) == 0
    assert flood_insurance_premium_cents(10_000_000, 300, 0) == 300_000


def test_certificate_margin_reads_against_base_flood_elevation() -> None:
    assert elevation_certificate_margin_mm(2_500, 2_200) == 300
    assert elevation_certificate_margin_mm(2_200, 2_200) == 0
    assert elevation_certificate_margin_mm(2_000, 2_200) == -200


def test_scour_proxy_compounds_speed_duration_and_soil() -> None:
    assert scour_depth_proxy_mm(2_000, 10, 5_000) == 1_000
    assert scour_depth_proxy_mm(1_000, 5, 2_000) == 100
    assert scour_depth_proxy_mm(2_000, 10, 0) == 0


def test_warning_lead_time_rounds_up_to_whole_minutes() -> None:
    assert flood_warning_lead_time_minutes(30, 10) == 180
    assert flood_warning_lead_time_minutes(25, 10) == 150
    assert flood_warning_lead_time_minutes(1, 7) == 9
    assert flood_warning_lead_time_minutes(0, 10) == 0


def test_recovery_cost_carries_hardware_and_lost_revenue() -> None:
    assert flood_recovery_cost_cents(50, 20_000, 10, 100_000) == 2_000_000
    assert flood_recovery_cost_cents(0, 20_000, 0, 100_000) == 0


def test_credit_beyond_the_rate_is_refused_not_negative() -> None:
    refuses(lambda: flood_insurance_premium_cents(10_000_000, 100, 300))


def test_return_period_outside_the_model_span_refuses() -> None:
    refuses(lambda: flood_return_period_risk_bp(0, 10))
    refuses(lambda: flood_return_period_risk_bp(10_001, 10))
    refuses(lambda: flood_return_period_risk_bp(10, 101))


def test_negative_levels_and_contradictions_refuse() -> None:
    refuses(lambda: flood_depth_at_inverter_mm(-100, 900))
    refuses(lambda: panel_inundation_loss_bp(301, 300))
    refuses(lambda: flood_warning_lead_time_minutes(30, 0))
    refuses(lambda: scour_depth_proxy_mm(2_000, 10, 10_001))
