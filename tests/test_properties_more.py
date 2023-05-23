"""Seeded properties: electrical, battery, reliability, finance."""

import random

import pytest

from solarline import battery_math, electrical_math, finance_math, reliability_math
from solarline.errors import InputError

RNG = random.Random(20261226)


def test_string_voc_scales_with_series() -> None:
    for _ in range(200):
        voc = RNG.randint(30000, 60000)
        series = RNG.randint(1, 30)
        assert electrical_math.string_voc_mv(voc, series) == voc * series


def test_cold_voc_never_below_nominal() -> None:
    for _ in range(200):
        voc = RNG.randint(100000, 1000000)
        cold = electrical_math.cold_voc_mv(voc, RNG.randint(0, 50), RNG.randint(0, 40))
        assert cold >= voc


def test_max_series_respects_limit() -> None:
    for _ in range(200):
        limit_v = RNG.randint(600, 1500)
        voc = RNG.randint(30000, 60000)
        series = electrical_math.max_series_panels(limit_v, voc)
        assert series * voc <= limit_v * 1000
        assert (series + 1) * voc > limit_v * 1000


def test_dc_ac_ratio_monotonic() -> None:
    for _ in range(100):
        rated = RNG.randint(3000, 30000)
        small = electrical_math.dc_ac_ratio_bp(rated, rated)
        large = electrical_math.dc_ac_ratio_bp(rated * 2, rated)
        assert small == 10000
        assert large == 20000


def test_battery_autonomy_bounds() -> None:
    for _ in range(100):
        capacity = RNG.randint(1000, 50000)
        load = RNG.randint(100, 5000)
        hours = battery_math.autonomy_hours(battery_math.usable_wh(capacity, 9000), load) * 100
        assert hours >= 0
        assert hours <= capacity * 100 // load + 100


def test_payback_unknown_without_saving() -> None:
    for _ in range(50):
        cost = RNG.randint(1, 10000000)
        assert finance_math.payback_months(cost, 0) is None
        with pytest.raises(InputError):
            finance_math.payback_months(cost, -100)


def test_margin_bounds() -> None:
    for _ in range(100):
        revenue = RNG.randint(1, 10000000)
        cost = RNG.randint(0, revenue)
        margin = finance_math.margin_bp(revenue, cost)
        assert 0 <= margin <= 10000


def test_availability_bounds() -> None:
    for _ in range(100):
        total = RNG.randint(1, 10000)
        down = RNG.randint(0, total)
        value = reliability_math.availability_bp(total - down, total)
        assert 0 <= value <= 10000


def test_negative_inputs_refused() -> None:
    with pytest.raises(InputError):
        electrical_math.string_voc_mv(-1, 10)
    with pytest.raises(InputError):
        battery_math.usable_wh(-100, 9000)
    with pytest.raises(InputError):
        finance_math.quote_total_cents(-1, 0, 0)
