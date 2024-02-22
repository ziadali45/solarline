"""Exact-value and refusal tests for CRM lead and funnel arithmetic."""

from solarline.crm_math import (
    campaign_roi_bp,
    conversion_rate_bp,
    cost_per_acquisition_cents,
    cost_per_lead_cents,
    expected_value_from_leads_cents,
    funnel_dropoff_bp,
    funnel_stage_conversion_bp,
    lead_score_bp,
    lead_value_cents,
    leads_needed_for_target,
    net_lead_growth,
    qualification_gap_bp,
    response_sla_rate_bp,
    retention_rate_bp,
    stale_lead_share_bp,
)
from tests.conftest import refuses


def test_lead_score_weights_engagement_most() -> None:
    assert lead_score_bp(8_000, 6_000, 4_000) == 6_600
    assert lead_score_bp(10_000, 0, 0) == 5_000
    assert lead_score_bp(0, 0, 10_000) == 2_000
    assert lead_score_bp(0, 0, 0) == 0


def test_qualification_gap_is_signed() -> None:
    assert qualification_gap_bp(6_600, 7_000) == -400
    assert qualification_gap_bp(7_500, 7_000) == 500
    assert qualification_gap_bp(7_000, 7_000) == 0


def test_conversion_rate_and_unknown() -> None:
    assert conversion_rate_bp(25, 200) == 1_250
    assert conversion_rate_bp(200, 200) == 10_000
    assert conversion_rate_bp(0, 200) == 0
    assert conversion_rate_bp(0, 0) is None


def test_funnel_stage_conversion_and_dropoff_complement() -> None:
    assert funnel_stage_conversion_bp(80, 200) == 4_000
    assert funnel_dropoff_bp(80, 200) == 6_000
    assert funnel_dropoff_bp(200, 200) == 0
    assert funnel_stage_conversion_bp(0, 0) is None
    assert funnel_dropoff_bp(0, 0) is None


def test_cost_per_lead_truncates_and_unknown() -> None:
    assert cost_per_lead_cents(100_000, 250) == 400
    assert cost_per_lead_cents(999, 10) == 99
    assert cost_per_lead_cents(0, 10) == 0
    assert cost_per_lead_cents(100_000, 0) is None


def test_cost_per_acquisition_counts_customers_not_leads() -> None:
    assert cost_per_acquisition_cents(100_000, 25) == 4_000
    assert cost_per_acquisition_cents(100_001, 3) == 33_333
    assert cost_per_acquisition_cents(100_000, 0) is None


def test_lead_value_discounts_by_conversion_odds() -> None:
    assert lead_value_cents(2_000_000, 2_500) == 500_000
    assert lead_value_cents(999, 3_333) == 332
    assert lead_value_cents(2_000_000, 0) == 0


def test_expected_value_from_a_lead_batch() -> None:
    assert expected_value_from_leads_cents(40, 500_000, 2_000) == 4_000_000
    assert expected_value_from_leads_cents(0, 500_000, 2_000) == 0
    assert expected_value_from_leads_cents(40, 500_000, 10_000) == 20_000_000


def test_response_sla_and_stale_shares() -> None:
    assert response_sla_rate_bp(180, 200) == 9_000
    assert stale_lead_share_bp(30, 200) == 1_500
    assert response_sla_rate_bp(0, 0) is None
    assert stale_lead_share_bp(0, 0) is None


def test_leads_needed_rounds_up_never_short() -> None:
    assert leads_needed_for_target(50, 2_500) == 200
    assert leads_needed_for_target(51, 3_333) == 154
    assert leads_needed_for_target(0, 2_500) == 0
    assert leads_needed_for_target(10, 10_000) == 10


def test_retention_rate_and_unknown() -> None:
    assert retention_rate_bp(850, 1_000) == 8_500
    assert retention_rate_bp(1_000, 1_000) == 10_000
    assert retention_rate_bp(0, 0) is None


def test_net_lead_growth_stays_signed() -> None:
    assert net_lead_growth(300, 120) == 180
    assert net_lead_growth(100, 150) == -50
    assert net_lead_growth(100, 100) == 0


def test_campaign_roi_signed_and_unknown_without_spend() -> None:
    assert campaign_roi_bp(150_000, 100_000) == 5_000
    assert campaign_roi_bp(80_000, 100_000) == -2_000
    assert campaign_roi_bp(100_000, 100_000) == 0
    assert campaign_roi_bp(99_999, 100_000) == 0
    assert campaign_roi_bp(150_000, 0) is None


def test_scores_and_rates_outside_bp_are_refused() -> None:
    refuses(lambda: lead_score_bp(10_001, 0, 0))
    refuses(lambda: lead_score_bp(0, -1, 0))
    refuses(lambda: qualification_gap_bp(5_000, 10_001))
    refuses(lambda: lead_value_cents(1_000, 10_001))
    refuses(lambda: expected_value_from_leads_cents(1, 1_000, -1))


def test_counts_contradicting_totals_are_refused() -> None:
    refuses(lambda: conversion_rate_bp(201, 200))
    refuses(lambda: funnel_stage_conversion_bp(201, 200))
    refuses(lambda: funnel_dropoff_bp(201, 200))
    refuses(lambda: response_sla_rate_bp(201, 200))
    refuses(lambda: stale_lead_share_bp(201, 200))
    refuses(lambda: retention_rate_bp(1_001, 1_000))


def test_negative_money_and_counts_are_refused() -> None:
    refuses(lambda: cost_per_lead_cents(-1, 10))
    refuses(lambda: cost_per_acquisition_cents(1_000, -1))
    refuses(lambda: net_lead_growth(-1, 0))
    refuses(lambda: campaign_roi_bp(-1, 100_000))
    refuses(lambda: leads_needed_for_target(-1, 2_500))


def test_zero_conversion_target_is_refused() -> None:
    refuses(lambda: leads_needed_for_target(50, 0))
    refuses(lambda: leads_needed_for_target(50, 10_001))
