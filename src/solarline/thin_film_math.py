"""Thin-film module arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the deposition run;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "thin_film_area_capacity_watts",
    "thin_film_cost_per_kw_cents",
    "thin_film_days_to_threshold",
    "thin_film_energy_after_loss_wh",
    "thin_film_gross_required_watts",
    "thin_film_headroom_watts",
    "thin_film_interval_days",
    "thin_film_loss_wh",
    "thin_film_payback_months",
    "thin_film_share_loss_bp",
    "thin_film_units_required",
    "thin_film_utilisation_bp",
]


def thin_film_headroom_watts(
    film_capacity_watts: int, film_committed_watts: int, film_reserve_watts: int
) -> int:
    """Spare substrate area after commitments and reserve for the deposition run."""
    validation.require_non_negative_fields(
        film_capacity_watts=film_capacity_watts,
        film_committed_watts=film_committed_watts,
        film_reserve_watts=film_reserve_watts,
    )
    return film_capacity_watts - film_committed_watts - film_reserve_watts


def thin_film_utilisation_bp(film_used_watts: int, film_capacity_watts: int) -> int | None:
    """Share of substrate area in use by the deposition run, in basis points."""
    validation.require_non_negative_fields(
        film_used_watts=film_used_watts,
        film_capacity_watts=film_capacity_watts,
    )
    return validation.ratio_bp(
        "film_used_watts", film_used_watts, "film_capacity_watts", film_capacity_watts
    )


def thin_film_units_required(film_target_watts: int, film_unit_watts: int) -> int:
    """Whole units of deposition run needed to reach a watt target."""
    validation.require_non_negative("film_target_watts", film_target_watts)
    validation.require_positive("film_unit_watts", film_unit_watts)
    return validation.ceil_div(film_target_watts, film_unit_watts)


def thin_film_energy_after_loss_wh(film_gross_wh: int, film_loss_bp: int) -> int:
    """Net watt-hours from the deposition run after a stated loss share."""
    validation.require_non_negative("film_gross_wh", film_gross_wh)
    validation.require_bp("film_loss_bp", film_loss_bp)
    return film_gross_wh * (validation.FULL_BP - film_loss_bp) // validation.FULL_BP


def thin_film_loss_wh(film_gross_wh: int, film_loss_bp: int) -> int:
    """Watt-hours lost by the deposition run at a stated loss share."""
    validation.require_non_negative("film_gross_wh", film_gross_wh)
    validation.require_bp("film_loss_bp", film_loss_bp)
    return film_gross_wh * film_loss_bp // validation.FULL_BP


def thin_film_days_to_threshold(
    film_current_units: int, film_threshold_units: int, film_units_per_day: int
) -> int:
    """Days until the deposition run reaches a stated threshold."""
    validation.require_non_negative("film_current_units", film_current_units)
    validation.require_positive_fields(
        film_threshold_units=film_threshold_units,
        film_units_per_day=film_units_per_day,
    )
    if film_current_units >= film_threshold_units:
        return 0
    return validation.ceil_div(film_threshold_units - film_current_units, film_units_per_day)


def thin_film_interval_days(film_units_per_day: int, film_allowable_units: int) -> int:
    """Whole days the deposition run stays inside an allowance."""
    validation.require_positive("film_units_per_day", film_units_per_day)
    validation.require_non_negative("film_allowable_units", film_allowable_units)
    return film_allowable_units // film_units_per_day


def thin_film_cost_per_kw_cents(film_total_cents: int, film_capacity_watts: int) -> int:
    """Scribing cost per kilowatt of substrate area, in cents."""
    validation.require_non_negative("film_total_cents", film_total_cents)
    validation.require_positive("film_capacity_watts", film_capacity_watts)
    return validation.ceil_div(film_total_cents * 1000, film_capacity_watts)


def thin_film_area_capacity_watts(film_area_m2: int, film_watts_per_m2: int) -> int:
    """Watts the substrate area carries at a stated density."""
    validation.require_non_negative_fields(
        film_area_m2=film_area_m2,
        film_watts_per_m2=film_watts_per_m2,
    )
    return film_area_m2 * film_watts_per_m2


def thin_film_share_loss_bp(
    film_affected_units: int, film_total_units: int, film_severity_bp: int
) -> int | None:
    """Yield loss when part of the deposition run fleet is affected."""
    validation.require_non_negative_fields(
        film_affected_units=film_affected_units,
        film_total_units=film_total_units,
    )
    validation.require_bp("film_severity_bp", film_severity_bp)
    if film_affected_units > film_total_units:
        raise errors.InputError("bad_value", "film_affected_units exceeds film_total_units")
    if film_total_units == 0:
        return None
    return film_affected_units * film_severity_bp // film_total_units


def thin_film_gross_required_watts(film_net_watts: int, film_loss_bp: int) -> int:
    """Gross watts the deposition run must produce for a net target."""
    validation.require_non_negative("film_net_watts", film_net_watts)
    validation.require_bp("film_loss_bp", film_loss_bp)
    if film_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "film_loss_bp leaves no net output")
    return validation.ceil_div(
        film_net_watts * validation.FULL_BP, validation.FULL_BP - film_loss_bp
    )


def thin_film_payback_months(film_cost_cents: int, film_monthly_saving_cents: int) -> int:
    """Months for scribing savings to repay the deposition run outlay."""
    validation.require_non_negative("film_cost_cents", film_cost_cents)
    validation.require_positive("film_monthly_saving_cents", film_monthly_saving_cents)
    return validation.ceil_div(film_cost_cents, film_monthly_saving_cents)
