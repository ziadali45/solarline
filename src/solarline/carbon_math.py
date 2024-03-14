"""Carbon arithmetic for avoided emissions and embodied payback.

Emissions are integer grams of CO2 equivalent (g CO2e), energy is watt-hours (Wh), money is
integer cents and ratios are integer basis points (bp, where ``validation.FULL_BP`` is 100%). Grid factors
are grams per kilowatt-hour and offset prices are cents per tonne. All arithmetic is exact
integer arithmetic; where a division cannot be exact the rounding direction is stated in the
function docstring. A ratio whose denominator is absent returns ``None`` -- unknown -- rather
than a fabricated zero, while a positive numerator against an absent denominator is refused
where the domain makes it a contradiction. Net and residual figures stay signed: emitting more
than was avoided is a real outcome.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "avoided_emissions_grams",
    "carbon_intensity_grams_per_kwh",
    "degradation_adjusted_avoided_grams",
    "embodied_payback_days",
    "embodied_per_watt_grams",
    "grid_factor_after_decline_grams_per_kwh",
    "marginal_abatement_cost_cents_per_tonne",
    "net_avoided_grams",
    "offset_cost_cents",
    "offset_coverage_bp",
    "renewable_share_bp",
    "residual_emissions_grams",
    "scope_reduction_bp",
    "tree_sequestration_grams",
]


def avoided_emissions_grams(generated_wh: int, grid_factor_grams_per_kwh: int) -> int:
    """Grid emissions displaced by generated energy, in grams.

    Generation is valued at the grid factor it displaces, flooring so a part gram of avoided
    carbon is never claimed.
    """
    validation.require_non_negative("generated_wh", generated_wh)
    validation.require_non_negative("grid_factor_grams_per_kwh", grid_factor_grams_per_kwh)
    return generated_wh * grid_factor_grams_per_kwh // 1_000


def net_avoided_grams(avoided_grams: int, lifecycle_grams: int) -> int:
    """Avoided emissions after lifecycle emissions are subtracted.

    Signed: a system whose manufacture and disposal emit more than it avoids is net negative,
    and reporting must show that rather than a floored zero.
    """
    validation.require_non_negative("avoided_grams", avoided_grams)
    validation.require_non_negative("lifecycle_grams", lifecycle_grams)
    return avoided_grams - lifecycle_grams


def embodied_payback_days(embodied_grams: int, annual_avoided_grams: int) -> int | None:
    """Days of avoided emissions needed to repay embodied carbon.

    Rounds up, because payback is only reached once the whole embodied total is covered. Nothing
    embodied is repaid immediately; embodied carbon with nothing avoided each year never pays
    back, so the answer is unknown, not infinite.
    """
    validation.require_non_negative("embodied_grams", embodied_grams)
    validation.require_non_negative("annual_avoided_grams", annual_avoided_grams)
    if embodied_grams == 0:
        return 0
    if annual_avoided_grams == 0:
        return None
    return validation.ceil_div(embodied_grams * 365, annual_avoided_grams)


def carbon_intensity_grams_per_kwh(lifecycle_grams: int, lifetime_generation_wh: int) -> int | None:
    """Lifecycle emissions per kilowatt-hour generated, in grams.

    Floors to whole grams. No lifecycle emissions and no generation is unknown; emissions
    attributed to a system that generated nothing are refused as inconsistent.
    """
    validation.require_non_negative("lifecycle_grams", lifecycle_grams)
    validation.require_non_negative("lifetime_generation_wh", lifetime_generation_wh)
    if lifetime_generation_wh == 0:
        if lifecycle_grams > 0:
            raise InputError("bad_value", "lifecycle_grams given without generation")
        return None
    return lifecycle_grams * 1_000 // lifetime_generation_wh


def offset_cost_cents(emissions_grams: int, price_cents_per_tonne: int) -> int:
    """Cost of offsetting emissions at a price per tonne.

    Rounds up to whole cents: rounding down would leave the last fraction of a tonne unoffset
    while claiming full cover.
    """
    validation.require_non_negative("emissions_grams", emissions_grams)
    validation.require_non_negative("price_cents_per_tonne", price_cents_per_tonne)
    return validation.ceil_div(emissions_grams * price_cents_per_tonne, 1_000_000)


def offset_coverage_bp(offset_grams: int, emissions_grams: int) -> int | None:
    """Offsets held as a share of emissions, in bp, uncapped.

    Over-offsetting past ``validation.FULL_BP`` is a genuine position and is reported as such. No emissions
    and no offsets is unknown; offsets against no emissions at all are refused.
    """
    validation.require_non_negative("offset_grams", offset_grams)
    validation.require_non_negative("emissions_grams", emissions_grams)
    if emissions_grams == 0:
        if offset_grams > 0:
            raise InputError("bad_value", "offset_grams given without emissions")
        return None
    return offset_grams * validation.FULL_BP // emissions_grams


def residual_emissions_grams(emissions_grams: int, offset_grams: int) -> int:
    """Emissions left after offsets are applied, in grams.

    Signed: negative residual is over-offsetting, which a floored zero would merge with exactly-
    offset emissions.
    """
    validation.require_non_negative("emissions_grams", emissions_grams)
    validation.require_non_negative("offset_grams", offset_grams)
    return emissions_grams - offset_grams


def degradation_adjusted_avoided_grams(
    first_year_avoided_grams: int,
    degradation_bp: int,
    years: int,
) -> int:
    """Total avoided emissions over years of degrading output.

    The first year avoids the stated amount; each later year avoids a degradation share less
    than the year before, truncating to whole grams year by year as output is reported. The
    horizon is bounded to a century as a sanity band.
    """
    validation.require_non_negative("first_year_avoided_grams", first_year_avoided_grams)
    validation.require_bp("degradation_bp", degradation_bp)
    validation.require_range("years", years, 0, 100)
    total_grams = 0
    year_grams = first_year_avoided_grams
    for _ in range(years):
        total_grams += year_grams
        year_grams = year_grams * (validation.FULL_BP - degradation_bp) // validation.FULL_BP
    return total_grams


def marginal_abatement_cost_cents_per_tonne(net_cost_cents: int, avoided_grams: int) -> int | None:
    """Net cost of avoiding one tonne, in cents per tonne.

    Net cost is signed within a wide sanity band: a negative value is a saving per tonne
    avoided, the classic no-regrets measure. The division truncates toward zero so neither cost
    nor saving is overstated; avoiding nothing leaves the rate unknown.
    """
    validation.require_range(
        "net_cost_cents", net_cost_cents, -1_000_000_000_000, 1_000_000_000_000
    )
    validation.require_non_negative("avoided_grams", avoided_grams)
    if avoided_grams == 0:
        return None
    rate_cents = abs(net_cost_cents) * 1_000_000 // avoided_grams
    if net_cost_cents < 0:
        return -rate_cents
    return rate_cents


def renewable_share_bp(renewable_wh: int, total_wh: int) -> int | None:
    """Renewable energy as a share of total energy, in bp.

    More renewable energy than total energy is a contradiction and is refused; no energy at all
    leaves the share unknown.
    """
    return validation.ratio_bp("renewable_wh", renewable_wh, "total_wh", total_wh)


def scope_reduction_bp(baseline_grams: int, current_grams: int) -> int | None:
    """Emissions reduction against a baseline year, in bp.

    Signed: emissions above baseline give a negative reduction, reported rather than clamped.
    The division floors. No baseline and no current emissions is unknown; current emissions
    against no baseline are refused.
    """
    validation.require_non_negative("baseline_grams", baseline_grams)
    validation.require_non_negative("current_grams", current_grams)
    if baseline_grams == 0:
        if current_grams > 0:
            raise InputError("bad_value", "current_grams given without a baseline")
        return None
    return (baseline_grams - current_grams) * validation.FULL_BP // baseline_grams


def embodied_per_watt_grams(embodied_grams: int, capacity_w: int) -> int | None:
    """Embodied carbon per watt of installed capacity, in grams.

    Rounds up so intensity is never understated by truncation. No embodied carbon and no
    capacity is unknown; embodied carbon with no capacity to attribute it to is refused.
    """
    validation.require_non_negative("embodied_grams", embodied_grams)
    validation.require_non_negative("capacity_w", capacity_w)
    if capacity_w == 0:
        if embodied_grams > 0:
            raise InputError("bad_value", "embodied_grams given without capacity")
        return None
    return validation.ceil_div(embodied_grams, capacity_w)


def grid_factor_after_decline_grams_per_kwh(
    initial_factor_grams_per_kwh: int,
    decline_bp_per_year: int,
    years: int,
) -> int:
    """Grid factor after years of annual percentage decline.

    Each year the factor falls by the stated share of the previous year's factor, truncating to
    whole grams per year, as a decarbonising grid displaces less carbon per kilowatt-hour. The
    horizon is bounded to a century as a sanity band.
    """
    validation.require_non_negative("initial_factor_grams_per_kwh", initial_factor_grams_per_kwh)
    validation.require_bp("decline_bp_per_year", decline_bp_per_year)
    validation.require_range("years", years, 0, 100)
    factor = initial_factor_grams_per_kwh
    for _ in range(years):
        factor = factor * (validation.FULL_BP - decline_bp_per_year) // validation.FULL_BP
    return factor


def tree_sequestration_grams(
    tree_count: int,
    grams_per_tree_per_year: int,
    years: int,
    survival_bp: int,
) -> int:
    """Carbon sequestered by planted trees over stated years.

    Only the surviving share of trees sequesters, so the product of trees, per-tree rate and
    years is scaled by survival and floors once, rather than rounding tree by tree.
    """
    validation.require_non_negative("tree_count", tree_count)
    validation.require_non_negative("grams_per_tree_per_year", grams_per_tree_per_year)
    validation.require_non_negative("years", years)
    validation.require_bp("survival_bp", survival_bp)
    return tree_count * grams_per_tree_per_year * years * survival_bp // validation.FULL_BP
