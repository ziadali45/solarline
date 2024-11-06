"""Mismatch loss arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the module string;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "mismatch_loss_area_capacity_watts",
    "mismatch_loss_cost_per_kw_cents",
    "mismatch_loss_days_to_threshold",
    "mismatch_loss_energy_after_loss_wh",
    "mismatch_loss_gross_required_watts",
    "mismatch_loss_headroom_watts",
    "mismatch_loss_interval_days",
    "mismatch_loss_loss_wh",
    "mismatch_loss_payback_months",
    "mismatch_loss_share_loss_bp",
    "mismatch_loss_units_required",
    "mismatch_loss_utilisation_bp",
]


def mismatch_loss_headroom_watts(
    mismatch_capacity_watts: int, mismatch_committed_watts: int, mismatch_reserve_watts: int
) -> int:
    """Spare string capacity after commitments and reserve for the module string."""
    validation.require_non_negative_fields(
        mismatch_capacity_watts=mismatch_capacity_watts,
        mismatch_committed_watts=mismatch_committed_watts,
        mismatch_reserve_watts=mismatch_reserve_watts,
    )
    return mismatch_capacity_watts - mismatch_committed_watts - mismatch_reserve_watts


def mismatch_loss_utilisation_bp(
    mismatch_used_watts: int, mismatch_capacity_watts: int
) -> int | None:
    """Share of string capacity in use by the module string, in basis points."""
    validation.require_non_negative_fields(
        mismatch_used_watts=mismatch_used_watts,
        mismatch_capacity_watts=mismatch_capacity_watts,
    )
    return validation.ratio_bp(
        "mismatch_used_watts",
        mismatch_used_watts,
        "mismatch_capacity_watts",
        mismatch_capacity_watts,
    )


def mismatch_loss_units_required(mismatch_target_watts: int, mismatch_unit_watts: int) -> int:
    """Whole units of module string needed to reach a watt target."""
    validation.require_non_negative("mismatch_target_watts", mismatch_target_watts)
    validation.require_positive("mismatch_unit_watts", mismatch_unit_watts)
    return validation.ceil_div(mismatch_target_watts, mismatch_unit_watts)


def mismatch_loss_energy_after_loss_wh(mismatch_gross_wh: int, mismatch_loss_bp: int) -> int:
    """Net watt-hours from the module string after a stated loss share."""
    validation.require_non_negative("mismatch_gross_wh", mismatch_gross_wh)
    validation.require_bp("mismatch_loss_bp", mismatch_loss_bp)
    return mismatch_gross_wh * (validation.FULL_BP - mismatch_loss_bp) // validation.FULL_BP


def mismatch_loss_loss_wh(mismatch_gross_wh: int, mismatch_loss_bp: int) -> int:
    """Watt-hours lost by the module string at a stated loss share."""
    validation.require_non_negative("mismatch_gross_wh", mismatch_gross_wh)
    validation.require_bp("mismatch_loss_bp", mismatch_loss_bp)
    return mismatch_gross_wh * mismatch_loss_bp // validation.FULL_BP


def mismatch_loss_days_to_threshold(
    mismatch_current_units: int, mismatch_threshold_units: int, mismatch_units_per_day: int
) -> int:
    """Days until the module string reaches a stated threshold."""
    validation.require_non_negative("mismatch_current_units", mismatch_current_units)
    validation.require_positive_fields(
        mismatch_threshold_units=mismatch_threshold_units,
        mismatch_units_per_day=mismatch_units_per_day,
    )
    if mismatch_current_units >= mismatch_threshold_units:
        return 0
    return validation.ceil_div(
        mismatch_threshold_units - mismatch_current_units, mismatch_units_per_day
    )


def mismatch_loss_interval_days(mismatch_units_per_day: int, mismatch_allowable_units: int) -> int:
    """Whole days the module string stays inside an allowance."""
    validation.require_positive("mismatch_units_per_day", mismatch_units_per_day)
    validation.require_non_negative("mismatch_allowable_units", mismatch_allowable_units)
    return mismatch_allowable_units // mismatch_units_per_day


def mismatch_loss_cost_per_kw_cents(mismatch_total_cents: int, mismatch_capacity_watts: int) -> int:
    """Re-stringing cost per kilowatt of string capacity, in cents."""
    validation.require_non_negative("mismatch_total_cents", mismatch_total_cents)
    validation.require_positive("mismatch_capacity_watts", mismatch_capacity_watts)
    return validation.ceil_div(mismatch_total_cents * 1000, mismatch_capacity_watts)


def mismatch_loss_area_capacity_watts(mismatch_area_m2: int, mismatch_watts_per_m2: int) -> int:
    """Watts the string capacity carries at a stated density."""
    validation.require_non_negative_fields(
        mismatch_area_m2=mismatch_area_m2,
        mismatch_watts_per_m2=mismatch_watts_per_m2,
    )
    return mismatch_area_m2 * mismatch_watts_per_m2


def mismatch_loss_share_loss_bp(
    mismatch_affected_units: int, mismatch_total_units: int, mismatch_severity_bp: int
) -> int | None:
    """Yield loss when part of the module string fleet is affected."""
    validation.require_non_negative_fields(
        mismatch_affected_units=mismatch_affected_units,
        mismatch_total_units=mismatch_total_units,
    )
    validation.require_bp("mismatch_severity_bp", mismatch_severity_bp)
    if mismatch_affected_units > mismatch_total_units:
        raise errors.InputError("bad_value", "mismatch_affected_units exceeds mismatch_total_units")
    if mismatch_total_units == 0:
        return None
    return mismatch_affected_units * mismatch_severity_bp // mismatch_total_units


def mismatch_loss_gross_required_watts(mismatch_net_watts: int, mismatch_loss_bp: int) -> int:
    """Gross watts the module string must produce for a net target."""
    validation.require_non_negative("mismatch_net_watts", mismatch_net_watts)
    validation.require_bp("mismatch_loss_bp", mismatch_loss_bp)
    if mismatch_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "mismatch_loss_bp leaves no net output")
    return validation.ceil_div(
        mismatch_net_watts * validation.FULL_BP, validation.FULL_BP - mismatch_loss_bp
    )


def mismatch_loss_payback_months(
    mismatch_cost_cents: int, mismatch_monthly_saving_cents: int
) -> int:
    """Months for re-stringing savings to repay the module string outlay."""
    validation.require_non_negative("mismatch_cost_cents", mismatch_cost_cents)
    validation.require_positive("mismatch_monthly_saving_cents", mismatch_monthly_saving_cents)
    return validation.ceil_div(mismatch_cost_cents, mismatch_monthly_saving_cents)
