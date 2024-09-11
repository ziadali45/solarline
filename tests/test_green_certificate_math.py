"""Exact-value and refusal tests for green-certificate arithmetic."""

from solarline.green_certificate_math import (
    average_certificate_price_cents,
    banked_surplus_certificates,
    certificate_coverage_bp,
    certificate_revenue_cents,
    certificate_shortfall,
    certificate_shortfall_penalty_cents,
    certificates_issued,
    certificates_to_buy,
    compliance_rate_bp,
    expiry_loss_certificates,
    net_certificate_position_cents,
    residual_wh_toward_next_certificate,
    surrender_obligation_certificates,
    surviving_banked_certificates,
)
from tests.conftest import refuses


def test_whole_megawatt_hours_mint_certificates() -> None:
    assert certificates_issued(5_500_000) == 5
    assert certificates_issued(999_999) == 0
    assert certificates_issued(1_000_000) == 1


def test_residual_generation_carries_forward() -> None:
    assert residual_wh_toward_next_certificate(5_500_000) == 500_000
    assert residual_wh_toward_next_certificate(5_000_000) == 0


def test_surrender_obligation_rounds_up() -> None:
    assert surrender_obligation_certificates(20_000_000, 1_500) == 3
    assert surrender_obligation_certificates(1_000_000, 1) == 1
    assert surrender_obligation_certificates(0, 1_500) == 0


def test_shortfall_and_banked_surplus() -> None:
    assert certificate_shortfall(5, 3) == 2
    assert certificate_shortfall(3, 5) == 0
    assert banked_surplus_certificates(5, 3) == 2
    assert banked_surplus_certificates(3, 3) == 0


def test_certificates_to_buy_after_banked_stock() -> None:
    assert certificates_to_buy(10, 6, 3) == 1
    assert certificates_to_buy(10, 6, 5) == 0
    assert certificates_to_buy(10, 0, 0) == 10


def test_shortfall_penalty_at_scheme_multiplier() -> None:
    assert certificate_shortfall_penalty_cents(2, 4_000, 15_000) == 12_000
    assert certificate_shortfall_penalty_cents(1, 4_000, 20_000) == 8_000
    assert certificate_shortfall_penalty_cents(0, 4_000, 15_000) == 0


def test_compliance_rate_and_unknown() -> None:
    assert compliance_rate_bp(3, 3) == 10_000
    assert compliance_rate_bp(2, 3) == 6_666
    assert compliance_rate_bp(0, 0) is None


def test_coverage_over_one_hundred_percent_is_a_surplus() -> None:
    assert certificate_coverage_bp(5, 3) == 16_666
    assert certificate_coverage_bp(3, 3) == 10_000
    assert certificate_coverage_bp(5, 0) is None


def test_certificate_revenue() -> None:
    assert certificate_revenue_cents(2, 3_500) == 7_000
    assert certificate_revenue_cents(0, 3_500) == 0


def test_expiry_takes_its_share_of_banked_stock() -> None:
    assert expiry_loss_certificates(10, 3_000) == 3
    assert expiry_loss_certificates(7, 3_333) == 2
    assert surviving_banked_certificates(10, 3_000) == 7
    assert surviving_banked_certificates(7, 3_333) == 5


def test_net_position_and_average_price() -> None:
    assert net_certificate_position_cents(7_000, 12_000, 3_000) == -8_000
    assert net_certificate_position_cents(20_000, 0, 3_000) == 17_000
    assert average_certificate_price_cents(10_500, 3) == 3_500
    assert average_certificate_price_cents(100, 0) is None


def test_surrendering_more_than_held_is_refused() -> None:
    refuses(lambda: banked_surplus_certificates(3, 4))
    refuses(lambda: compliance_rate_bp(4, 3))


def test_obligation_and_expiry_shares_outside_bp_are_refused() -> None:
    refuses(lambda: surrender_obligation_certificates(20_000_000, 10_001))
    refuses(lambda: certificate_shortfall_penalty_cents(2, 4_000, 20_001))
    refuses(lambda: expiry_loss_certificates(10, -1))
    refuses(lambda: surviving_banked_certificates(10, 10_001))


def test_negative_generation_counts_and_money_are_refused() -> None:
    refuses(lambda: certificates_issued(-1))
    refuses(lambda: residual_wh_toward_next_certificate(-1))
    refuses(lambda: certificate_shortfall(-1, 3))
    refuses(lambda: certificates_to_buy(10, -1, 3))
    refuses(lambda: certificate_revenue_cents(2, -1))
    refuses(lambda: net_certificate_position_cents(7_000, -1, 3_000))
    refuses(lambda: average_certificate_price_cents(-1, 3))
    refuses(lambda: certificate_coverage_bp(-1, 3))
