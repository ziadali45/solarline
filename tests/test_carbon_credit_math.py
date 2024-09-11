"""Exact-value and refusal tests for carbon-credit accounting."""

from solarline.carbon_credit_math import (
    avoided_kg,
    buffer_release_credits,
    buffer_withheld_credits,
    credit_balance_credits,
    credit_revenue_cents,
    creditable_kg,
    credits_to_offset_kg,
    effective_price_per_gross_credit_cents,
    gross_credits,
    issuance_rate_bp,
    net_credit_revenue_cents,
    net_issuable_credits,
    remaining_buffer_credits,
    verification_cost_per_credit_cents,
)
from tests.conftest import refuses


def test_avoided_mass_in_whole_kilograms() -> None:
    assert avoided_kg(10_000_000, 700) == 7_000
    assert avoided_kg(999_999, 700) == 699
    assert avoided_kg(0, 700) == 0


def test_creditable_mass_after_both_adjustments() -> None:
    assert creditable_kg(7_000, 9_000, 1_000) == 5_670
    assert creditable_kg(7_000, 10_000, 0) == 7_000
    assert creditable_kg(7_000, 0, 1_000) == 0


def test_only_whole_tonnes_become_credits() -> None:
    assert gross_credits(5_670) == 5
    assert gross_credits(999) == 0
    assert gross_credits(1_000) == 1


def test_buffer_withholding_and_net_issuance() -> None:
    assert buffer_withheld_credits(100, 1_500) == 15
    assert buffer_withheld_credits(5, 2_000) == 1
    assert net_issuable_credits(100, 1_500) == 85
    assert net_issuable_credits(5, 2_000) == 4
    assert net_issuable_credits(100, 0) == 100


def test_issuance_rate_and_unknown() -> None:
    assert issuance_rate_bp(85, 100) == 8_500
    assert issuance_rate_bp(100, 100) == 10_000
    assert issuance_rate_bp(0, 0) is None


def test_buffer_release_and_what_remains() -> None:
    assert buffer_release_credits(15, 5_000) == 7
    assert remaining_buffer_credits(15, 7) == 8
    assert remaining_buffer_credits(15, 15) == 0


def test_credit_revenue_and_verification_cost_per_credit() -> None:
    assert credit_revenue_cents(85, 2_500) == 212_500
    assert verification_cost_per_credit_cents(10_000, 85) == 117
    assert verification_cost_per_credit_cents(100, 0) is None


def test_net_revenue_after_verification_and_registry() -> None:
    assert net_credit_revenue_cents(212_500, 10_000, 2_500) == 200_000
    assert net_credit_revenue_cents(100, 200, 50) == -150


def test_credits_to_offset_round_up() -> None:
    assert credits_to_offset_kg(5_670) == 6
    assert credits_to_offset_kg(6_000) == 6
    assert credits_to_offset_kg(0) == 0


def test_credit_balance_is_signed() -> None:
    assert credit_balance_credits(85, 90) == -5
    assert credit_balance_credits(95, 90) == 5


def test_effective_price_per_gross_credit_signed() -> None:
    assert effective_price_per_gross_credit_cents(200_000, 100) == 2_000
    assert effective_price_per_gross_credit_cents(-150, 100) == -1
    assert effective_price_per_gross_credit_cents(100, 0) is None


def test_releasing_more_buffer_than_held_is_refused() -> None:
    refuses(lambda: remaining_buffer_credits(15, 16))
    refuses(lambda: issuance_rate_bp(101, 100))


def test_adjustment_shares_outside_bp_are_refused() -> None:
    refuses(lambda: creditable_kg(7_000, 10_001, 1_000))
    refuses(lambda: creditable_kg(7_000, 9_000, -1))
    refuses(lambda: buffer_withheld_credits(100, 10_001))
    refuses(lambda: net_issuable_credits(100, -1))
    refuses(lambda: buffer_release_credits(15, 10_001))


def test_negative_mass_credits_and_money_are_refused() -> None:
    refuses(lambda: avoided_kg(-1, 700))
    refuses(lambda: gross_credits(-1))
    refuses(lambda: credit_revenue_cents(-1, 2_500))
    refuses(lambda: verification_cost_per_credit_cents(-1, 85))
    refuses(lambda: net_credit_revenue_cents(212_500, -1, 2_500))
    refuses(lambda: credits_to_offset_kg(-1))
    refuses(lambda: credit_balance_credits(-1, 90))
    refuses(lambda: effective_price_per_gross_credit_cents(100, -1))
