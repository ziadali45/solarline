"""Math edges: zero, bounds, unknown ratios, exact integer results."""

import pytest

from solarline import battery_math, reliability_math, yield_math
from solarline.errors import InputError


def test_apply_loss_bounds() -> None:
    assert yield_math.apply_loss_bp(1000000, 0) == 1000000
    assert yield_math.apply_loss_bp(1000000, 10000) == 0
    assert yield_math.apply_loss_bp(1000000, 1400) == 860000
    with pytest.raises(InputError):
        yield_math.apply_loss_bp(1000, 10001)


def test_annual_yield_exact() -> None:
    assert yield_math.annual_yield_wh(10000, 1500, 1000, 1400) == 11610000
    with pytest.raises(InputError):
        yield_math.annual_yield_wh(0, 1500, 1000, 1400)


def test_performance_ratio() -> None:
    assert yield_math.performance_ratio_bp(9000, 10000) == 9000
    assert yield_math.performance_ratio_bp(11000, 10000) == 11000
    with pytest.raises(InputError):
        yield_math.performance_ratio_bp(9000, 0)


def test_capacity_factor() -> None:
    # 10 kW at 15% capacity factor yields 13140 kWh a year.
    assert yield_math.capacity_factor_bp(13140000, 10000) == 1500


def test_degradation_and_lifetime() -> None:
    first = 10000000
    assert yield_math.degraded_yield_wh(first, 50, 1) == first
    assert yield_math.degraded_yield_wh(first, 50, 2) == 9950000
    lifetime = yield_math.lifetime_yield_wh(first, 50, 25)
    assert 25 * 9000000 < lifetime < 25 * first


def test_co2_and_panels_and_area() -> None:
    assert yield_math.co2_avoided_grams(1000000, 400) == 400000
    assert yield_math.panels_needed(10000, 550) == 19
    assert yield_math.panels_needed(10450, 550) == 19
    assert yield_math.area_needed_m2(19, 22700) == 44


def test_battery_edges() -> None:
    assert battery_math.usable_wh(10000, 9000) == 9000
    assert battery_math.autonomy_hours(9000, 1000) == 9
    assert battery_math.round_trip_wh(10000, 9000) == 9000
    assert battery_math.cycles_used(90000, 9000) == 10
    assert battery_math.remaining_cycles(6000, 90000, 9000) == 5990
    assert battery_math.state_of_health_bp(9000, 10000) == 9000
    assert battery_math.charge_time_minutes(9000, 3000) == 180


def test_reliability_edges() -> None:
    assert reliability_math.availability_bp(8760, 8760) == 10000
    assert reliability_math.mtbf_hours(8760, 0) is None
    assert reliability_math.mtbf_hours(8760, 4) == 2190
    assert reliability_math.age_days("2027-01-01", "2027-01-31") == 30
    assert reliability_math.sla_met_bp(0, 0) is None
    assert reliability_math.sla_met_bp(9, 10) == 9000
    assert reliability_math.next_due_date("2027-01-01", 180) == "2027-06-30"
    assert reliability_math.warranty_days_remaining("2027-12-31", "2027-01-01") == 364


def test_ageing_buckets() -> None:
    buckets = [reliability_math.ageing_bucket(d) for d in (0, 15, 45, 75, 120)]
    assert buckets == ["0_30", "0_30", "31_60", "61_90", "over_90"]
