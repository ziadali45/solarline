"""End-of-life module recycling arithmetic: recovery, cost, value.

Mass is grams, money is integer cents, ratios are basis points
(bp, 10_000 bp is 100%), distance is metres and emissions are grams
of CO2 equivalent.  A module's material fractions -- glass,
aluminium frame, silicon cells, copper, polymers -- are stated per
material, so recovered mass is computed material by material and
summed by the caller.  All arithmetic is exact integer arithmetic:
recovered mass and value are floored so they are never overstated,
charges and emissions are rounded up so they are never understated,
and impossible inputs are refused with a typed error.

A retired module is mostly glass by mass, with an aluminium
frame, silicon cells, copper ribbons and polymer backsheets
making up the rest, and each material has its own recovery rate
and scrap price.  The functions therefore work per material and
per charge -- recovered grams, processing cost, the landfill
fee avoided, recovered value, the signed net benefit of
recycling over landfill, and the haulage emissions -- so a
decommissioning plan can show exactly which term carries the
decision and which materials are worth recovering at all.

Money is kept in integer cents throughout because decommissioning
is contracted, bonded and audited in money, not in ratios: a
bond sized from these figures must reproduce exactly, years
later, from the same inputs.  Emissions are the one non-money
term, reported beside the benefit so a plan that wins on cost
by hauling modules across a continent shows that cost too.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "landfill_cost_cents",
    "net_recycling_benefit_cents",
    "recovered_grams",
    "recovered_value_cents",
    "recycling_cost_cents",
    "transport_emissions_grams",
]


def recovered_grams(
    module_mass_grams: int,
    material_fraction_bp: int,
    recovery_rate_bp: int,
) -> int:
    """Grams of one material recovered from one module.

    The material is the stated fraction of the module mass, and the
    process recovers the stated share of that material: glass at
    7_000 bp of a 22_000 gram module recovered at 9_000 bp gives
    13_860 grams.  Both shares multiply over 10_000 squared and the
    result is floored, so a recovery claim never includes a gram
    the process did not actually win back.

    The same module yields far less of its valuable fractions:
    aluminium at 1_000 bp of mass recovered at 9_500 bp gives
    2_090 grams, and silicon at 300 bp recovered at 8_000 bp
    gives 528 grams, which is why recovery economics turn on
    small masses of expensive material, not bulk glass.

    Fractions for one module should sum to at most 10_000 bp;
    that bookkeeping belongs to the caller's material table,
    while this function guarantees each material's recovered
    mass on its own terms.
    """
    validation.require_positive("module_mass_grams", module_mass_grams)
    validation.require_bp("material_fraction_bp", material_fraction_bp)
    validation.require_bp("recovery_rate_bp", recovery_rate_bp)
    recovered = module_mass_grams * material_fraction_bp * recovery_rate_bp
    return recovered // 100_000_000


def recycling_cost_cents(
    module_count: int,
    cost_per_module_cents: int,
    transport_cents: int,
) -> int:
    """Total recycling bill: per-module processing plus transport.

    Processing scales with the module count while transport to the
    recycler is a fixed charge for the load, so the total is the
    count times the per-module cost plus the transport charge.
    Recycling no modules still costs the transport if a truck was
    booked, and the figure says so rather than hiding it.

    Per-module processing is the term that falls as recyclers
    scale, while transport is set by distance to the nearest
    plant; keeping them separate shows whether a cheaper quote
    came from a better process or merely a shorter haul.

    One hundred modules at 1_500 cents each plus a 20_000 cent
    haul bill 170_000 cents in total, the figure the net
    benefit below must beat with landfill avoided and scrap
    value before recycling wins on money alone.
    """
    validation.require_non_negative("module_count", module_count)
    validation.require_non_negative("cost_per_module_cents", cost_per_module_cents)
    validation.require_non_negative("transport_cents", transport_cents)
    return module_count * cost_per_module_cents + transport_cents


def landfill_cost_cents(mass_grams: int, fee_cents_per_kg: int) -> int:
    """Landfill gate fee for a mass of modules, in cents, rounded up.

    The fee is charged per kilogram and the mass is stated in grams,
    so the product divides by 1_000.  The result is rounded up: a
    part-kilogram still crosses the weighbridge and is billed, and
    the comparison against recycling must not flatter landfill by
    dropping the fraction.  Zero mass honestly costs zero.

    Landfill is the counterfactual every recycling decision is
    measured against, and in jurisdictions that ban modules
    from landfill the fee is replaced by the penalty avoided;
    either way it enters the net benefit as money not spent.
    """
    validation.require_non_negative("mass_grams", mass_grams)
    validation.require_non_negative("fee_cents_per_kg", fee_cents_per_kg)
    return validation.ceil_div(mass_grams * fee_cents_per_kg, 1_000)


def recovered_value_cents(recovered_mass_grams: int, price_cents_per_kg: int) -> int:
    """Sale value of recovered material, in cents, floored.

    Recovered glass, aluminium or silicon is sold by the kilogram
    while the recovered mass is tracked in grams, so the product
    divides by 1_000.  The result is floored: a part-cent of scrap
    value is not banked before the buyer pays it.  Material with no
    buyer, priced at zero, honestly contributes nothing.

    Prices differ by orders of magnitude across materials --
    recovered silicon and silver-bearing fractions against
    crushed glass sold as aggregate -- so value is computed
    per material at its own price and summed by the caller,
    never blended into one average price per kilogram.
    """
    validation.require_non_negative("recovered_mass_grams", recovered_mass_grams)
    validation.require_non_negative("price_cents_per_kg", price_cents_per_kg)
    return recovered_mass_grams * price_cents_per_kg // 1_000


def net_recycling_benefit_cents(
    recycling_cost_cents: int,
    landfill_cost_cents: int,
    recovered_value_cents: int,
) -> int:
    """Net benefit of recycling over landfill, in cents, signed.

    Recycling avoids the landfill fee and earns the recovered
    material value, against which stands the recycling bill: benefit
    is landfill avoided plus value recovered minus recycling cost.
    The result is deliberately signed -- a negative figure means
    landfill was cheaper, stated plainly instead of refused -- but
    each component is a real charge or receipt and must not itself
    be negative.

    A negative benefit is information, not an error: it states
    the subsidy, gate fee or regulation needed to make
    recycling the rational choice, and decommissioning bonds
    are sized from exactly this figure at its most pessimistic.
    """
    validation.require_non_negative("recycling_cost_cents", recycling_cost_cents)
    validation.require_non_negative("landfill_cost_cents", landfill_cost_cents)
    validation.require_non_negative("recovered_value_cents", recovered_value_cents)
    return landfill_cost_cents + recovered_value_cents - recycling_cost_cents


def transport_emissions_grams(
    mass_grams: int,
    distance_metres: int,
    emission_grams_per_tonne_km: int,
) -> int:
    """Haulage emissions to the recycler, in grams of CO2 equivalent.

    The emission factor is stated per tonne-kilometre while the load
    is tracked in grams and the haul in metres, so the product
    divides by 1_000_000 grams per tonne times 1_000 metres per
    kilometre.  The result is rounded up so a carbon account never
    understates the haul, and a recycler on site, at zero distance,
    honestly emits nothing for transport.  A factor of zero would
    claim a free haul and is refused.

    Hauling 2_200 kilograms of modules 50 kilometres at 100
    grams per tonne-kilometre emits 11_000 grams, small against
    the embodied carbon recycling saves, but the figure keeps
    a distant specialist recycler honest against a nearer
    general one when both quote the same recovery rates.  An
    empty load hauled zero distance is no haul at all and is
    refused as missing data rather than reported as a clean
    zero someone might file in a carbon account.
    """
    validation.require_non_negative("mass_grams", mass_grams)
    validation.require_non_negative("distance_metres", distance_metres)
    validation.require_positive("emission_grams_per_tonne_km", emission_grams_per_tonne_km)
    if mass_grams == 0 and distance_metres == 0:
        raise InputError("bad_value", "mass_grams and distance_metres are both zero")
    hauled = mass_grams * distance_metres * emission_grams_per_tonne_km
    return validation.ceil_div(hauled, 1_000_000_000)
