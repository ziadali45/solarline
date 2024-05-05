"""Seeded properties over round-four commercial arithmetic."""

import random

from solarline import asset_lifecycle_math as asset
from solarline import crm_math as crm
from solarline import pipeline_math as pipe
from solarline import tariff_optimisation_math as tariff


def test_conversion_rate_bounded_and_monotone() -> None:
    rng = random.Random(20261226)
    for _ in range(200):
        leads = rng.randint(1, 5000)
        converted = rng.randint(0, leads)
        rate = crm.conversion_rate_bp(converted, leads)
        assert rate is not None and 0 <= rate <= 10000
        if converted < leads:
            higher = crm.conversion_rate_bp(converted + 1, leads)
            assert higher is not None and higher >= rate


def test_funnel_conversion_plus_dropoff_is_whole() -> None:
    rng = random.Random(7)
    for _ in range(200):
        entered = rng.randint(1, 1000)
        advanced = rng.randint(0, entered)
        conv = crm.funnel_stage_conversion_bp(advanced, entered)
        drop = crm.funnel_dropoff_bp(advanced, entered)
        assert conv is not None and drop is not None
        assert abs(conv + drop - 10000) <= 1


def test_weighted_value_never_exceeds_deal() -> None:
    rng = random.Random(11)
    for _ in range(200):
        deal = rng.randint(0, 10_000_000)
        win = rng.randint(0, 10000)
        assert 0 <= pipe.weighted_deal_value_cents(deal, win) <= deal


def test_required_pipeline_covers_target_at_win_rate() -> None:
    rng = random.Random(13)
    for _ in range(200):
        target = rng.randint(1, 5_000_000)
        win = rng.randint(100, 10000)
        required = pipe.required_pipeline_cents(target, win)
        assert required * win >= target * 10000


def test_shiftable_load_bounded_by_total() -> None:
    rng = random.Random(17)
    for _ in range(200):
        total = rng.randint(0, 1_000_000)
        share = rng.randint(0, 10000)
        assert 0 <= tariff.shiftable_load_wh(total, share) <= total


def test_charge_energy_at_least_discharge() -> None:
    rng = random.Random(19)
    for _ in range(200):
        discharge = rng.randint(0, 500_000)
        efficiency = rng.randint(1000, 10000)
        assert tariff.charge_energy_needed_wh(discharge, efficiency) >= discharge


def test_life_consumed_monotone_in_age() -> None:
    rng = random.Random(23)
    for _ in range(200):
        life = rng.randint(365, 10000)
        age = rng.randint(0, life - 1)
        assert asset.life_consumed_bp(age + 1, life) >= asset.life_consumed_bp(age, life)


def test_degraded_capacity_never_above_nameplate() -> None:
    rng = random.Random(29)
    for _ in range(200):
        nameplate = rng.randint(1, 100_000)
        degradation = rng.randint(0, 2000)
        years = rng.randint(0, 40)
        degraded = asset.degraded_capacity_w(nameplate, degradation, years)
        assert 0 <= degraded <= nameplate
