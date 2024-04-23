"""Seeded properties over floating PV arithmetic."""

import random

from solarline import floating_pv_math as fpv


def test_float_count_covers_mass() -> None:
    rng = random.Random(149)
    for _ in range(200):
        mass = rng.randint(0, 10_000_000)
        capacity = rng.randint(1000, 100_000)
        count = fpv.float_count_needed(mass, capacity)
        assert count * capacity >= mass


def test_draft_monotone_in_mass() -> None:
    rng = random.Random(151)
    for _ in range(200):
        mass = rng.randint(0, 10_000_000)
        area = rng.randint(1, 5000)
        lighter = fpv.draft_mm(mass, area)
        heavier = fpv.draft_mm(mass + 100_000, area)
        assert lighter is not None and heavier is not None
        assert heavier >= lighter


def test_coverage_bounded() -> None:
    rng = random.Random(157)
    for _ in range(200):
        reservoir = rng.randint(1, 100_000)
        array = rng.randint(0, reservoir)
        coverage = fpv.reservoir_coverage_bp(array, reservoir)
        assert coverage is not None and 0 <= coverage <= 10000


def test_tilt_factor_bounded() -> None:
    rng = random.Random(163)
    for _ in range(200):
        tilt = rng.randint(0, 90)
        optimal = rng.randint(0, 90)
        assert 0 <= fpv.tilt_yield_factor_bp(tilt, optimal) <= 10000
