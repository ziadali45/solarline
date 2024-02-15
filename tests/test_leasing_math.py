"""Exact-value, boundary and refusal tests for leasing arithmetic."""

from solarline.leasing_math import (
    buyout_price_cents,
    early_termination_fee_cents,
    escalated_rent_cents,
    insurance_pass_through_cents,
    late_fee_cents,
    lease_payment_split_cents,
    lease_residual_value_cents,
    lease_term_remaining_value_cents,
    lease_vs_buy_difference_cents,
    rent_abatement_cents,
    roof_rent_per_panel_cents,
    security_deposit_cover_months_x10,
)
from tests.conftest import refuses


def test_payment_split_sums_back_exactly() -> None:
    principal, interest = lease_payment_split_cents(100001, 6500)
    assert (principal, interest) == (65000, 35001)
    assert principal + interest == 100001
    assert lease_payment_split_cents(100001, 10000) == (100001, 0)
    assert lease_payment_split_cents(100001, 0) == (0, 100001)
    refuses(lambda: lease_payment_split_cents(100001, 10001))


def test_residual_is_unconsumed_share_of_life() -> None:
    assert lease_residual_value_cents(10000000, 10, 25) == 6000000
    assert lease_residual_value_cents(10000000, 25, 25) == 0
    assert lease_residual_value_cents(10000000, 0, 25) == 10000000
    refuses(lambda: lease_residual_value_cents(10000000, 26, 25))
    refuses(lambda: lease_residual_value_cents(10000000, 10, 0))


def test_buyout_adds_premium_and_arrears() -> None:
    assert buyout_price_cents(6000000, 500, 25000) == 6325000
    assert buyout_price_cents(6000001, 333, 0) == 6199802
    assert buyout_price_cents(6000000, 0, 0) == 6000000
    refuses(lambda: buyout_price_cents(6000000, 500, -1))


def test_lease_vs_buy_difference_is_signed() -> None:
    assert lease_vs_buy_difference_cents(100000, 12, 1000000, 50) == 161847
    assert lease_vs_buy_difference_cents(100000, 12, 1300000, 0) == -100000
    assert lease_vs_buy_difference_cents(100000, 12, 1200000, 0) == 0
    refuses(lambda: lease_vs_buy_difference_cents(100000, 0, 1000000, 50))
    refuses(lambda: lease_vs_buy_difference_cents(100000, 601, 1000000, 50))


def test_escalated_rent_compounds_at_anniversaries() -> None:
    rents = [escalated_rent_cents(100000, 300, year) for year in (1, 2, 3)]
    assert rents == [100000, 103000, 106090]
    refuses(lambda: escalated_rent_cents(100000, 300, 0))
    refuses(lambda: escalated_rent_cents(100000, 10001, 2))


def test_deposit_cover_in_tenths_of_a_month() -> None:
    assert security_deposit_cover_months_x10(250000, 100000) == 25
    assert security_deposit_cover_months_x10(150000, 100000) == 15
    assert security_deposit_cover_months_x10(0, 100000) == 0
    assert security_deposit_cover_months_x10(250000, 0) is None


def test_late_fee_accrues_simple_and_caps() -> None:
    assert late_fee_cents(100000, 200, 3, 10000) == 6000
    assert late_fee_cents(100000, 200, 10, 10000) == 10000
    assert late_fee_cents(100000, 200, 0, 10000) == 0
    refuses(lambda: late_fee_cents(100000, 200, -1, 10000))


def test_insurance_pass_through_prorates_months() -> None:
    assert insurance_pass_through_cents(120000, 6000, 7) == 42000
    assert insurance_pass_through_cents(120000, 6000, 12) == 72000
    assert insurance_pass_through_cents(120000, 6000, 0) == 0
    refuses(lambda: insurance_pass_through_cents(120000, 6000, 13))


def test_roof_rent_per_panel_rounds_up() -> None:
    assert roof_rent_per_panel_cents(100001, 3) == 33334
    assert roof_rent_per_panel_cents(99999, 3) == 33333
    assert roof_rent_per_panel_cents(100001, 0) is None
    refuses(lambda: roof_rent_per_panel_cents(-1, 3))


def test_remaining_term_value_discounts_yearly_blocks() -> None:
    assert lease_term_remaining_value_cents(100000, 12, 1000) == 1200000
    assert lease_term_remaining_value_cents(100000, 30, 1000) == 2786772
    assert lease_term_remaining_value_cents(100000, 0, 1000) == 0
    assert lease_term_remaining_value_cents(100000, 24, 0) == 2400000
    refuses(lambda: lease_term_remaining_value_cents(100000, 601, 1000))


def test_early_termination_fee_can_be_a_credit() -> None:
    assert early_termination_fee_cents(100000, 24, 5000, 200000) == 1000000
    assert early_termination_fee_cents(100000, 24, 5000, 2000000) == -800000
    refuses(lambda: early_termination_fee_cents(100000, 24, 10001, 0))


def test_rent_abatement_uses_actual_month_length() -> None:
    assert rent_abatement_cents(310000, 10, 31, 5000) == 50000
    assert rent_abatement_cents(280000, 7, 28, 10000) == 70000
    assert rent_abatement_cents(310000, 0, 31, 5000) == 0
    refuses(lambda: rent_abatement_cents(310000, 32, 31, 5000))
    refuses(lambda: rent_abatement_cents(310000, 10, 27, 5000))


def test_deposit_cover_refuses_negative_inputs() -> None:
    refuses(lambda: security_deposit_cover_months_x10(-1, 100000))
    refuses(lambda: security_deposit_cover_months_x10(250000, -1))
    assert security_deposit_cover_months_x10(100000, 300000) == 3
