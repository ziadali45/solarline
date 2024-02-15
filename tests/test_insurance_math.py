"""Exact-value, boundary and refusal tests for insurance arithmetic."""

import pytest

from solarline.insurance_math import (
    aggregate_limit_erosion_bp,
    business_interruption_indemnity_cents,
    claim_reserve_cents,
    deductible_exposure_cents,
    expected_loss_cents,
    loss_ratio_bp,
    parametric_payout_cents,
    premium_per_mw_cents,
    probable_maximum_loss_share_bp,
    reinstatement_premium_cents,
    risk_loading_cents,
    subrogation_recovery_cents,
)
from tests.conftest import refuses


def test_premium_normalised_per_megawatt() -> None:
    assert premium_per_mw_cents(1500000, 2500000) == 600000
    assert premium_per_mw_cents(1500000, 1000000) == 1500000
    assert premium_per_mw_cents(1500000, 0) is None
    refuses(lambda: premium_per_mw_cents(-1, 2500000))


@pytest.mark.parametrize(
    ("claim", "flat", "share_bp", "expected"),
    [
        (1000000, 25000, 500, 50000),
        (1000000, 25000, 100, 25000),
        (10000, 25000, 500, 10000),
        (0, 25000, 500, 0),
    ],
)
def test_deductible_is_greater_of_flat_or_share(
    claim: int, flat: int, share_bp: int, expected: int
) -> None:
    assert deductible_exposure_cents(claim, flat, share_bp) == expected


def test_business_interruption_waits_before_paying() -> None:
    assert business_interruption_indemnity_cents(50000, 10, 3, 8000) == 280000
    assert business_interruption_indemnity_cents(50000, 3, 3, 8000) == 0
    assert business_interruption_indemnity_cents(50000, 2, 3, 8000) == 0
    refuses(lambda: business_interruption_indemnity_cents(50000, 10, 3, 10001))


def test_expected_loss_applies_frequency_then_severity() -> None:
    assert expected_loss_cents(100000000, 200, 4000) == 800000
    assert expected_loss_cents(100000000, 0, 4000) == 0
    assert expected_loss_cents(100000000, 200, 0) == 0
    refuses(lambda: expected_loss_cents(100000000, 10001, 4000))


def test_risk_loading_adds_margin_and_expenses() -> None:
    assert risk_loading_cents(800000, 2500, 50000) == 250000
    assert risk_loading_cents(800000, 0, 50000) == 50000
    assert risk_loading_cents(0, 2500, 0) == 0
    refuses(lambda: risk_loading_cents(800000, 50001, 0))


def test_claim_reserve_develops_then_nets_paid() -> None:
    assert claim_reserve_cents(1000000, 2000, 400000) == 800000
    assert claim_reserve_cents(1000000, 0, 1000000) == 0
    assert claim_reserve_cents(1000000, 2000, 1500000) == -300000
    refuses(lambda: claim_reserve_cents(1000000, 2000, -1))


def test_subrogation_recovery_nets_pursuit_costs() -> None:
    assert subrogation_recovery_cents(1000000, 7000, 50000) == 650000
    assert subrogation_recovery_cents(1000000, 1000, 200000) == -100000
    refuses(lambda: subrogation_recovery_cents(1000000, 10001, 0))


def test_parametric_payout_per_unit_over_trigger() -> None:
    assert parametric_payout_cents(50, 60, 10000, 250000) == 100000
    assert parametric_payout_cents(50, 80, 10000, 250000) == 250000
    assert parametric_payout_cents(50, 50, 10000, 250000) == 0
    assert parametric_payout_cents(50, 40, 10000, 250000) == 0
    refuses(lambda: parametric_payout_cents(50, 60, -1, 250000))


def test_aggregate_erosion_can_outrun_the_limit() -> None:
    assert aggregate_limit_erosion_bp(750000, 1000000) == 7500
    assert aggregate_limit_erosion_bp(1200000, 1000000) == 12000
    assert aggregate_limit_erosion_bp(750000, 0) is None
    refuses(lambda: aggregate_limit_erosion_bp(-1, 1000000))


def test_reinstatement_premium_is_pro_rata_to_limit_used() -> None:
    assert reinstatement_premium_cents(1200000, 250000, 1000000, 8000) == 240000
    assert reinstatement_premium_cents(1200000, 0, 1000000, 8000) == 0
    assert reinstatement_premium_cents(1200000, 250000, 0, 8000) is None
    refuses(lambda: reinstatement_premium_cents(1200000, 1000001, 1000000, 8000))


def test_loss_ratio_against_earned_premium() -> None:
    assert loss_ratio_bp(650000, 1000000) == 6500
    assert loss_ratio_bp(1200000, 1000000) == 12000
    assert loss_ratio_bp(650000, 0) is None
    refuses(lambda: loss_ratio_bp(650000, -1))


def test_pml_share_of_sum_insured() -> None:
    assert probable_maximum_loss_share_bp(40000000, 100000000) == 4000
    assert probable_maximum_loss_share_bp(100000000, 100000000) == 10000
    assert probable_maximum_loss_share_bp(0, 0) is None
    refuses(lambda: probable_maximum_loss_share_bp(100000001, 100000000))
