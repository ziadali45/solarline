"""Seeded properties over EV, heat pump and microgrid arithmetic."""

import random

from solarline import ev_charging_math as ev
from solarline import heat_pump_math as hp
from solarline import microgrid_math as mg


def test_session_energy_monotone_in_minutes() -> None:
    rng = random.Random(31)
    for _ in range(200):
        charger = rng.randint(1000, 50000)
        minutes = rng.randint(0, 600)
        efficiency = rng.randint(5000, 10000)
        assert ev.session_energy_wh(charger, minutes + 1, efficiency) >= ev.session_energy_wh(
            charger, minutes, efficiency
        )


def test_charge_minutes_covers_energy() -> None:
    rng = random.Random(37)
    for _ in range(200):
        energy = rng.randint(1, 100000)
        charger = rng.randint(1000, 50000)
        efficiency = rng.randint(5000, 10000)
        minutes = ev.charge_minutes_needed(energy, charger, efficiency)
        assert ev.session_energy_wh(charger, minutes, efficiency) >= energy


def test_grid_energy_plus_solar_is_session() -> None:
    rng = random.Random(41)
    for _ in range(200):
        session = rng.randint(0, 100000)
        solar = rng.randint(0, session)
        assert ev.grid_energy_wh(session, solar) + solar == session


def test_heat_output_at_least_electricity_above_unity_cop() -> None:
    rng = random.Random(43)
    for _ in range(200):
        electricity = rng.randint(0, 100000)
        cop = rng.randint(100, 600)
        assert hp.heat_output_wh(electricity, cop) >= electricity


def test_electricity_for_heat_round_trip() -> None:
    rng = random.Random(47)
    for _ in range(200):
        heat = rng.randint(0, 100000)
        cop = rng.randint(100, 600)
        electricity = hp.electricity_for_heat_wh(heat, cop)
        assert hp.heat_output_wh(electricity, cop) >= heat


def test_defrost_never_adds_heat() -> None:
    rng = random.Random(53)
    for _ in range(200):
        gross = rng.randint(0, 100000)
        defrost = rng.randint(0, 5000)
        assert 0 <= hp.net_heat_after_defrost_wh(gross, defrost) <= gross


def test_sheddable_plus_critical_is_total() -> None:
    rng = random.Random(59)
    for _ in range(200):
        total = rng.randint(0, 100000)
        critical = rng.randint(0, total)
        assert mg.sheddable_load_w(total, critical) + critical == total


def test_unserved_energy_signed_shortfall() -> None:
    rng = random.Random(61)
    for _ in range(200):
        demand = rng.randint(0, 100000)
        served = rng.randint(0, demand)
        assert mg.unserved_energy_wh(demand, served) == demand - served
