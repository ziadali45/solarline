"""Exact-value and refusal tests for ancillary-services arithmetic."""

from solarline.ancillary_services_math import (
    activation_energy_wh,
    activation_payment_cents,
    ancillary_availability_bp,
    frequency_response_payment_cents,
    headroom_after_reserve_w,
    net_ancillary_revenue_cents,
    non_delivery_charge_cents,
    required_reserve_w,
    reserve_capacity_w,
    reserve_holding_cost_cents,
    reserve_utilisation_bp,
    response_accuracy_bp,
    revenue_per_reserved_kw_cents,
    shortfall_energy_wh,
)
from tests.conftest import refuses


def test_reserve_slice_and_remaining_headroom() -> None:
    assert reserve_capacity_w(100_000, 2_000) == 20_000
    assert reserve_capacity_w(999, 3_333) == 332
    assert headroom_after_reserve_w(100_000, 20_000) == 80_000
    assert headroom_after_reserve_w(100_000, 100_000) == 0


def test_required_reserve_rounds_up() -> None:
    assert required_reserve_w(500_000, 1_500) == 75_000
    assert required_reserve_w(999, 3_333) == 333
    assert required_reserve_w(0, 1_500) == 0


def test_frequency_payment_scales_with_availability() -> None:
    assert frequency_response_payment_cents(20_000, 5, 100, 9_500) == 9_500
    assert frequency_response_payment_cents(20_000, 5, 100, 10_000) == 10_000
    assert frequency_response_payment_cents(1_500, 33, 1, 5_000) == 24
    assert frequency_response_payment_cents(20_000, 5, 100, 0) == 0


def test_activation_energy_and_payment() -> None:
    assert activation_energy_wh(20_000, 30) == 10_000
    assert activation_energy_wh(1_000, 7) == 116
    assert activation_payment_cents(10_000, 30) == 300
    assert activation_payment_cents(999, 30) == 29


def test_availability_accuracy_and_utilisation_rates() -> None:
    assert ancillary_availability_bp(5_700, 6_000) == 9_500
    assert response_accuracy_bp(19_000, 20_000) == 9_500
    assert reserve_utilisation_bp(10_000, 40_000) == 2_500
    assert ancillary_availability_bp(0, 0) is None
    assert response_accuracy_bp(0, 0) is None
    assert reserve_utilisation_bp(0, 0) is None


def test_shortfall_energy_is_what_never_arrived() -> None:
    assert shortfall_energy_wh(10_000, 9_000) == 1_000
    assert shortfall_energy_wh(10_000, 10_000) == 0


def test_non_delivery_charge_at_a_penalty_multiplier() -> None:
    assert non_delivery_charge_cents(1_000, 30, 15_000) == 45
    assert non_delivery_charge_cents(999, 30, 30_000) == 89
    assert non_delivery_charge_cents(1_000, 30, 10_000) == 30


def test_reserve_holding_cost_is_forgone_energy_income() -> None:
    assert reserve_holding_cost_cents(20_000, 100, 3) == 6_000
    assert reserve_holding_cost_cents(1_500, 1, 33) == 49


def test_net_revenue_signed_and_per_reserved_kw() -> None:
    assert net_ancillary_revenue_cents(9_500, 4_500, 6_000) == -1_000
    assert net_ancillary_revenue_cents(20_000, 1_000, 6_000) == 13_000
    assert revenue_per_reserved_kw_cents(13_000, 20_000) == 650
    assert revenue_per_reserved_kw_cents(100, 0) is None


def test_reserve_beyond_the_unit_is_refused() -> None:
    refuses(lambda: headroom_after_reserve_w(100_000, 100_001))
    refuses(lambda: shortfall_energy_wh(10_000, 10_001))
    refuses(lambda: response_accuracy_bp(20_001, 20_000))
    refuses(lambda: ancillary_availability_bp(6_001, 6_000))
    refuses(lambda: reserve_utilisation_bp(40_001, 40_000))


def test_shares_outside_their_bands_are_refused() -> None:
    refuses(lambda: reserve_capacity_w(100_000, 10_001))
    refuses(lambda: required_reserve_w(500_000, -1))
    refuses(lambda: frequency_response_payment_cents(20_000, 5, 100, 10_001))
    refuses(lambda: non_delivery_charge_cents(1_000, 30, 30_001))


def test_negative_power_energy_and_money_are_refused() -> None:
    refuses(lambda: activation_energy_wh(-1, 30))
    refuses(lambda: activation_payment_cents(10_000, -1))
    refuses(lambda: reserve_holding_cost_cents(20_000, -1, 3))
    refuses(lambda: net_ancillary_revenue_cents(20_000, -1, 6_000))
    refuses(lambda: revenue_per_reserved_kw_cents(-1, 20_000))
