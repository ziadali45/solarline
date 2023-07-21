"""Exact-value tests for procurement and inventory arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.procurement_math import (
    bulk_discount_bp_for_quantity,
    economic_order_quantity_units,
    landed_cost_cents,
    lead_time_buffer_days,
    minimum_order_shortfall_units,
    payment_terms_discount_value_cents,
    purchase_price_variance_cents,
    reorder_point_units,
    spare_ratio_bp,
    stockout_risk_bp,
    supplier_score_bp,
    warranty_claim_rate_bp,
)


def test_landed_cost_cents() -> None:
    assert landed_cost_cents(10_000, 10, 5000, 1000) == 115_500
    assert landed_cost_cents(10_000, 10, 5000, 0) == 105_000
    assert landed_cost_cents(0, 1, 0, 10_000) == 0
    with pytest.raises(InputError):
        landed_cost_cents(10_000, 0, 5000, 1000)
    with pytest.raises(InputError):
        landed_cost_cents(10_000, 10, -5000, 1000)
    with pytest.raises(InputError):
        landed_cost_cents(10_000, 10, 5000, 10_001)


def test_bulk_discount_bp_for_quantity() -> None:
    assert bulk_discount_bp_for_quantity(0) == 0
    assert bulk_discount_bp_for_quantity(49) == 0
    assert bulk_discount_bp_for_quantity(50) == 250
    assert bulk_discount_bp_for_quantity(99) == 250
    assert bulk_discount_bp_for_quantity(100) == 500
    assert bulk_discount_bp_for_quantity(499) == 500
    assert bulk_discount_bp_for_quantity(500) == 750
    assert bulk_discount_bp_for_quantity(999) == 750
    assert bulk_discount_bp_for_quantity(1000) == 1000
    with pytest.raises(InputError):
        bulk_discount_bp_for_quantity(-1)


def test_lead_time_buffer_days() -> None:
    assert lead_time_buffer_days(30, 2000) == 6
    assert lead_time_buffer_days(31, 1000) == 4
    assert lead_time_buffer_days(30, 0) == 0
    assert lead_time_buffer_days(0, 5000) == 0
    with pytest.raises(InputError):
        lead_time_buffer_days(-30, 2000)
    with pytest.raises(InputError):
        lead_time_buffer_days(30, 10_001)


def test_reorder_point_units() -> None:
    assert reorder_point_units(20, 14, 50) == 330
    assert reorder_point_units(0, 14, 0) == 0
    with pytest.raises(InputError):
        reorder_point_units(-20, 14, 50)
    with pytest.raises(InputError):
        reorder_point_units(20, 14, -50)


def test_economic_order_quantity_units() -> None:
    assert economic_order_quantity_units(10_000, 5000, 250) == 632
    assert economic_order_quantity_units(1, 1, 10_000) == 0
    with pytest.raises(InputError):
        economic_order_quantity_units(0, 5000, 250)
    with pytest.raises(InputError):
        economic_order_quantity_units(10_000, 0, 250)
    with pytest.raises(InputError):
        economic_order_quantity_units(10_000, 5000, 0)


def test_supplier_score_bp() -> None:
    assert supplier_score_bp(9000, 8000, 7000, 5000, 3000, 2000) == 8300
    assert supplier_score_bp(10_000, 10_000, 10_000, 10_000, 0, 0) == 10_000
    with pytest.raises(InputError):
        supplier_score_bp(9000, 8000, 7000, 5000, 3000, 1999)
    with pytest.raises(InputError):
        supplier_score_bp(10_001, 8000, 7000, 5000, 3000, 2000)
    with pytest.raises(InputError):
        supplier_score_bp(9000, 8000, 7000, -1, 5000, 5001)


def test_warranty_claim_rate_bp() -> None:
    assert warranty_claim_rate_bp(25, 1000) == 250
    assert warranty_claim_rate_bp(1200, 1000) == 12_000
    assert warranty_claim_rate_bp(0, 0) is None
    with pytest.raises(InputError):
        warranty_claim_rate_bp(5, 0)
    with pytest.raises(InputError):
        warranty_claim_rate_bp(-1, 1000)


def test_spare_ratio_bp() -> None:
    assert spare_ratio_bp(50, 1000) == 500
    assert spare_ratio_bp(1500, 1000) == 15_000
    assert spare_ratio_bp(0, 0) is None
    with pytest.raises(InputError):
        spare_ratio_bp(5, 0)
    with pytest.raises(InputError):
        spare_ratio_bp(-1, 1000)


def test_stockout_risk_bp() -> None:
    assert stockout_risk_bp(10, 10) == 5000
    assert stockout_risk_bp(0, 10) == 10_000
    assert stockout_risk_bp(20, 10) == 0
    assert stockout_risk_bp(25, 10) == 0
    assert stockout_risk_bp(5, 0) == 0
    with pytest.raises(InputError):
        stockout_risk_bp(-1, 10)


def test_purchase_price_variance_cents() -> None:
    assert purchase_price_variance_cents(10_500, 10_000, 20) == 10_000
    assert purchase_price_variance_cents(9500, 10_000, 20) == -10_000
    assert purchase_price_variance_cents(10_000, 10_000, 20) == 0
    with pytest.raises(InputError):
        purchase_price_variance_cents(10_500, 10_000, 0)


def test_payment_terms_discount_value_cents() -> None:
    assert payment_terms_discount_value_cents(100_000, 200, 10, 10) == 2000
    assert payment_terms_discount_value_cents(100_000, 200, 9, 10) == 2000
    assert payment_terms_discount_value_cents(100_000, 200, 11, 10) == 0
    assert payment_terms_discount_value_cents(100_000, 0, 10, 10) == 0
    with pytest.raises(InputError):
        payment_terms_discount_value_cents(100_000, 10_001, 10, 10)
    with pytest.raises(InputError):
        payment_terms_discount_value_cents(100_000, 200, -1, 10)


def test_minimum_order_shortfall_units() -> None:
    assert minimum_order_shortfall_units(30, 50) == 20
    assert minimum_order_shortfall_units(50, 50) == 0
    assert minimum_order_shortfall_units(60, 50) == 0
    assert minimum_order_shortfall_units(0, 0) == 0
    with pytest.raises(InputError):
        minimum_order_shortfall_units(-1, 50)
