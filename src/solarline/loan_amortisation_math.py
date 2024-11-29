"""Loan amortisation arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the facility loan;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "loan_amortisation_area_capacity_watts",
    "loan_amortisation_cost_per_kw_cents",
    "loan_amortisation_days_to_threshold",
    "loan_amortisation_energy_after_loss_wh",
    "loan_amortisation_gross_required_watts",
    "loan_amortisation_headroom_watts",
    "loan_amortisation_interval_days",
    "loan_amortisation_loss_wh",
    "loan_amortisation_payback_months",
    "loan_amortisation_share_loss_bp",
    "loan_amortisation_units_required",
    "loan_amortisation_utilisation_bp",
]


def loan_amortisation_headroom_watts(
    loan_capacity_watts: int, loan_committed_watts: int, loan_reserve_watts: int
) -> int:
    """Spare principal balance after commitments and reserve for the facility loan."""
    validation.require_non_negative_fields(
        loan_capacity_watts=loan_capacity_watts,
        loan_committed_watts=loan_committed_watts,
        loan_reserve_watts=loan_reserve_watts,
    )
    return loan_capacity_watts - loan_committed_watts - loan_reserve_watts


def loan_amortisation_utilisation_bp(loan_used_watts: int, loan_capacity_watts: int) -> int | None:
    """Share of principal balance in use by the facility loan, in basis points."""
    validation.require_non_negative_fields(
        loan_used_watts=loan_used_watts,
        loan_capacity_watts=loan_capacity_watts,
    )
    return validation.ratio_bp(
        "loan_used_watts", loan_used_watts, "loan_capacity_watts", loan_capacity_watts
    )


def loan_amortisation_units_required(loan_target_watts: int, loan_unit_watts: int) -> int:
    """Whole units of facility loan needed to reach a watt target."""
    validation.require_non_negative("loan_target_watts", loan_target_watts)
    validation.require_positive("loan_unit_watts", loan_unit_watts)
    return validation.ceil_div(loan_target_watts, loan_unit_watts)


def loan_amortisation_energy_after_loss_wh(loan_gross_wh: int, loan_loss_bp: int) -> int:
    """Net watt-hours from the facility loan after a stated loss share."""
    validation.require_non_negative("loan_gross_wh", loan_gross_wh)
    validation.require_bp("loan_loss_bp", loan_loss_bp)
    return loan_gross_wh * (validation.FULL_BP - loan_loss_bp) // validation.FULL_BP


def loan_amortisation_loss_wh(loan_gross_wh: int, loan_loss_bp: int) -> int:
    """Watt-hours lost by the facility loan at a stated loss share."""
    validation.require_non_negative("loan_gross_wh", loan_gross_wh)
    validation.require_bp("loan_loss_bp", loan_loss_bp)
    return loan_gross_wh * loan_loss_bp // validation.FULL_BP


def loan_amortisation_days_to_threshold(
    loan_current_units: int, loan_threshold_units: int, loan_units_per_day: int
) -> int:
    """Days until the facility loan reaches a stated threshold."""
    validation.require_non_negative("loan_current_units", loan_current_units)
    validation.require_positive_fields(
        loan_threshold_units=loan_threshold_units,
        loan_units_per_day=loan_units_per_day,
    )
    if loan_current_units >= loan_threshold_units:
        return 0
    return validation.ceil_div(loan_threshold_units - loan_current_units, loan_units_per_day)


def loan_amortisation_interval_days(loan_units_per_day: int, loan_allowable_units: int) -> int:
    """Whole days the facility loan stays inside an allowance."""
    validation.require_positive("loan_units_per_day", loan_units_per_day)
    validation.require_non_negative("loan_allowable_units", loan_allowable_units)
    return loan_allowable_units // loan_units_per_day


def loan_amortisation_cost_per_kw_cents(loan_total_cents: int, loan_capacity_watts: int) -> int:
    """Arrangement fee cost per kilowatt of principal balance, in cents."""
    validation.require_non_negative("loan_total_cents", loan_total_cents)
    validation.require_positive("loan_capacity_watts", loan_capacity_watts)
    return validation.ceil_div(loan_total_cents * 1000, loan_capacity_watts)


def loan_amortisation_area_capacity_watts(loan_area_m2: int, loan_watts_per_m2: int) -> int:
    """Watts the principal balance carries at a stated density."""
    validation.require_non_negative_fields(
        loan_area_m2=loan_area_m2,
        loan_watts_per_m2=loan_watts_per_m2,
    )
    return loan_area_m2 * loan_watts_per_m2


def loan_amortisation_share_loss_bp(
    loan_affected_units: int, loan_total_units: int, loan_severity_bp: int
) -> int | None:
    """Yield loss when part of the facility loan fleet is affected."""
    validation.require_non_negative_fields(
        loan_affected_units=loan_affected_units,
        loan_total_units=loan_total_units,
    )
    validation.require_bp("loan_severity_bp", loan_severity_bp)
    if loan_affected_units > loan_total_units:
        raise errors.InputError("bad_value", "loan_affected_units exceeds loan_total_units")
    if loan_total_units == 0:
        return None
    return loan_affected_units * loan_severity_bp // loan_total_units


def loan_amortisation_gross_required_watts(loan_net_watts: int, loan_loss_bp: int) -> int:
    """Gross watts the facility loan must produce for a net target."""
    validation.require_non_negative("loan_net_watts", loan_net_watts)
    validation.require_bp("loan_loss_bp", loan_loss_bp)
    if loan_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "loan_loss_bp leaves no net output")
    return validation.ceil_div(
        loan_net_watts * validation.FULL_BP, validation.FULL_BP - loan_loss_bp
    )


def loan_amortisation_payback_months(loan_cost_cents: int, loan_monthly_saving_cents: int) -> int:
    """Months for arrangement fee savings to repay the facility loan outlay."""
    validation.require_non_negative("loan_cost_cents", loan_cost_cents)
    validation.require_positive("loan_monthly_saving_cents", loan_monthly_saving_cents)
    return validation.ceil_div(loan_cost_cents, loan_monthly_saving_cents)
