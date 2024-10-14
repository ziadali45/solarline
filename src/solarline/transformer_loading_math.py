"""Transformer loading arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the transformer;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "transformer_loading_area_capacity_watts",
    "transformer_loading_cost_per_kw_cents",
    "transformer_loading_days_to_threshold",
    "transformer_loading_energy_after_loss_wh",
    "transformer_loading_gross_required_watts",
    "transformer_loading_headroom_watts",
    "transformer_loading_interval_days",
    "transformer_loading_loss_wh",
    "transformer_loading_payback_months",
    "transformer_loading_share_loss_bp",
    "transformer_loading_units_required",
    "transformer_loading_utilisation_bp",
]


def transformer_loading_headroom_watts(
    xfmr_capacity_watts: int, xfmr_committed_watts: int, xfmr_reserve_watts: int
) -> int:
    """Spare nameplate capacity after commitments and reserve for the transformer."""
    validation.require_non_negative_fields(
        xfmr_capacity_watts=xfmr_capacity_watts,
        xfmr_committed_watts=xfmr_committed_watts,
        xfmr_reserve_watts=xfmr_reserve_watts,
    )
    return xfmr_capacity_watts - xfmr_committed_watts - xfmr_reserve_watts


def transformer_loading_utilisation_bp(
    xfmr_used_watts: int, xfmr_capacity_watts: int
) -> int | None:
    """Share of nameplate capacity in use by the transformer, in basis points."""
    validation.require_non_negative_fields(
        xfmr_used_watts=xfmr_used_watts,
        xfmr_capacity_watts=xfmr_capacity_watts,
    )
    return validation.ratio_bp(
        "xfmr_used_watts", xfmr_used_watts, "xfmr_capacity_watts", xfmr_capacity_watts
    )


def transformer_loading_units_required(xfmr_target_watts: int, xfmr_unit_watts: int) -> int:
    """Whole units of transformer needed to reach a watt target."""
    validation.require_non_negative("xfmr_target_watts", xfmr_target_watts)
    validation.require_positive("xfmr_unit_watts", xfmr_unit_watts)
    return validation.ceil_div(xfmr_target_watts, xfmr_unit_watts)


def transformer_loading_energy_after_loss_wh(xfmr_gross_wh: int, xfmr_loss_bp: int) -> int:
    """Net watt-hours from the transformer after a stated loss share."""
    validation.require_non_negative("xfmr_gross_wh", xfmr_gross_wh)
    validation.require_bp("xfmr_loss_bp", xfmr_loss_bp)
    return xfmr_gross_wh * (validation.FULL_BP - xfmr_loss_bp) // validation.FULL_BP


def transformer_loading_loss_wh(xfmr_gross_wh: int, xfmr_loss_bp: int) -> int:
    """Watt-hours lost by the transformer at a stated loss share."""
    validation.require_non_negative("xfmr_gross_wh", xfmr_gross_wh)
    validation.require_bp("xfmr_loss_bp", xfmr_loss_bp)
    return xfmr_gross_wh * xfmr_loss_bp // validation.FULL_BP


def transformer_loading_days_to_threshold(
    xfmr_current_units: int, xfmr_threshold_units: int, xfmr_units_per_day: int
) -> int:
    """Days until the transformer reaches a stated threshold."""
    validation.require_non_negative("xfmr_current_units", xfmr_current_units)
    validation.require_positive_fields(
        xfmr_threshold_units=xfmr_threshold_units,
        xfmr_units_per_day=xfmr_units_per_day,
    )
    if xfmr_current_units >= xfmr_threshold_units:
        return 0
    return validation.ceil_div(xfmr_threshold_units - xfmr_current_units, xfmr_units_per_day)


def transformer_loading_interval_days(xfmr_units_per_day: int, xfmr_allowable_units: int) -> int:
    """Whole days the transformer stays inside an allowance."""
    validation.require_positive("xfmr_units_per_day", xfmr_units_per_day)
    validation.require_non_negative("xfmr_allowable_units", xfmr_allowable_units)
    return xfmr_allowable_units // xfmr_units_per_day


def transformer_loading_cost_per_kw_cents(xfmr_total_cents: int, xfmr_capacity_watts: int) -> int:
    """Oil testing cost per kilowatt of nameplate capacity, in cents."""
    validation.require_non_negative("xfmr_total_cents", xfmr_total_cents)
    validation.require_positive("xfmr_capacity_watts", xfmr_capacity_watts)
    return validation.ceil_div(xfmr_total_cents * 1000, xfmr_capacity_watts)


def transformer_loading_area_capacity_watts(xfmr_area_m2: int, xfmr_watts_per_m2: int) -> int:
    """Watts the nameplate capacity carries at a stated density."""
    validation.require_non_negative_fields(
        xfmr_area_m2=xfmr_area_m2,
        xfmr_watts_per_m2=xfmr_watts_per_m2,
    )
    return xfmr_area_m2 * xfmr_watts_per_m2


def transformer_loading_share_loss_bp(
    xfmr_affected_units: int, xfmr_total_units: int, xfmr_severity_bp: int
) -> int | None:
    """Yield loss when part of the transformer fleet is affected."""
    validation.require_non_negative_fields(
        xfmr_affected_units=xfmr_affected_units,
        xfmr_total_units=xfmr_total_units,
    )
    validation.require_bp("xfmr_severity_bp", xfmr_severity_bp)
    if xfmr_affected_units > xfmr_total_units:
        raise errors.InputError("bad_value", "xfmr_affected_units exceeds xfmr_total_units")
    if xfmr_total_units == 0:
        return None
    return xfmr_affected_units * xfmr_severity_bp // xfmr_total_units


def transformer_loading_gross_required_watts(xfmr_net_watts: int, xfmr_loss_bp: int) -> int:
    """Gross watts the transformer must produce for a net target."""
    validation.require_non_negative("xfmr_net_watts", xfmr_net_watts)
    validation.require_bp("xfmr_loss_bp", xfmr_loss_bp)
    if xfmr_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "xfmr_loss_bp leaves no net output")
    return validation.ceil_div(
        xfmr_net_watts * validation.FULL_BP, validation.FULL_BP - xfmr_loss_bp
    )


def transformer_loading_payback_months(xfmr_cost_cents: int, xfmr_monthly_saving_cents: int) -> int:
    """Months for oil testing savings to repay the transformer outlay."""
    validation.require_non_negative("xfmr_cost_cents", xfmr_cost_cents)
    validation.require_positive("xfmr_monthly_saving_cents", xfmr_monthly_saving_cents)
    return validation.ceil_div(xfmr_cost_cents, xfmr_monthly_saving_cents)
