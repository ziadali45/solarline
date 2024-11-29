"""Lifecycle assessment arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the assessed system;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "lifecycle_assessment_area_capacity_watts",
    "lifecycle_assessment_cost_per_kw_cents",
    "lifecycle_assessment_days_to_threshold",
    "lifecycle_assessment_energy_after_loss_wh",
    "lifecycle_assessment_gross_required_watts",
    "lifecycle_assessment_headroom_watts",
    "lifecycle_assessment_interval_days",
    "lifecycle_assessment_loss_wh",
    "lifecycle_assessment_payback_months",
    "lifecycle_assessment_share_loss_bp",
    "lifecycle_assessment_units_required",
    "lifecycle_assessment_utilisation_bp",
]


def lifecycle_assessment_headroom_watts(
    lca_capacity_watts: int, lca_committed_watts: int, lca_reserve_watts: int
) -> int:
    """Spare lifetime yield after commitments and reserve for the assessed system."""
    validation.require_non_negative_fields(
        lca_capacity_watts=lca_capacity_watts,
        lca_committed_watts=lca_committed_watts,
        lca_reserve_watts=lca_reserve_watts,
    )
    return lca_capacity_watts - lca_committed_watts - lca_reserve_watts


def lifecycle_assessment_utilisation_bp(lca_used_watts: int, lca_capacity_watts: int) -> int | None:
    """Share of lifetime yield in use by the assessed system, in basis points."""
    validation.require_non_negative_fields(
        lca_used_watts=lca_used_watts,
        lca_capacity_watts=lca_capacity_watts,
    )
    return validation.ratio_bp(
        "lca_used_watts", lca_used_watts, "lca_capacity_watts", lca_capacity_watts
    )


def lifecycle_assessment_units_required(lca_target_watts: int, lca_unit_watts: int) -> int:
    """Whole units of assessed system needed to reach a watt target."""
    validation.require_non_negative("lca_target_watts", lca_target_watts)
    validation.require_positive("lca_unit_watts", lca_unit_watts)
    return validation.ceil_div(lca_target_watts, lca_unit_watts)


def lifecycle_assessment_energy_after_loss_wh(lca_gross_wh: int, lca_loss_bp: int) -> int:
    """Net watt-hours from the assessed system after a stated loss share."""
    validation.require_non_negative("lca_gross_wh", lca_gross_wh)
    validation.require_bp("lca_loss_bp", lca_loss_bp)
    return lca_gross_wh * (validation.FULL_BP - lca_loss_bp) // validation.FULL_BP


def lifecycle_assessment_loss_wh(lca_gross_wh: int, lca_loss_bp: int) -> int:
    """Watt-hours lost by the assessed system at a stated loss share."""
    validation.require_non_negative("lca_gross_wh", lca_gross_wh)
    validation.require_bp("lca_loss_bp", lca_loss_bp)
    return lca_gross_wh * lca_loss_bp // validation.FULL_BP


def lifecycle_assessment_days_to_threshold(
    lca_current_units: int, lca_threshold_units: int, lca_units_per_day: int
) -> int:
    """Days until the assessed system reaches a stated threshold."""
    validation.require_non_negative("lca_current_units", lca_current_units)
    validation.require_positive_fields(
        lca_threshold_units=lca_threshold_units,
        lca_units_per_day=lca_units_per_day,
    )
    if lca_current_units >= lca_threshold_units:
        return 0
    return validation.ceil_div(lca_threshold_units - lca_current_units, lca_units_per_day)


def lifecycle_assessment_interval_days(lca_units_per_day: int, lca_allowable_units: int) -> int:
    """Whole days the assessed system stays inside an allowance."""
    validation.require_positive("lca_units_per_day", lca_units_per_day)
    validation.require_non_negative("lca_allowable_units", lca_allowable_units)
    return lca_allowable_units // lca_units_per_day


def lifecycle_assessment_cost_per_kw_cents(lca_total_cents: int, lca_capacity_watts: int) -> int:
    """Assessment study cost per kilowatt of lifetime yield, in cents."""
    validation.require_non_negative("lca_total_cents", lca_total_cents)
    validation.require_positive("lca_capacity_watts", lca_capacity_watts)
    return validation.ceil_div(lca_total_cents * 1000, lca_capacity_watts)


def lifecycle_assessment_area_capacity_watts(lca_area_m2: int, lca_watts_per_m2: int) -> int:
    """Watts the lifetime yield carries at a stated density."""
    validation.require_non_negative_fields(
        lca_area_m2=lca_area_m2,
        lca_watts_per_m2=lca_watts_per_m2,
    )
    return lca_area_m2 * lca_watts_per_m2


def lifecycle_assessment_share_loss_bp(
    lca_affected_units: int, lca_total_units: int, lca_severity_bp: int
) -> int | None:
    """Yield loss when part of the assessed system fleet is affected."""
    validation.require_non_negative_fields(
        lca_affected_units=lca_affected_units,
        lca_total_units=lca_total_units,
    )
    validation.require_bp("lca_severity_bp", lca_severity_bp)
    if lca_affected_units > lca_total_units:
        raise errors.InputError("bad_value", "lca_affected_units exceeds lca_total_units")
    if lca_total_units == 0:
        return None
    return lca_affected_units * lca_severity_bp // lca_total_units


def lifecycle_assessment_gross_required_watts(lca_net_watts: int, lca_loss_bp: int) -> int:
    """Gross watts the assessed system must produce for a net target."""
    validation.require_non_negative("lca_net_watts", lca_net_watts)
    validation.require_bp("lca_loss_bp", lca_loss_bp)
    if lca_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "lca_loss_bp leaves no net output")
    return validation.ceil_div(lca_net_watts * validation.FULL_BP, validation.FULL_BP - lca_loss_bp)


def lifecycle_assessment_payback_months(lca_cost_cents: int, lca_monthly_saving_cents: int) -> int:
    """Months for assessment study savings to repay the assessed system outlay."""
    validation.require_non_negative("lca_cost_cents", lca_cost_cents)
    validation.require_positive("lca_monthly_saving_cents", lca_monthly_saving_cents)
    return validation.ceil_div(lca_cost_cents, lca_monthly_saving_cents)
