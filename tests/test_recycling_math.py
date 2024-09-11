"""Exact-value, boundary and refusal tests for recycling maths."""

import pytest

from solarline import errors
from solarline.recycling_math import (
    landfill_cost_cents,
    net_recycling_benefit_cents,
    recovered_grams,
    recovered_value_cents,
    recycling_cost_cents,
    transport_emissions_grams,
)


def test_recovered_grams_by_material() -> None:
    assert recovered_grams(22_000, 7_000, 9_000) == 13_860  # glass
    assert recovered_grams(22_000, 1_000, 9_500) == 2_090  # aluminium
    assert recovered_grams(22_000, 300, 8_000) == 528  # silicon
    assert recovered_grams(999, 3_333, 3_333) == 110


def test_recovered_grams_boundaries_and_refusals() -> None:
    assert recovered_grams(22_000, 10_000, 10_000) == 22_000
    assert recovered_grams(22_000, 0, 9_000) == 0
    assert recovered_grams(22_000, 7_000, 0) == 0
    with pytest.raises(errors.InputError):
        recovered_grams(0, 7_000, 9_000)
    with pytest.raises(errors.InputError):
        recovered_grams(22_000, 10_001, 9_000)
    with pytest.raises(errors.InputError):
        recovered_grams(22_000, 7_000, -1)


def test_recycling_cost_scales_plus_transport() -> None:
    assert recycling_cost_cents(100, 1_500, 20_000) == 170_000
    assert recycling_cost_cents(1, 1_500, 0) == 1_500


def test_recycling_cost_boundaries_and_refusals() -> None:
    assert recycling_cost_cents(0, 1_500, 20_000) == 20_000
    assert recycling_cost_cents(0, 0, 0) == 0
    with pytest.raises(errors.InputError):
        recycling_cost_cents(-1, 1_500, 20_000)
    with pytest.raises(errors.InputError):
        recycling_cost_cents(100, -1, 20_000)
    with pytest.raises(errors.InputError):
        recycling_cost_cents(100, 1_500, -1)


def test_landfill_cost_exact_and_rounded_up() -> None:
    assert landfill_cost_cents(2_200_000, 50) == 110_000
    assert landfill_cost_cents(1, 1) == 1
    assert landfill_cost_cents(1_500, 1) == 2


def test_landfill_cost_boundaries_and_refusals() -> None:
    assert landfill_cost_cents(0, 50) == 0
    assert landfill_cost_cents(2_200_000, 0) == 0
    with pytest.raises(errors.InputError):
        landfill_cost_cents(-1, 50)
    with pytest.raises(errors.InputError):
        landfill_cost_cents(2_200_000, -1)


def test_recovered_value_exact_and_floored() -> None:
    assert recovered_value_cents(13_860, 20) == 277
    assert recovered_value_cents(999, 999) == 998
    assert recovered_value_cents(2_090, 150) == 313


def test_recovered_value_boundaries_and_refusals() -> None:
    assert recovered_value_cents(0, 20) == 0
    assert recovered_value_cents(13_860, 0) == 0
    with pytest.raises(errors.InputError):
        recovered_value_cents(-1, 20)
    with pytest.raises(errors.InputError):
        recovered_value_cents(13_860, -1)


def test_net_benefit_recycling_vs_landfill() -> None:
    assert net_recycling_benefit_cents(170_000, 110_000, 277) == -59_723
    assert net_recycling_benefit_cents(5_000, 10_000, 2_000) == 7_000


def test_net_benefit_boundaries_and_refusals() -> None:
    assert net_recycling_benefit_cents(0, 0, 0) == 0
    assert net_recycling_benefit_cents(5_000, 1_000, 500) == -3_500
    with pytest.raises(errors.InputError):
        net_recycling_benefit_cents(-1, 110_000, 277)
    with pytest.raises(errors.InputError):
        net_recycling_benefit_cents(170_000, -1, 277)
    with pytest.raises(errors.InputError):
        net_recycling_benefit_cents(170_000, 110_000, -1)


def test_transport_emissions_exact_and_rounded_up() -> None:
    assert transport_emissions_grams(2_200_000, 50_000, 100) == 11_000
    assert transport_emissions_grams(1, 1, 1) == 1
    assert transport_emissions_grams(22_000, 1_000, 100) == 3


def test_transport_emissions_boundaries() -> None:
    assert transport_emissions_grams(22_000, 0, 100) == 0
    assert transport_emissions_grams(0, 50_000, 100) == 0


def test_transport_emissions_refusals() -> None:
    with pytest.raises(errors.InputError):
        transport_emissions_grams(0, 0, 100)
    with pytest.raises(errors.InputError):
        transport_emissions_grams(22_000, 50_000, 0)
    with pytest.raises(errors.InputError):
        transport_emissions_grams(-1, 50_000, 100)
    with pytest.raises(errors.InputError):
        transport_emissions_grams(22_000, -1, 100)
