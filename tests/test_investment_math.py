"""Exact-value, boundary and refusal tests for investment arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.investment_math import (
    break_even_tariff_cents_per_kwh,
    debt_service_coverage_bp,
    depreciation_year_value_cents,
    equity_payback_years_x10,
    insurance_premium_cents,
    irr_approx_bp,
    lcoe_cents_per_kwh,
    npv_cents,
    om_escalation_cents,
    refinancing_saving_cents,
    residual_value_cents,
    tax_credit_value_cents,
)


def test_npv_integer_discount_loop() -> None:
    assert npv_cents(100000, (30000, 30000, 30000), 1000) == -25398
    assert npv_cents(100000, (60000, 60000), 0) == 20000
    assert npv_cents(0, (11000,), 1000) == 10000


def test_npv_refusals() -> None:
    with pytest.raises(InputError):
        npv_cents(-1, (30000,), 1000)
    with pytest.raises(InputError):
        npv_cents(100000, (), 1000)
    with pytest.raises(InputError):
        npv_cents(100000, (30000,), 10001)
    with pytest.raises(InputError):
        npv_cents(100000, (1,) * 51, 1000)


def test_irr_bisection_exact_bp() -> None:
    assert irr_approx_bp(100000, 60000, 2) == 1306


def test_irr_none_outside_bracket() -> None:
    assert irr_approx_bp(100000, 40000, 2) is None
    assert irr_approx_bp(100000, 50000, 2) is None
    assert irr_approx_bp(10000, 30000, 1) is None
    assert irr_approx_bp(100000, -1000, 5) is None


def test_irr_refusals() -> None:
    with pytest.raises(InputError):
        irr_approx_bp(0, 60000, 2)
    with pytest.raises(InputError):
        irr_approx_bp(100000, 60000, 0)
    with pytest.raises(InputError):
        irr_approx_bp(100000, 60000, 51)


def test_lcoe_rounds_up_and_none() -> None:
    assert lcoe_cents_per_kwh(100001, 1000) == 101
    assert lcoe_cents_per_kwh(100000, 1000) == 100
    assert lcoe_cents_per_kwh(0, 1000) == 0
    assert lcoe_cents_per_kwh(100, 0) is None
    with pytest.raises(InputError):
        lcoe_cents_per_kwh(-1, 1000)


def test_debt_service_coverage() -> None:
    assert debt_service_coverage_bp(120000, 100000) == 12000
    assert debt_service_coverage_bp(100000, 100000) == 10000
    assert debt_service_coverage_bp(-50000, 100000) == -5000
    assert debt_service_coverage_bp(100, 0) is None
    with pytest.raises(InputError):
        debt_service_coverage_bp(100, -1)


def test_equity_payback_tenths_of_year() -> None:
    assert equity_payback_years_x10(100000, 30000) == 34
    assert equity_payback_years_x10(90000, 30000) == 30
    assert equity_payback_years_x10(0, 30000) == 0
    assert equity_payback_years_x10(100000, 0) is None
    assert equity_payback_years_x10(100000, -1) is None
    with pytest.raises(InputError):
        equity_payback_years_x10(-1, 30000)


def test_tax_credit_value_floors() -> None:
    assert tax_credit_value_cents(100001, 3000) == 30000
    assert tax_credit_value_cents(100000, 10000) == 100000
    assert tax_credit_value_cents(100000, 0) == 0
    with pytest.raises(InputError):
        tax_credit_value_cents(100000, 10001)


def test_depreciation_straight_line_remainder_in_final_year() -> None:
    assert depreciation_year_value_cents(100001, 10000, 3, 1) == 30000
    assert depreciation_year_value_cents(100001, 10000, 3, 2) == 30000
    assert depreciation_year_value_cents(100001, 10000, 3, 3) == 30001
    assert depreciation_year_value_cents(10000, 10000, 3, 3) == 0


def test_depreciation_refusals() -> None:
    with pytest.raises(InputError):
        depreciation_year_value_cents(10000, 10001, 3, 1)
    with pytest.raises(InputError):
        depreciation_year_value_cents(10000, 0, 3, 4)
    with pytest.raises(InputError):
        depreciation_year_value_cents(10000, 0, 0, 1)
    with pytest.raises(InputError):
        depreciation_year_value_cents(10000, 0, 3, 0)


def test_residual_value_compound_decline() -> None:
    assert residual_value_cents(100000, 1000, 2) == 81000
    assert residual_value_cents(100000, 1000, 0) == 100000
    assert residual_value_cents(100000, 10000, 1) == 0
    with pytest.raises(InputError):
        residual_value_cents(100000, 10001, 2)
    with pytest.raises(InputError):
        residual_value_cents(100000, 1000, 51)


def test_insurance_premium_rounds_up() -> None:
    assert insurance_premium_cents(100001, 50) == 501
    assert insurance_premium_cents(100000, 50) == 500
    assert insurance_premium_cents(100000, 0) == 0
    with pytest.raises(InputError):
        insurance_premium_cents(-1, 50)


def test_om_escalation_compounds() -> None:
    assert om_escalation_cents(10000, 500, 2) == 11025
    assert om_escalation_cents(10000, 500, 0) == 10000
    assert om_escalation_cents(10000, 0, 10) == 10000
    with pytest.raises(InputError):
        om_escalation_cents(10000, 500, -1)


def test_refinancing_saving_signed() -> None:
    assert refinancing_saving_cents(10000, 9000, 24, 5000) == 19000
    assert refinancing_saving_cents(9000, 10000, 24, 5000) == -29000
    assert refinancing_saving_cents(10000, 10000, 24, 0) == 0
    with pytest.raises(InputError):
        refinancing_saving_cents(10000, 9000, 0, 5000)


def test_break_even_tariff_rounds_up_and_none() -> None:
    assert break_even_tariff_cents_per_kwh(100001, 1000) == 101
    assert break_even_tariff_cents_per_kwh(100000, 1000) == 100
    assert break_even_tariff_cents_per_kwh(100, 0) is None
    with pytest.raises(InputError):
        break_even_tariff_cents_per_kwh(100, -1)
