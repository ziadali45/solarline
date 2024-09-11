"""Seeded properties over round-five operations arithmetic."""

import random

from solarline import customer_support_math as support
from solarline import fleet_logistics_math as fleet
from solarline import quality_inspection_math as quality
from solarline import workforce_scheduling_math as workforce


def test_utilisation_bounded_and_gap_signed() -> None:
    rng = random.Random(20261226)
    for _ in range(200):
        rostered = rng.randint(1, 100_000)
        billable = rng.randint(0, rostered)
        rate = workforce.crew_utilisation_bp(billable, rostered)
        assert rate is not None and 0 <= rate <= 10_000
        assert workforce.utilisation_gap_bp(rate, 8000) == rate - 8000


def test_crews_needed_covers_job_minutes() -> None:
    rng = random.Random(59)
    for _ in range(200):
        minutes = rng.randint(1, 500_000)
        per_crew = rng.randint(60, 1440)
        crews = workforce.crews_needed(minutes, per_crew)
        assert crews * per_crew >= minutes
        assert (crews - 1) * per_crew < minutes


def test_backlog_days_rounds_up() -> None:
    rng = random.Random(61)
    for _ in range(100):
        backlog = rng.randint(1, 5000)
        per_day = rng.randint(1, 200)
        days = workforce.backlog_days(backlog, per_day)
        assert days * per_day >= backlog


def test_defect_and_yield_complement() -> None:
    rng = random.Random(67)
    for _ in range(200):
        inspected = rng.randint(1, 100_000)
        defective = rng.randint(0, inspected)
        defect = quality.defect_rate_bp(defective, inspected)
        passed = inspected - defective
        yield_bp = quality.first_pass_yield_bp(passed, inspected)
        assert defect is not None and yield_bp is not None
        assert abs(defect + yield_bp - 10_000) <= 1


def test_sample_size_never_exceeds_batch() -> None:
    rng = random.Random(71)
    for _ in range(100):
        batch = rng.randint(0, 100_000)
        share = rng.randint(0, 10_000)
        assert quality.sample_size_for_batch(batch, share) <= batch


def test_fleet_load_factor_bounded() -> None:
    rng = random.Random(73)
    for _ in range(100):
        capacity = rng.randint(1, 50_000)
        load = rng.randint(0, capacity)
        rate = fleet.load_factor_bp(load, capacity)
        assert rate is not None and 0 <= rate <= 10_000


def test_support_resolution_bounded() -> None:
    rng = random.Random(79)
    for _ in range(100):
        opened = rng.randint(1, 10_000)
        resolved = rng.randint(0, opened)
        rate = support.resolution_rate_bp(resolved, opened)
        assert rate is not None and 0 <= rate <= 10_000
