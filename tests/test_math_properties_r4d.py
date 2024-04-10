"""Seeded properties over subscription, net-zero and grid math."""

import random

from solarline import grid_services_math as grid
from solarline import material_recovery_math as recovery
from solarline import net_zero_math as netzero
from solarline import subscription_math as subscription


def test_escalated_payment_monotone_in_year() -> None:
    rng = random.Random(103)
    for _ in range(200):
        base = rng.randint(0, 100_000)
        escalator = rng.randint(0, 1000)
        year = rng.randint(1, 25)
        assert subscription.escalated_monthly_payment_cents(
            base, escalator, year + 1
        ) >= subscription.escalated_monthly_payment_cents(base, escalator, year)


def test_prepaid_discount_bounded() -> None:
    rng = random.Random(107)
    for _ in range(200):
        prepaid = rng.randint(0, 1_000_000)
        discount = rng.randint(0, 10000)
        assert 0 <= subscription.prepaid_discount_cents(prepaid, discount) <= prepaid


def test_surplus_and_deficit_are_complements() -> None:
    rng = random.Random(109)
    for _ in range(200):
        generation = rng.randint(0, 1_000_000)
        consumption = rng.randint(0, 1_000_000)
        surplus = netzero.surplus_wh(generation, consumption)
        deficit = netzero.deficit_wh(consumption, generation)
        assert surplus - deficit == generation - consumption
        assert surplus == 0 or deficit == 0


def test_required_capacity_covers_additional_energy() -> None:
    rng = random.Random(113)
    for _ in range(200):
        additional = rng.randint(1, 1_000_000)
        yield_per_w = rng.randint(500, 2500)
        capacity = netzero.required_capacity_w(additional, yield_per_w)
        assert capacity * yield_per_w >= additional


def test_recovered_plus_residue_is_input() -> None:
    rng = random.Random(127)
    for _ in range(200):
        input_grams = rng.randint(0, 1_000_000)
        rate = rng.randint(0, 10000)
        recovered = recovery.recovered_material_grams(input_grams, rate)
        assert recovered + recovery.residue_grams(input_grams, recovered) == (input_grams)


def test_purity_adjusted_value_bounded() -> None:
    rng = random.Random(131)
    for _ in range(200):
        gross = rng.randint(0, 1_000_000)
        purity = rng.randint(0, 10000)
        assert 0 <= recovery.purity_adjusted_value_cents(gross, purity) <= gross


def test_required_headroom_at_least_commitment() -> None:
    rng = random.Random(137)
    for _ in range(200):
        committed = rng.randint(0, 500_000)
        margin = rng.randint(0, 5000)
        assert grid.required_headroom_w(committed, margin) >= committed


def test_derated_capacity_bounded_by_nameplate() -> None:
    rng = random.Random(139)
    for _ in range(200):
        nameplate = rng.randint(0, 500_000)
        derating = rng.randint(0, 10000)
        derated = grid.derating_adjusted_capacity_w(nameplate, derating)
        assert 0 <= derated <= nameplate
