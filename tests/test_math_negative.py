"""Every arithmetic entry point refuses negative or impossible input."""

from collections.abc import Callable

import pytest

from solarline import (
    battery_math,
    electrical_math,
    errors,
    finance_math,
    reliability_math,
    yield_math,
)

CASES: list[Callable[[], object]] = [
    lambda: yield_math.apply_loss_bp(-1, 0),
    lambda: yield_math.annual_yield_wh(0, 1500, 0, 0),
    lambda: yield_math.performance_ratio_bp(-1, 100),
    lambda: yield_math.capacity_factor_bp(100, 0),
    lambda: yield_math.degraded_yield_wh(100, 10001, 2),
    lambda: yield_math.lifetime_yield_wh(100, 0, 0),
    lambda: yield_math.co2_avoided_grams(-1, 450),
    lambda: yield_math.panels_needed(100, 0),
    lambda: yield_math.area_needed_m2(-1, 22700),
    lambda: electrical_math.string_voc_mv(0, 10),
    lambda: electrical_math.cold_voc_mv(49800, -1, 10),
    lambda: electrical_math.max_series_panels(0, 49800),
    lambda: electrical_math.parallel_isc_ma(13900, 0),
    lambda: electrical_math.dc_ac_ratio_bp(10000, 0),
    lambda: electrical_math.cable_loss_bp(-1, 10, 4, 400),
    lambda: electrical_math.fuse_rating_a(0, 15600),
    lambda: electrical_math.clipping_loss_wh(0, 10000, 500),
    lambda: battery_math.usable_wh(0, 9000),
    lambda: battery_math.autonomy_hours(100, 0),
    lambda: battery_math.round_trip_wh(-1, 9200),
    lambda: battery_math.cycles_used(100, 0),
    lambda: battery_math.remaining_cycles(0, 100, 100),
    lambda: battery_math.state_of_health_bp(100, 0),
    lambda: battery_math.charge_time_minutes(100, 0),
    lambda: finance_math.quote_total_cents(-1, 0, 0),
    lambda: finance_math.line_total_cents(0, 100),
    lambda: finance_math.price_per_watt_cents(100, 0),
    lambda: finance_math.annual_saving_cents(-1, 30, 0, 8),
    lambda: finance_math.payback_months(-1, 100),
    lambda: finance_math.loan_payment_cents(100, -1, 12),
    lambda: finance_math.margin_bp(0, 50),
    lambda: reliability_math.availability_bp(-1, 8760),
    lambda: reliability_math.mtbf_hours(-1, 2),
    lambda: reliability_math.sla_met_bp(11, 10),
    lambda: reliability_math.next_due_date("2027-01-01", 0),
]


@pytest.mark.parametrize("call", CASES)
def test_negative_inputs_refused(call: Callable[[], object]) -> None:
    with pytest.raises(errors.InputError) as caught:
        call()
    assert caught.value.exit_code == 2
