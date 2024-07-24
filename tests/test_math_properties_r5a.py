"""Seeded properties over round-five thermal and hydrogen arithmetic."""

import random

from solarline import hydrogen_electrolysis_math as hydrogen
from solarline import solar_cooling_math as cooling
from solarline import solar_desalination_math as desal
from solarline import solar_water_heating_math as water


def test_solar_fraction_bounded_and_backup_complements() -> None:
    rng = random.Random(20261226)
    for _ in range(200):
        load = rng.randint(1, 500_000)
        solar = rng.randint(0, load)
        fraction = water.solar_fraction_bp(solar, load)
        assert fraction is not None and 0 <= fraction <= 10_000
        assert water.backup_energy_wh(load, solar) == load - solar


def test_collector_area_covers_daily_energy() -> None:
    rng = random.Random(31)
    for _ in range(200):
        daily = rng.randint(1, 200_000)
        irradiation = rng.randint(1000, 8000)
        efficiency = rng.randint(1000, 9000)
        area = water.collector_area_dm2(daily, irradiation, efficiency)
        # area dm2 at irradiation Wh/m2 and efficiency covers daily Wh.
        assert area * irradiation * efficiency >= daily * 100 * 10_000


def test_payback_unknown_without_saving() -> None:
    assert water.payback_months(100_000, 0) is None
    rng = random.Random(37)
    for _ in range(100):
        cost = rng.randint(1, 5_000_000)
        saving = rng.randint(1, 100_000)
        months = water.payback_months(cost, saving)
        assert months is not None and months * saving >= cost


def test_desalination_recovery_bounded() -> None:
    rng = random.Random(41)
    for _ in range(200):
        feed = rng.randint(1, 100_000)
        permeate = rng.randint(0, feed)
        rate = desal.recovery_ratio_bp(permeate, feed)
        assert rate is not None and 0 <= rate <= 10_000


def test_cooling_backup_never_negative() -> None:
    rng = random.Random(43)
    for _ in range(200):
        load = rng.randint(0, 1_000_000)
        solar = rng.randint(0, load)
        assert cooling.backup_heat_wh(load, solar) == load - solar


def test_hydrogen_round_trip_below_input() -> None:
    rng = random.Random(47)
    for _ in range(200):
        electricity = rng.randint(1_000, 5_000_000)
        efficiency = rng.randint(1000, 9500)
        grams = hydrogen.hydrogen_grams(electricity, efficiency)
        assert grams >= 0
        output = hydrogen.fuel_cell_output_wh(grams, efficiency)
        assert output <= electricity


def test_hydrogen_energy_monotone_in_mass() -> None:
    rng = random.Random(53)
    for _ in range(100):
        grams = rng.randint(0, 100_000)
        assert hydrogen.hydrogen_energy_wh(grams + 1000) >= hydrogen.hydrogen_energy_wh(grams)
