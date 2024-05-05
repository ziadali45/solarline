"""Seeded properties over community, carbon and resilience math."""

import random

from solarline import carbon_math as carbon
from solarline import community_solar_math as community
from solarline import resilience_math as resilience


def test_allocated_generation_bounded() -> None:
    rng = random.Random(67)
    for _ in range(200):
        total = rng.randint(0, 1_000_000)
        share = rng.randint(0, 10000)
        allocated = community.allocated_generation_wh(total, share)
        assert 0 <= allocated <= total


def test_unsubscribed_plus_subscribed_is_capacity() -> None:
    rng = random.Random(71)
    for _ in range(200):
        capacity = rng.randint(0, 500_000)
        subscribed = rng.randint(0, capacity)
        total = community.unsubscribed_capacity_w(capacity, subscribed)
        assert total + subscribed == capacity


def test_credit_balance_signed() -> None:
    rng = random.Random(73)
    for _ in range(200):
        allocated = rng.randint(0, 100_000)
        usage = rng.randint(0, 100_000)
        assert community.credit_balance_wh(allocated, usage) == allocated - usage


def test_avoided_emissions_monotone_in_generation() -> None:
    rng = random.Random(79)
    for _ in range(200):
        generated = rng.randint(0, 1_000_000)
        factor = rng.randint(0, 1000)
        assert carbon.avoided_emissions_grams(
            generated + 1000, factor
        ) >= carbon.avoided_emissions_grams(generated, factor)


def test_residual_emissions_signed() -> None:
    rng = random.Random(83)
    for _ in range(200):
        emissions = rng.randint(0, 1_000_000)
        offset = rng.randint(0, 1_000_000)
        assert carbon.residual_emissions_grams(emissions, offset) == (emissions - offset)


def test_critical_load_bounded_by_total() -> None:
    rng = random.Random(89)
    for _ in range(200):
        total = rng.randint(0, 100_000)
        share = rng.randint(0, 10000)
        assert 0 <= resilience.critical_load_w(total, share) <= total


def test_required_backup_covers_target_duration() -> None:
    rng = random.Random(97)
    for _ in range(200):
        load = rng.randint(1, 50_000)
        target = rng.randint(1, 1440)
        reserve = rng.randint(0, 5000)
        required = resilience.required_backup_wh(load, target, reserve)
        duration = resilience.backup_duration_minutes(required, load)
        assert duration is not None and duration >= target


def test_autonomy_shortfall_signed() -> None:
    rng = random.Random(101)
    for _ in range(200):
        target = rng.randint(0, 1440)
        backup = rng.randint(0, 1440)
        assert resilience.autonomy_shortfall_minutes(target, backup) == target - backup
