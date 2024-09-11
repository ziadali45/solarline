"""Exact-value and refusal tests for renewal and churn arithmetic."""

from solarline.contract_renewal_math import (
    average_contract_value_cents,
    churn_rate_bp,
    churned_value_cents,
    contracts_at_risk_bp,
    days_until_notice_deadline,
    expansion_revenue_cents,
    expected_renewed_value_cents,
    net_revenue_retention_bp,
    price_uplift_value_cents,
    renewal_gap_bp,
    renewal_rate_bp,
    revenue_change_bp,
    save_rate_bp,
    uplifted_fee_cents,
    weighted_renewal_score_bp,
)
from tests.conftest import refuses


def test_renewal_and_churn_rates() -> None:
    assert renewal_rate_bp(85, 100) == 8_500
    assert churn_rate_bp(10, 200) == 500
    assert renewal_rate_bp(0, 0) is None
    assert churn_rate_bp(0, 0) is None


def test_expansion_revenue_from_the_base() -> None:
    assert expansion_revenue_cents(1_000_000, 800) == 80_000
    assert expansion_revenue_cents(999, 3_333) == 332
    assert expansion_revenue_cents(1_000_000, 0) == 0


def test_notice_deadline_keeps_its_sign() -> None:
    assert days_until_notice_deadline(1_000, 900, 60) == 40
    assert days_until_notice_deadline(1_000, 970, 60) == -30
    assert days_until_notice_deadline(1_000, 940, 60) == 0


def test_uplift_value_over_months_and_uplifted_fee() -> None:
    assert price_uplift_value_cents(10_000, 500, 12) == 6_000
    assert price_uplift_value_cents(10_000, 500, 0) == 0
    assert uplifted_fee_cents(10_000, 500) == 10_500
    assert uplifted_fee_cents(999, 333) == 1_032


def test_expected_renewed_value_of_a_cohort() -> None:
    assert expected_renewed_value_cents(100, 120_000, 8_500) == 10_200_000
    assert expected_renewed_value_cents(0, 120_000, 8_500) == 0


def test_net_revenue_retention_may_exceed_full() -> None:
    assert net_revenue_retention_bp(1_000_000, 80_000, 30_000) == 10_500
    assert net_revenue_retention_bp(1_000_000, 0, 100_000) == 9_000
    assert net_revenue_retention_bp(0, 0, 0) is None


def test_at_risk_save_rate_and_average_value() -> None:
    assert contracts_at_risk_bp(15, 200) == 750
    assert contracts_at_risk_bp(0, 0) is None
    assert save_rate_bp(30, 50) == 6_000
    assert save_rate_bp(0, 0) is None
    assert average_contract_value_cents(2_400_000, 20) == 120_000
    assert average_contract_value_cents(2_400_000, 0) is None


def test_renewal_gap_and_churned_value() -> None:
    assert renewal_gap_bp(8_500, 9_000) == -500
    assert renewal_gap_bp(9_200, 9_000) == 200
    assert churned_value_cents(10, 120_000) == 1_200_000


def test_revenue_change_is_signed_and_truncated() -> None:
    assert revenue_change_bp(110_000, 100_000) == 1_000
    assert revenue_change_bp(90_000, 100_000) == -1_000
    assert revenue_change_bp(99_999, 100_000) == 0
    assert revenue_change_bp(110_000, 0) is None


def test_weighted_renewal_score_weights_renewal_most() -> None:
    assert weighted_renewal_score_bp(8_500, 2_000, 9_000) == 7_300
    assert weighted_renewal_score_bp(10_000, 0, 0) == 6_000


def test_counts_contradicting_totals_are_refused() -> None:
    refuses(lambda: renewal_rate_bp(101, 100))
    refuses(lambda: churn_rate_bp(201, 200))
    refuses(lambda: contracts_at_risk_bp(201, 200))
    refuses(lambda: save_rate_bp(51, 50))
    refuses(lambda: net_revenue_retention_bp(100_000, 0, 100_001))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: expansion_revenue_cents(1_000_000, 10_001))
    refuses(lambda: days_until_notice_deadline(1_000, 900, 366))
    refuses(lambda: days_until_notice_deadline(1_000, -1, 60))
    refuses(lambda: price_uplift_value_cents(10_000, -1, 12))
    refuses(lambda: uplifted_fee_cents(-1, 500))
    refuses(lambda: expected_renewed_value_cents(100, 120_000, 10_001))
    refuses(lambda: net_revenue_retention_bp(-1, 0, 0))
    refuses(lambda: average_contract_value_cents(-1, 20))
    refuses(lambda: renewal_gap_bp(10_001, 9_000))
    refuses(lambda: churned_value_cents(-1, 120_000))
    refuses(lambda: revenue_change_bp(-1, 100_000))
    refuses(lambda: weighted_renewal_score_bp(8_500, 2_000, -1))
