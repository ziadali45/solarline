"""Exact-value and refusal tests for customer portal arithmetic."""

from solarline.portal_math import (
    account_activation_funnel_bp,
    customer_engagement_rate_bp,
    data_freshness_lag_minutes,
    download_volume_cost_cents,
    export_completeness_bp,
    export_row_limit_headroom_bp,
    notification_open_rate_bp,
    portal_adoption_bp,
    portal_uptime_bp,
    self_service_deflection_bp,
    session_error_rate_bp,
    support_ticket_deflection_value_cents,
)
from tests.conftest import refuses


def test_export_completeness_share_and_unknown() -> None:
    assert export_completeness_bp(950, 1_000) == 9_500
    assert export_completeness_bp(0, 0) is None
    refuses(lambda: export_completeness_bp(1_001, 1_000))
    refuses(lambda: export_completeness_bp(-1, 1_000))


def test_engagement_counts_customer_days_offered() -> None:
    assert customer_engagement_rate_bp(1_500, 100, 30) == 5_000
    assert customer_engagement_rate_bp(0, 0, 30) is None
    assert customer_engagement_rate_bp(0, 100, 0) is None
    refuses(lambda: customer_engagement_rate_bp(3_001, 100, 30))


def test_freshness_lag_keeps_clock_skew_sign() -> None:
    assert data_freshness_lag_minutes(1_000, 940) == 60
    assert data_freshness_lag_minutes(940, 1_000) == -60
    refuses(lambda: data_freshness_lag_minutes(-1, 0))
    refuses(lambda: data_freshness_lag_minutes(600_000, 0))


def test_adoption_against_eligible_accounts() -> None:
    assert portal_adoption_bp(750, 1_000) == 7_500
    assert portal_adoption_bp(0, 0) is None
    refuses(lambda: portal_adoption_bp(1_001, 1_000))


def test_download_cost_beyond_free_allowance_rounds_up() -> None:
    assert download_volume_cost_cents(3_072, 1_024, 500) == 1_000
    assert download_volume_cost_cents(512, 1_024, 500) == 0
    assert download_volume_cost_cents(1_025, 1_024, 500) == 1
    refuses(lambda: download_volume_cost_cents(2_048, 0, 0))


def test_notification_opens_judged_on_delivered() -> None:
    assert notification_open_rate_bp(400, 1_000, 200) == 5_000
    assert notification_open_rate_bp(0, 200, 200) is None
    refuses(lambda: notification_open_rate_bp(0, 100, 101))
    refuses(lambda: notification_open_rate_bp(801, 1_000, 200))


def test_deflection_keeps_abandoned_in_denominator() -> None:
    assert self_service_deflection_bp(600, 300, 100) == 6_000
    assert self_service_deflection_bp(0, 0, 0) is None
    refuses(lambda: self_service_deflection_bp(600, -1, 100))


def test_uptime_from_downtime_and_unknown_period() -> None:
    assert portal_uptime_bp(1_440, 72) == 9_500
    assert portal_uptime_bp(0, 0) is None
    refuses(lambda: portal_uptime_bp(60, 61))


def test_activation_funnel_nests_and_rates_end_to_end() -> None:
    assert account_activation_funnel_bp(1_000, 800, 600) == 6_000
    assert account_activation_funnel_bp(0, 0, 0) is None
    refuses(lambda: account_activation_funnel_bp(1_000, 800, 801))
    refuses(lambda: account_activation_funnel_bp(700, 800, 600))


def test_deflection_value_nets_portal_cost_signed() -> None:
    assert support_ticket_deflection_value_cents(200, 1_500, 50_000) == 250_000
    assert support_ticket_deflection_value_cents(10, 1_500, 50_000) == -35_000
    refuses(lambda: support_ticket_deflection_value_cents(10, 0, 0))


def test_export_headroom_reports_breach_negative() -> None:
    assert export_row_limit_headroom_bp(800, 1_000) == 2_000
    assert export_row_limit_headroom_bp(1_200, 1_000) == -2_000
    assert export_row_limit_headroom_bp(0, 0) is None
    refuses(lambda: export_row_limit_headroom_bp(1, 0))


def test_session_error_rate_against_tolerance() -> None:
    assert session_error_rate_bp(25, 1_000, 500) == 250
    assert session_error_rate_bp(0, 0, 500) is None
    refuses(lambda: session_error_rate_bp(60, 1_000, 500))
    refuses(lambda: session_error_rate_bp(1, 0, 500))
    refuses(lambda: session_error_rate_bp(0, 10, 20_001))


def test_rates_floor_rather_than_round() -> None:
    assert export_completeness_bp(1, 3) == 3_333
    assert portal_adoption_bp(2, 3) == 6_666
    assert notification_open_rate_bp(1, 3, 0) == 3_333


def test_full_and_empty_extremes() -> None:
    assert customer_engagement_rate_bp(3_000, 100, 30) == 10_000
    assert portal_uptime_bp(1_440, 1_440) == 0
    assert portal_uptime_bp(1_440, 0) == 10_000
    assert self_service_deflection_bp(0, 500, 500) == 0


def test_boundary_values_are_not_breaches() -> None:
    assert download_volume_cost_cents(1_024, 1_024, 500) == 0
    assert export_row_limit_headroom_bp(1_000, 1_000) == 0
    assert data_freshness_lag_minutes(500, 500) == 0
    assert account_activation_funnel_bp(100, 100, 100) == 10_000


def test_error_rate_can_exceed_one_per_session() -> None:
    assert session_error_rate_bp(1_500, 1_000, 20_000) == 15_000
    assert session_error_rate_bp(50, 1_000, 500) == 500
