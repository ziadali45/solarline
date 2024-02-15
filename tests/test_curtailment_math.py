"""Exact-value, boundary and refusal tests for curtailment arithmetic."""

from solarline.curtailment_math import (
    avoided_curtailment_wh,
    compensation_value_cents,
    curtailed_share_bp,
    curtailment_cap_headroom_wh,
    curtailment_trend_bp,
    deemed_generation_wh,
    dispatch_down_hours_x100,
    export_limit_utilisation_bp,
    grid_constraint_loss_cents,
    instruction_compliance_bp,
    negative_price_exposure_cents,
    spill_value_cents,
)
from tests.conftest import refuses


def test_curtailed_share_of_available() -> None:
    assert curtailed_share_bp(2500, 10000) == 2500
    assert curtailed_share_bp(0, 10000) == 0
    assert curtailed_share_bp(10000, 10000) == 10000
    assert curtailed_share_bp(0, 0) is None
    refuses(lambda: curtailed_share_bp(10001, 10000))
    refuses(lambda: curtailed_share_bp(-1, 10000))


def test_compensation_prices_then_applies_share() -> None:
    # 123.456 kWh at 850c floors to 104937c; 90% of that is 94443c.
    assert compensation_value_cents(123456, 850, 9000) == 94443
    assert compensation_value_cents(100000, 800, 10000) == 80000
    assert compensation_value_cents(100000, 800, 0) == 0
    refuses(lambda: compensation_value_cents(100000, 800, 10001))


def test_dispatch_down_equivalent_hours() -> None:
    assert dispatch_down_hours_x100(123456, 10000) == 1234
    assert dispatch_down_hours_x100(10000, 10000) == 100
    assert dispatch_down_hours_x100(0, 10000) == 0
    assert dispatch_down_hours_x100(5000, 0) is None
    refuses(lambda: dispatch_down_hours_x100(5000, -1))


def test_negative_price_exposure_is_a_positive_cost() -> None:
    assert negative_price_exposure_cents(50000, -320) == 16000
    assert negative_price_exposure_cents(50000, 0) == 0
    assert negative_price_exposure_cents(0, -320) == 0
    refuses(lambda: negative_price_exposure_cents(50000, 1))
    refuses(lambda: negative_price_exposure_cents(50000, -100001))


def test_cap_headroom_goes_negative_on_breach() -> None:
    assert curtailment_cap_headroom_wh(500, 1000000, 30000) == 20000
    assert curtailment_cap_headroom_wh(500, 1000000, 50000) == 0
    assert curtailment_cap_headroom_wh(500, 1000000, 70000) == -20000
    refuses(lambda: curtailment_cap_headroom_wh(10001, 1000000, 0))


def test_deemed_generation_adds_credited_share() -> None:
    assert deemed_generation_wh(900000, 100000, 9500) == 995000
    assert deemed_generation_wh(900000, 100000, 0) == 900000
    assert deemed_generation_wh(0, 100000, 10000) == 100000
    refuses(lambda: deemed_generation_wh(-1, 100000, 9500))


def test_grid_constraint_loss_beyond_export_ceiling() -> None:
    # A 5 kW limit over 24 h carries 120 kWh; 80 kWh spills at 800c.
    assert grid_constraint_loss_cents(200000, 5000, 24, 800) == 64000
    assert grid_constraint_loss_cents(120000, 5000, 24, 800) == 0
    assert grid_constraint_loss_cents(100000, 5000, 24, 800) == 0
    refuses(lambda: grid_constraint_loss_cents(200000, 5000, 0, 800))


def test_export_limit_utilisation() -> None:
    assert export_limit_utilisation_bp(90000, 5000, 24) == 7500
    assert export_limit_utilisation_bp(120000, 5000, 24) == 10000
    assert export_limit_utilisation_bp(0, 0, 24) is None
    refuses(lambda: export_limit_utilisation_bp(120001, 5000, 24))
    refuses(lambda: export_limit_utilisation_bp(0, 5000, 0))


def test_spill_value_at_a_discount() -> None:
    assert spill_value_cents(40000, 800, 2500) == 24000
    assert spill_value_cents(40000, 800, 0) == 32000
    assert spill_value_cents(40000, 800, 10000) == 0
    refuses(lambda: spill_value_cents(40000, -1, 2500))


def test_curtailment_trend_is_signed() -> None:
    assert curtailment_trend_bp(8000, 100000, 5000, 100000) == 300
    assert curtailment_trend_bp(3000, 100000, 5000, 100000) == -200
    assert curtailment_trend_bp(5000, 100000, 5000, 100000) == 0
    assert curtailment_trend_bp(0, 0, 5000, 100000) is None
    assert curtailment_trend_bp(5000, 100000, 0, 0) is None


def test_storage_rescues_only_what_it_can_cycle() -> None:
    assert avoided_curtailment_wh(100000, 30000, 8500, 2) == 51000
    assert avoided_curtailment_wh(40000, 30000, 8500, 2) == 34000
    assert avoided_curtailment_wh(100000, 30000, 8500, 0) == 0
    refuses(lambda: avoided_curtailment_wh(100000, 30000, 10001, 2))


def test_instruction_compliance_reports_over_delivery() -> None:
    assert instruction_compliance_bp(5000, 4500) == 9000
    assert instruction_compliance_bp(5000, 5000) == 10000
    assert instruction_compliance_bp(5000, 5500) == 11000
    assert instruction_compliance_bp(0, 0) is None
    refuses(lambda: instruction_compliance_bp(5000, -1))
