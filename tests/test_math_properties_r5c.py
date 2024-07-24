"""Seeded properties over round-five structural design arithmetic."""

import random

from solarline import corrosion_protection_math as corrosion
from solarline import lightning_protection_math as lightning
from solarline import roof_structural_load_math as roof
from solarline import wind_uplift_math as wind


def test_velocity_pressure_monotone_in_speed() -> None:
    rng = random.Random(20261226)
    for _ in range(100):
        speed = rng.randint(0, 60)
        assert wind.velocity_pressure_newtons_per_m2(
            speed + 1
        ) >= wind.velocity_pressure_newtons_per_m2(speed)


def test_fastener_count_covers_net_uplift() -> None:
    rng = random.Random(83)
    for _ in range(200):
        uplift = rng.randint(1, 5_000_000)
        capacity = rng.randint(100, 50_000)
        count = wind.fastener_count_required(uplift, capacity)
        assert count * capacity >= uplift
        assert (count - 1) * capacity < uplift


def test_net_uplift_never_below_zero() -> None:
    rng = random.Random(89)
    for _ in range(100):
        uplift = rng.randint(0, 1_000_000)
        weight = rng.randint(0, 1_000_000)
        assert wind.net_uplift_newtons(uplift, weight) == max(uplift - weight, 0)


def test_edge_zone_share_bounded() -> None:
    rng = random.Random(97)
    for _ in range(100):
        roof_area = rng.randint(1, 100_000)
        edge = rng.randint(0, roof_area)
        share = wind.edge_zone_share_bp(edge, roof_area)
        assert share is not None and 0 <= share <= 10_000


def test_roof_reserve_signed() -> None:
    rng = random.Random(101)
    for _ in range(100):
        capacity = rng.randint(0, 100_000)
        load = rng.randint(0, 100_000)
        assert roof.reserve_capacity_grams_per_m2(capacity, load) == capacity - load


def test_lightning_conductors_cover_perimeter() -> None:
    rng = random.Random(103)
    for _ in range(100):
        perimeter = rng.randint(1, 1000)
        spacing = rng.randint(1, 30)
        count = lightning.down_conductor_count(perimeter, spacing)
        assert count * spacing >= perimeter


def test_coating_life_monotone_in_thickness() -> None:
    rng = random.Random(107)
    for _ in range(100):
        thickness = rng.randint(1, 500)
        rate = rng.randint(100, 5000)
        assert corrosion.coating_life_years(thickness + 50, rate) >= corrosion.coating_life_years(
            thickness, rate
        )
