"""Portfolio aggregation arithmetic across sites, in exact integers.

Capacities and outputs are watts, energy is watt-hours and shares,
factors and ranks are basis points (bp, 10_000 bp is 100%).  Site
series arrive as tuples in a fixed site order; paired series must
line up site for site or the call is refused.  A ratio whose
denominator is absent -- a fleet with no capacity, no energy or no
yield -- returns ``None``, unknown, rather than a fabricated zero.
Savings, ramps and benefits stay signed so a pooling arrangement
that costs more than it saves says so.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "aggregate_ramp_w_per_minute",
    "benchmark_percentile_rank_bp",
    "coincident_peak_w",
    "curtailment_allocation_wh",
    "diversification_benefit_bp",
    "fleet_weighted_degradation_bp",
    "portfolio_capacity_factor_bp",
    "portfolio_yield_variance_proxy_bp",
    "reserve_pooling_saving_w",
    "site_concentration_hhi_bp",
    "top_site_share_bp",
    "weighted_availability_bp",
]


def _require_sites(field: str, values: tuple[int, ...]) -> tuple[int, ...]:
    """Refuse an empty fleet or a negative site figure within one."""
    if not values:
        raise errors.InputError("bad_value", f"{field} must name at least one site")
    for value in values:
        validation.require_non_negative(field, value)
    return values


def _require_paired(
    first_field: str, first: tuple[int, ...], second_field: str, second: tuple[int, ...]
) -> None:
    """Refuse paired series that do not line up site for site."""
    _require_sites(first_field, first)
    _require_sites(second_field, second)
    if len(first) != len(second):
        raise errors.InputError(
            "bad_value", f"{first_field} and {second_field} must cover the same sites"
        )


def portfolio_capacity_factor_bp(
    total_energy_wh: int, total_capacity_w: int, hours: int
) -> int | None:
    """Fleet output against running flat-out for the whole period.

    Energy above the flat-out ceiling is impossible and refused;
    a fleet with no capacity or no hours has an unknown factor.
    """
    validation.require_non_negative("total_energy_wh", total_energy_wh)
    validation.require_non_negative("total_capacity_w", total_capacity_w)
    validation.require_non_negative("hours", hours)
    ceiling_wh = total_capacity_w * hours
    if ceiling_wh == 0:
        if total_energy_wh > 0:
            raise errors.InputError("bad_value", "total_energy_wh given without capacity or hours")
        return None
    if total_energy_wh > ceiling_wh:
        raise errors.InputError(
            "bad_value", "total_energy_wh exceeds flat-out output for the period"
        )
    return total_energy_wh * validation.FULL_BP // ceiling_wh


def site_concentration_hhi_bp(capacities_w: tuple[int, ...]) -> int | None:
    """Herfindahl concentration of capacity across sites, in bp.

    One site holding everything scores 10_000 bp; spreading evenly
    over many sites drives the index toward zero.
    """
    _require_sites("capacities_w", capacities_w)
    total_w = sum(capacities_w)
    if total_w == 0:
        return None
    squared = sum(capacity * capacity for capacity in capacities_w)
    return squared * validation.FULL_BP // (total_w * total_w)


def weighted_availability_bp(
    capacities_w: tuple[int, ...], availabilities_bp: tuple[int, ...]
) -> int | None:
    """Availability weighted by site size, so big sites count most.

    A simple average would let a rooftop outage mask a utility
    site's; weighting by capacity keeps the fleet figure honest.
    """
    _require_paired("capacities_w", capacities_w, "availabilities_bp", availabilities_bp)
    for availability in availabilities_bp:
        validation.require_bp("availabilities_bp", availability)
    total_w = sum(capacities_w)
    if total_w == 0:
        return None
    pairs = zip(capacities_w, availabilities_bp, strict=True)
    return sum(capacity * availability for capacity, availability in pairs) // total_w


def diversification_benefit_bp(standalone_risk_bp: int, portfolio_risk_bp: int) -> int | None:
    """Signed risk shed by holding sites together rather than alone.

    Negative means the portfolio is riskier than its parts summed,
    which happens when sites share one weather system or feeder.
    """
    validation.require_non_negative("standalone_risk_bp", standalone_risk_bp)
    validation.require_non_negative("portfolio_risk_bp", portfolio_risk_bp)
    if standalone_risk_bp == 0:
        if portfolio_risk_bp > 0:
            raise errors.InputError(
                "bad_value", "portfolio_risk_bp given without standalone_risk_bp"
            )
        return None
    return (standalone_risk_bp - portfolio_risk_bp) * validation.FULL_BP // standalone_risk_bp


def aggregate_ramp_w_per_minute(
    start_outputs_w: tuple[int, ...], end_outputs_w: tuple[int, ...], minutes: int
) -> int:
    """Signed fleet ramp rate between two snapshots of every site.

    Cloud edges crossing a region move the whole fleet at once;
    the sign separates a morning climb from an evening fall.
    """
    _require_paired("start_outputs_w", start_outputs_w, "end_outputs_w", end_outputs_w)
    validation.require_positive("minutes", minutes)
    return (sum(end_outputs_w) - sum(start_outputs_w)) // minutes


def coincident_peak_w(site_peaks_w: tuple[int, ...], coincidence_bp: int) -> int:
    """Fleet peak allowing for sites peaking at different hours.

    Summing individual peaks overstates the connection need, so a
    coincidence share below 10_000 bp discounts the total.
    """
    _require_sites("site_peaks_w", site_peaks_w)
    validation.require_bp("coincidence_bp", coincidence_bp)
    return sum(site_peaks_w) * coincidence_bp // validation.FULL_BP


def portfolio_yield_variance_proxy_bp(yields_wh: tuple[int, ...]) -> int | None:
    """Relative spread of site yields around their mean, in bp.

    Squared deviations over the squared mean give a scale-free
    proxy: identical sites score zero whatever their size.
    """
    _require_sites("yields_wh", yields_wh)
    mean_wh = sum(yields_wh) // len(yields_wh)
    if mean_wh == 0:
        return None
    squared_deviations = sum((y - mean_wh) * (y - mean_wh) for y in yields_wh)
    return squared_deviations * validation.FULL_BP // (len(yields_wh) * mean_wh * mean_wh)


def top_site_share_bp(capacities_w: tuple[int, ...]) -> int | None:
    """Share of fleet capacity sitting in the single largest site.

    The quick concentration check behind the fuller HHI: a fleet
    dominated by one site inherits that site's outages wholesale.
    """
    _require_sites("capacities_w", capacities_w)
    return validation.ratio_bp(
        "largest_capacity_w", max(capacities_w), "total_capacity_w", sum(capacities_w)
    )


def fleet_weighted_degradation_bp(
    yields_wh: tuple[int, ...], degradations_bp: tuple[int, ...]
) -> int | None:
    """Degradation weighted by energy, where the loss actually bites.

    Weighting by yield rather than nameplate stops a shaded,
    fast-degrading corner site from skewing the fleet figure.
    """
    _require_paired("yields_wh", yields_wh, "degradations_bp", degradations_bp)
    for degradation in degradations_bp:
        validation.require_bp("degradations_bp", degradation)
    total_wh = sum(yields_wh)
    if total_wh == 0:
        return None
    pairs = zip(yields_wh, degradations_bp, strict=True)
    return sum(yield_wh * degradation for yield_wh, degradation in pairs) // total_wh


def curtailment_allocation_wh(
    total_curtailment_wh: int, site_capacity_w: int, total_capacity_w: int
) -> int | None:
    """One site's pro-rata share of a fleet curtailment instruction.

    Grid operators curtail the fleet; splitting by capacity keeps
    every owner bearing the same share of the lost energy.
    """
    validation.require_non_negative("total_curtailment_wh", total_curtailment_wh)
    validation.require_non_negative("site_capacity_w", site_capacity_w)
    validation.require_non_negative("total_capacity_w", total_capacity_w)
    if site_capacity_w > total_capacity_w:
        raise errors.InputError("bad_value", "site_capacity_w must not exceed total_capacity_w")
    if total_capacity_w == 0:
        if total_curtailment_wh > 0:
            raise errors.InputError(
                "bad_value", "total_curtailment_wh given without fleet capacity"
            )
        return None
    return total_curtailment_wh * site_capacity_w // total_capacity_w


def reserve_pooling_saving_w(standalone_reserves_w: tuple[int, ...], pooled_reserve_w: int) -> int:
    """Signed reserve capacity freed by pooling sites together.

    Sites rarely fail together, so one shared reserve undercuts
    the sum of standalone reserves; negative means it does not.
    """
    _require_sites("standalone_reserves_w", standalone_reserves_w)
    validation.require_non_negative("pooled_reserve_w", pooled_reserve_w)
    return sum(standalone_reserves_w) - pooled_reserve_w


def benchmark_percentile_rank_bp(site_yield_wh: int, peer_yields_wh: tuple[int, ...]) -> int:
    """Midrank percentile of one site among its peers, in bp.

    Peers below count whole and peers tied count half, so a site
    matching the whole fleet ranks at the median, 5_000 bp.
    """
    validation.require_non_negative("site_yield_wh", site_yield_wh)
    _require_sites("peer_yields_wh", peer_yields_wh)
    below = sum(1 for peer in peer_yields_wh if peer < site_yield_wh)
    tied = sum(1 for peer in peer_yields_wh if peer == site_yield_wh)
    return (2 * below + tied) * validation.FULL_BP // (2 * len(peer_yields_wh))
