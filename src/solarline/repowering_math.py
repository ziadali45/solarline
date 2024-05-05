"""Repowering arithmetic in exact integer units.

Money is integer cents, prices are cents per kilowatt-hour,
energy is watt-hours (Wh), power and capacity are watts (W),
shares are basis points (bp, 10_000 bp is 100%), mass is grams
and periods are whole days or years as each name states.  Signed
results stay signed: a repowering that shrinks capacity, salvage
that costs more to recover than it fetches and headroom already
breached all report negative rather than a clamped zero.  A rate
whose denominator is absent returns ``None`` -- unknown -- and
impossible combinations are refused.

The models are deliberately plain: gain is new capacity judged
against the old, payback spreads the yield uplift over days of a
year, and permit headroom is the allowed increase less the one
proposed.  Consenting, procurement and construction sequencing
belong to the project layer, not to the arithmetic that sizes
whether repowering is worth doing at all.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "capacity_increase_limit_w",
    "decommissioning_salvage_cents",
    "inverter_upsizing_headroom_w",
    "module_replacement_economics_cents",
    "permit_amendment_threshold_headroom_w",
    "recycling_cost_cents",
    "remaining_life_extension_value_cents",
    "repowering_capex_per_w_cents",
    "repowering_downtime_loss_cents",
    "repowering_gain_bp",
    "stranded_asset_write_down_cents",
    "yield_uplift_payback_days",
]

_WH_PER_KWH = 1_000
_GRAMS_PER_KG = 1_000
_DAYS_PER_YEAR = 365
# Annual margins beyond this describe a portfolio, not one plant.
_MAX_ANNUAL_MARGIN_CENTS = 10_000_000_000


def repowering_gain_bp(old_capacity_w: int, new_capacity_w: int) -> int | None:
    """Signed capacity gain from repowering, against the old plant.

    A smaller replacement reports negative; no old plant and no
    new one is unknown, while building on nothing is greenfield,
    not repowering, and is refused here.
    """
    validation.require_non_negative("old_capacity_w", old_capacity_w)
    validation.require_non_negative("new_capacity_w", new_capacity_w)
    if old_capacity_w == 0:
        if new_capacity_w > 0:
            raise InputError("bad_value", "new_capacity_w given without an old plant")
        return None
    return (new_capacity_w - old_capacity_w) * validation.FULL_BP // old_capacity_w


def module_replacement_economics_cents(
    old_yield_wh_per_year: int,
    new_yield_wh_per_year: int,
    price_cents_per_kwh: int,
    years: int,
    replacement_cost_cents: int,
) -> int:
    """Signed net of swapping modules over the remaining term.

    Extra yield valued at the energy price over the years left,
    less what the swap costs; a swap that never pays reports
    negative rather than being dressed up as break-even.
    """
    validation.require_non_negative("old_yield_wh_per_year", old_yield_wh_per_year)
    validation.require_non_negative("new_yield_wh_per_year", new_yield_wh_per_year)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    validation.require_positive("years", years)
    validation.require_non_negative("replacement_cost_cents", replacement_cost_cents)
    uplift_wh = (new_yield_wh_per_year - old_yield_wh_per_year) * years
    return uplift_wh * price_cents_per_kwh // _WH_PER_KWH - replacement_cost_cents


def inverter_upsizing_headroom_w(
    inverter_capacity_w: int, array_peak_w: int, headroom_bp: int
) -> int:
    """Signed inverter headroom over the array peak plus margin.

    The required capacity carries the agreed headroom share and
    rounds up; negative means the inverter is already undersized
    for the repowered array.
    """
    validation.require_non_negative("inverter_capacity_w", inverter_capacity_w)
    validation.require_positive("array_peak_w", array_peak_w)
    validation.require_bp("headroom_bp", headroom_bp)
    required_w = validation.ceil_div(
        array_peak_w * (validation.FULL_BP + headroom_bp), validation.FULL_BP
    )
    return inverter_capacity_w - required_w


def remaining_life_extension_value_cents(
    annual_margin_cents: int, extension_years: int, refurbishment_cost_cents: int
) -> int:
    """Signed value of extending plant life by whole years.

    Annual margin over the extension less the refurbishment that
    buys it; extending a loss-making plant reports negative.
    """
    validation.require_range(
        "annual_margin_cents",
        annual_margin_cents,
        -_MAX_ANNUAL_MARGIN_CENTS,
        _MAX_ANNUAL_MARGIN_CENTS,
    )
    validation.require_positive("extension_years", extension_years)
    validation.require_non_negative("refurbishment_cost_cents", refurbishment_cost_cents)
    return annual_margin_cents * extension_years - refurbishment_cost_cents


def decommissioning_salvage_cents(
    module_count: int,
    salvage_cents_per_module: int,
    removal_cost_cents_per_module: int,
) -> int:
    """Signed net salvage from decommissioning the old modules.

    Salvage value less removal cost, per module; when removal
    costs more than the modules fetch the net is negative and
    belongs in the repowering budget as a cost.
    """
    validation.require_non_negative("module_count", module_count)
    validation.require_non_negative("salvage_cents_per_module", salvage_cents_per_module)
    validation.require_non_negative("removal_cost_cents_per_module", removal_cost_cents_per_module)
    return module_count * (salvage_cents_per_module - removal_cost_cents_per_module)


def repowering_capex_per_w_cents(total_capex_cents: int, new_capacity_w: int) -> int:
    """Capital cost per watt of repowered capacity, rounded up.

    Judged on the new capacity the money buys, and rounded up so
    a part-cent per watt is never hidden by integer division.
    """
    validation.require_non_negative("total_capex_cents", total_capex_cents)
    validation.require_positive("new_capacity_w", new_capacity_w)
    return validation.ceil_div(total_capex_cents, new_capacity_w)


def yield_uplift_payback_days(capex_cents: int, annual_uplift_value_cents: int) -> int:
    """Whole days for the yield uplift to repay the capital cost.

    The annual uplift is spread over the days of a year and the
    result rounds up; no uplift means no payback and is refused
    rather than reported as an infinite or zero wait.
    """
    validation.require_non_negative("capex_cents", capex_cents)
    validation.require_positive("annual_uplift_value_cents", annual_uplift_value_cents)
    return validation.ceil_div(capex_cents * _DAYS_PER_YEAR, annual_uplift_value_cents)


def stranded_asset_write_down_cents(
    book_value_cents: int, unamortised_bp: int, salvage_value_cents: int
) -> int:
    """Signed write-down on assets stranded by repowering early.

    The unamortised share of book value less what salvage
    recovers; salvage above that share reports a negative
    write-down, which is a gain and is named as one by its sign.
    """
    validation.require_non_negative("book_value_cents", book_value_cents)
    validation.require_bp("unamortised_bp", unamortised_bp)
    validation.require_non_negative("salvage_value_cents", salvage_value_cents)
    stranded = book_value_cents * unamortised_bp // validation.FULL_BP
    return stranded - salvage_value_cents


def permit_amendment_threshold_headroom_w(
    old_capacity_w: int, new_capacity_w: int, threshold_bp: int
) -> int:
    """Signed headroom under the permit amendment threshold.

    The increase the existing permit tolerates, less the increase
    proposed; negative means an amendment is needed before work.
    """
    validation.require_positive("old_capacity_w", old_capacity_w)
    validation.require_non_negative("new_capacity_w", new_capacity_w)
    validation.require_bp("threshold_bp", threshold_bp)
    allowed_increase_w = old_capacity_w * threshold_bp // validation.FULL_BP
    return allowed_increase_w - (new_capacity_w - old_capacity_w)


def recycling_cost_cents(module_count: int, grams_per_module: int, cents_per_kg: int) -> int:
    """Cost of recycling removed modules, priced by mass.

    Module mass in grams is priced per kilogram and rounded up,
    so a part-kilogram is never recycled for free on paper.
    """
    validation.require_non_negative("module_count", module_count)
    validation.require_positive("grams_per_module", grams_per_module)
    validation.require_positive("cents_per_kg", cents_per_kg)
    total_grams = module_count * grams_per_module
    return validation.ceil_div(total_grams * cents_per_kg, _GRAMS_PER_KG)


def repowering_downtime_loss_cents(
    daily_yield_wh: int, downtime_days: int, price_cents_per_kwh: int
) -> int:
    """Value of generation lost while the plant is down to repower.

    Expected daily yield over the downtime days at the energy
    price; the loss is a cost of the project, not a surprise.
    """
    validation.require_non_negative("daily_yield_wh", daily_yield_wh)
    validation.require_non_negative("downtime_days", downtime_days)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    lost_wh = daily_yield_wh * downtime_days
    return lost_wh * price_cents_per_kwh // _WH_PER_KWH


def capacity_increase_limit_w(
    existing_capacity_w: int, limit_bp: int, proposed_capacity_w: int
) -> int:
    """Signed distance from a proposal to the capacity increase limit.

    The limit is the existing capacity grown by the allowed
    share; negative means the proposal exceeds what the
    connection agreement permits.
    """
    validation.require_positive("existing_capacity_w", existing_capacity_w)
    validation.require_bp("limit_bp", limit_bp, maximum=2 * validation.FULL_BP)
    validation.require_non_negative("proposed_capacity_w", proposed_capacity_w)
    limit_w = existing_capacity_w * (validation.FULL_BP + limit_bp) // validation.FULL_BP
    return limit_w - proposed_capacity_w
