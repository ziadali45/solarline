"""Tax credit arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the eligible project;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "tax_credit_area_capacity_watts",
    "tax_credit_cost_per_kw_cents",
    "tax_credit_days_to_threshold",
    "tax_credit_energy_after_loss_wh",
    "tax_credit_gross_required_watts",
    "tax_credit_headroom_watts",
    "tax_credit_interval_days",
    "tax_credit_loss_wh",
    "tax_credit_payback_months",
    "tax_credit_share_loss_bp",
    "tax_credit_units_required",
    "tax_credit_utilisation_bp",
]


def tax_credit_headroom_watts(
    taxcredit_capacity_watts: int, taxcredit_committed_watts: int, taxcredit_reserve_watts: int
) -> int:
    """Spare eligible basis after commitments and reserve for the eligible project."""
    validation.require_non_negative_fields(
        taxcredit_capacity_watts=taxcredit_capacity_watts,
        taxcredit_committed_watts=taxcredit_committed_watts,
        taxcredit_reserve_watts=taxcredit_reserve_watts,
    )
    return taxcredit_capacity_watts - taxcredit_committed_watts - taxcredit_reserve_watts


def tax_credit_utilisation_bp(
    taxcredit_used_watts: int, taxcredit_capacity_watts: int
) -> int | None:
    """Share of eligible basis in use by the eligible project, in basis points."""
    validation.require_non_negative_fields(
        taxcredit_used_watts=taxcredit_used_watts,
        taxcredit_capacity_watts=taxcredit_capacity_watts,
    )
    return validation.ratio_bp(
        "taxcredit_used_watts",
        taxcredit_used_watts,
        "taxcredit_capacity_watts",
        taxcredit_capacity_watts,
    )


def tax_credit_units_required(taxcredit_target_watts: int, taxcredit_unit_watts: int) -> int:
    """Whole units of eligible project needed to reach a watt target."""
    validation.require_non_negative("taxcredit_target_watts", taxcredit_target_watts)
    validation.require_positive("taxcredit_unit_watts", taxcredit_unit_watts)
    return validation.ceil_div(taxcredit_target_watts, taxcredit_unit_watts)


def tax_credit_energy_after_loss_wh(taxcredit_gross_wh: int, taxcredit_loss_bp: int) -> int:
    """Net watt-hours from the eligible project after a stated loss share."""
    validation.require_non_negative("taxcredit_gross_wh", taxcredit_gross_wh)
    validation.require_bp("taxcredit_loss_bp", taxcredit_loss_bp)
    return taxcredit_gross_wh * (validation.FULL_BP - taxcredit_loss_bp) // validation.FULL_BP


def tax_credit_loss_wh(taxcredit_gross_wh: int, taxcredit_loss_bp: int) -> int:
    """Watt-hours lost by the eligible project at a stated loss share."""
    validation.require_non_negative("taxcredit_gross_wh", taxcredit_gross_wh)
    validation.require_bp("taxcredit_loss_bp", taxcredit_loss_bp)
    return taxcredit_gross_wh * taxcredit_loss_bp // validation.FULL_BP


def tax_credit_days_to_threshold(
    taxcredit_current_units: int, taxcredit_threshold_units: int, taxcredit_units_per_day: int
) -> int:
    """Days until the eligible project reaches a stated threshold."""
    validation.require_non_negative("taxcredit_current_units", taxcredit_current_units)
    validation.require_positive_fields(
        taxcredit_threshold_units=taxcredit_threshold_units,
        taxcredit_units_per_day=taxcredit_units_per_day,
    )
    if taxcredit_current_units >= taxcredit_threshold_units:
        return 0
    return validation.ceil_div(
        taxcredit_threshold_units - taxcredit_current_units, taxcredit_units_per_day
    )


def tax_credit_interval_days(taxcredit_units_per_day: int, taxcredit_allowable_units: int) -> int:
    """Whole days the eligible project stays inside an allowance."""
    validation.require_positive("taxcredit_units_per_day", taxcredit_units_per_day)
    validation.require_non_negative("taxcredit_allowable_units", taxcredit_allowable_units)
    return taxcredit_allowable_units // taxcredit_units_per_day


def tax_credit_cost_per_kw_cents(taxcredit_total_cents: int, taxcredit_capacity_watts: int) -> int:
    """Compliance filing cost per kilowatt of eligible basis, in cents."""
    validation.require_non_negative("taxcredit_total_cents", taxcredit_total_cents)
    validation.require_positive("taxcredit_capacity_watts", taxcredit_capacity_watts)
    return validation.ceil_div(taxcredit_total_cents * 1000, taxcredit_capacity_watts)


def tax_credit_area_capacity_watts(taxcredit_area_m2: int, taxcredit_watts_per_m2: int) -> int:
    """Watts the eligible basis carries at a stated density."""
    validation.require_non_negative_fields(
        taxcredit_area_m2=taxcredit_area_m2,
        taxcredit_watts_per_m2=taxcredit_watts_per_m2,
    )
    return taxcredit_area_m2 * taxcredit_watts_per_m2


def tax_credit_share_loss_bp(
    taxcredit_affected_units: int, taxcredit_total_units: int, taxcredit_severity_bp: int
) -> int | None:
    """Yield loss when part of the eligible project fleet is affected."""
    validation.require_non_negative_fields(
        taxcredit_affected_units=taxcredit_affected_units,
        taxcredit_total_units=taxcredit_total_units,
    )
    validation.require_bp("taxcredit_severity_bp", taxcredit_severity_bp)
    if taxcredit_affected_units > taxcredit_total_units:
        raise errors.InputError(
            "bad_value", "taxcredit_affected_units exceeds taxcredit_total_units"
        )
    if taxcredit_total_units == 0:
        return None
    return taxcredit_affected_units * taxcredit_severity_bp // taxcredit_total_units


def tax_credit_gross_required_watts(taxcredit_net_watts: int, taxcredit_loss_bp: int) -> int:
    """Gross watts the eligible project must produce for a net target."""
    validation.require_non_negative("taxcredit_net_watts", taxcredit_net_watts)
    validation.require_bp("taxcredit_loss_bp", taxcredit_loss_bp)
    if taxcredit_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "taxcredit_loss_bp leaves no net output")
    return validation.ceil_div(
        taxcredit_net_watts * validation.FULL_BP, validation.FULL_BP - taxcredit_loss_bp
    )


def tax_credit_payback_months(
    taxcredit_cost_cents: int, taxcredit_monthly_saving_cents: int
) -> int:
    """Months for compliance filing savings to repay the eligible project outlay."""
    validation.require_non_negative("taxcredit_cost_cents", taxcredit_cost_cents)
    validation.require_positive("taxcredit_monthly_saving_cents", taxcredit_monthly_saving_cents)
    return validation.ceil_div(taxcredit_cost_cents, taxcredit_monthly_saving_cents)
