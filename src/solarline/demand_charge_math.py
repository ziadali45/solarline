"""Demand-charge arithmetic: billed peak, ratchets, power factor, shaving.

This is tariff billing on peak demand, not demand response: power
is integer watts, apparent power integer volt-amperes, energy
integer watt-hours (Wh), money integer cents and factors or shares
basis points (bp, 10_000 bp is 100%).  Division truncates toward
zero, signed shaving results included, so a peak that grew reports
a negative saving.  A per-kilowatt figure with no peak recorded
returns ``None``.  A power factor of zero describes no real power
at all and is refused where apparent power is derived from it.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "apparent_power_va",
    "battery_shaving_energy_wh",
    "billed_demand_w",
    "coincident_peak_contribution_w",
    "cost_per_peak_kw_cents",
    "demand_load_factor_bp",
    "demand_share_of_bill_bp",
    "monthly_demand_charge_cents",
    "peak_after_shaving_w",
    "power_factor_penalty_cents",
    "ratchet_charge_cents",
    "ratchet_demand_w",
    "required_shaving_w",
    "shaving_savings_cents",
]


def billed_demand_w(peak_w: int, minimum_w: int) -> int:
    """Demand actually billed: the peak, or the contracted floor."""
    validation.require_non_negative("peak_w", peak_w)
    validation.require_non_negative("minimum_w", minimum_w)
    return max(peak_w, minimum_w)


def monthly_demand_charge_cents(billed_w: int, rate_cents: int) -> int:
    """Monthly demand charge on billed demand at the tariff rate."""
    validation.require_non_negative("billed_w", billed_w)
    validation.require_non_negative("rate_cents", rate_cents)
    return billed_w * rate_cents // 1_000


def ratchet_demand_w(current_peak_w: int, highest_peak_w: int, ratchet_bp: int) -> int:
    """Billed demand under a ratchet clause tied to a past peak."""
    validation.require_non_negative("current_peak_w", current_peak_w)
    validation.require_non_negative("highest_peak_w", highest_peak_w)
    validation.require_bp("ratchet_bp", ratchet_bp)
    return max(current_peak_w, highest_peak_w * ratchet_bp // validation.FULL_BP)


def ratchet_charge_cents(
    current_peak_w: int,
    highest_peak_w: int,
    ratchet_bp: int,
    rate_cents: int,
) -> int:
    """Monthly charge once the ratchet has set the billed demand."""
    validation.require_non_negative("current_peak_w", current_peak_w)
    validation.require_non_negative("highest_peak_w", highest_peak_w)
    validation.require_bp("ratchet_bp", ratchet_bp)
    validation.require_non_negative("rate_cents", rate_cents)
    billed = max(current_peak_w, highest_peak_w * ratchet_bp // validation.FULL_BP)
    return billed * rate_cents // 1_000


def apparent_power_va(real_power_w: int, power_factor_bp: int) -> int:
    """Apparent power drawn at a given power factor, rounded up."""
    validation.require_non_negative("real_power_w", real_power_w)
    validation.require_range("power_factor_bp", power_factor_bp, 1, validation.FULL_BP)
    return validation.ceil_div(real_power_w * validation.FULL_BP, power_factor_bp)


def power_factor_penalty_cents(charge_cents: int, actual_pf_bp: int, threshold_pf_bp: int) -> int:
    """Penalty where power factor falls under the tariff threshold."""
    validation.require_non_negative("charge_cents", charge_cents)
    validation.require_bp("actual_pf_bp", actual_pf_bp)
    validation.require_range("threshold_pf_bp", threshold_pf_bp, 1, validation.FULL_BP)
    if actual_pf_bp >= threshold_pf_bp:
        return 0
    gap = threshold_pf_bp - actual_pf_bp
    return charge_cents * gap // threshold_pf_bp


def peak_after_shaving_w(peak_w: int, shaving_bp: int) -> int:
    """Peak remaining after shaving a stated share off it."""
    validation.require_non_negative("peak_w", peak_w)
    validation.require_bp("shaving_bp", shaving_bp)
    return peak_w * (validation.FULL_BP - shaving_bp) // validation.FULL_BP


def required_shaving_w(current_peak_w: int, target_peak_w: int) -> int:
    """Peak reduction needed to reach a target; zero if already there."""
    validation.require_non_negative("current_peak_w", current_peak_w)
    validation.require_non_negative("target_peak_w", target_peak_w)
    return max(0, current_peak_w - target_peak_w)


def shaving_savings_cents(peak_before_w: int, peak_after_w: int, rate_cents: int) -> int:
    """Signed monthly saving from a peak change at the demand rate."""
    validation.require_non_negative("peak_before_w", peak_before_w)
    validation.require_non_negative("peak_after_w", peak_after_w)
    validation.require_non_negative("rate_cents", rate_cents)
    product = (peak_before_w - peak_after_w) * rate_cents
    if product >= 0:
        return product // 1_000
    return -((-product) // 1_000)


def battery_shaving_energy_wh(shaved_w: int, minutes: int) -> int:
    """Battery energy to hold a shave for its duration, rounded up."""
    validation.require_non_negative("shaved_w", shaved_w)
    validation.require_non_negative("minutes", minutes)
    return validation.ceil_div(shaved_w * minutes, 60)


def demand_load_factor_bp(average_w: int, peak_w: int) -> int | None:
    """Average load as a share of peak; flat loads score near 100%."""
    return validation.ratio_bp("average_w", average_w, "peak_w", peak_w)


def coincident_peak_contribution_w(site_peak_w: int, coincidence_bp: int) -> int:
    """Share of a site peak landing on the network's own peak."""
    validation.require_non_negative("site_peak_w", site_peak_w)
    validation.require_bp("coincidence_bp", coincidence_bp)
    return site_peak_w * coincidence_bp // validation.FULL_BP


def demand_share_of_bill_bp(charge_cents: int, bill_cents: int) -> int | None:
    """Demand charge as a share of the whole bill."""
    return validation.ratio_bp(
        "charge_cents",
        charge_cents,
        "bill_cents",
        bill_cents,
    )


def cost_per_peak_kw_cents(charge_cents: int, peak_w: int) -> int | None:
    """Demand cost carried by each peak kilowatt; unknown unmetered."""
    validation.require_non_negative("charge_cents", charge_cents)
    validation.require_non_negative("peak_w", peak_w)
    if peak_w == 0:
        return None
    return charge_cents * 1_000 // peak_w
