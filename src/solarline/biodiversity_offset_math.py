"""Biodiversity offset arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the habitat parcel;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "biodiversity_offset_area_capacity_watts",
    "biodiversity_offset_cost_per_kw_cents",
    "biodiversity_offset_days_to_threshold",
    "biodiversity_offset_energy_after_loss_wh",
    "biodiversity_offset_gross_required_watts",
    "biodiversity_offset_headroom_watts",
    "biodiversity_offset_interval_days",
    "biodiversity_offset_loss_wh",
    "biodiversity_offset_payback_months",
    "biodiversity_offset_share_loss_bp",
    "biodiversity_offset_units_required",
    "biodiversity_offset_utilisation_bp",
]


def biodiversity_offset_headroom_watts(
    bio_capacity_watts: int, bio_committed_watts: int, bio_reserve_watts: int
) -> int:
    """Spare offset area after commitments and reserve for the habitat parcel."""
    validation.require_non_negative_fields(
        bio_capacity_watts=bio_capacity_watts,
        bio_committed_watts=bio_committed_watts,
        bio_reserve_watts=bio_reserve_watts,
    )
    return bio_capacity_watts - bio_committed_watts - bio_reserve_watts


def biodiversity_offset_utilisation_bp(bio_used_watts: int, bio_capacity_watts: int) -> int | None:
    """Share of offset area in use by the habitat parcel, in basis points."""
    validation.require_non_negative_fields(
        bio_used_watts=bio_used_watts,
        bio_capacity_watts=bio_capacity_watts,
    )
    return validation.ratio_bp(
        "bio_used_watts", bio_used_watts, "bio_capacity_watts", bio_capacity_watts
    )


def biodiversity_offset_units_required(bio_target_watts: int, bio_unit_watts: int) -> int:
    """Whole units of habitat parcel needed to reach a watt target."""
    validation.require_non_negative("bio_target_watts", bio_target_watts)
    validation.require_positive("bio_unit_watts", bio_unit_watts)
    return validation.ceil_div(bio_target_watts, bio_unit_watts)


def biodiversity_offset_energy_after_loss_wh(bio_gross_wh: int, bio_loss_bp: int) -> int:
    """Net watt-hours from the habitat parcel after a stated loss share."""
    validation.require_non_negative("bio_gross_wh", bio_gross_wh)
    validation.require_bp("bio_loss_bp", bio_loss_bp)
    return bio_gross_wh * (validation.FULL_BP - bio_loss_bp) // validation.FULL_BP


def biodiversity_offset_loss_wh(bio_gross_wh: int, bio_loss_bp: int) -> int:
    """Watt-hours lost by the habitat parcel at a stated loss share."""
    validation.require_non_negative("bio_gross_wh", bio_gross_wh)
    validation.require_bp("bio_loss_bp", bio_loss_bp)
    return bio_gross_wh * bio_loss_bp // validation.FULL_BP


def biodiversity_offset_days_to_threshold(
    bio_current_units: int, bio_threshold_units: int, bio_units_per_day: int
) -> int:
    """Days until the habitat parcel reaches a stated threshold."""
    validation.require_non_negative("bio_current_units", bio_current_units)
    validation.require_positive_fields(
        bio_threshold_units=bio_threshold_units,
        bio_units_per_day=bio_units_per_day,
    )
    if bio_current_units >= bio_threshold_units:
        return 0
    return validation.ceil_div(bio_threshold_units - bio_current_units, bio_units_per_day)


def biodiversity_offset_interval_days(bio_units_per_day: int, bio_allowable_units: int) -> int:
    """Whole days the habitat parcel stays inside an allowance."""
    validation.require_positive("bio_units_per_day", bio_units_per_day)
    validation.require_non_negative("bio_allowable_units", bio_allowable_units)
    return bio_allowable_units // bio_units_per_day


def biodiversity_offset_cost_per_kw_cents(bio_total_cents: int, bio_capacity_watts: int) -> int:
    """Habitat management cost per kilowatt of offset area, in cents."""
    validation.require_non_negative("bio_total_cents", bio_total_cents)
    validation.require_positive("bio_capacity_watts", bio_capacity_watts)
    return validation.ceil_div(bio_total_cents * 1000, bio_capacity_watts)


def biodiversity_offset_area_capacity_watts(bio_area_m2: int, bio_watts_per_m2: int) -> int:
    """Watts the offset area carries at a stated density."""
    validation.require_non_negative_fields(
        bio_area_m2=bio_area_m2,
        bio_watts_per_m2=bio_watts_per_m2,
    )
    return bio_area_m2 * bio_watts_per_m2


def biodiversity_offset_share_loss_bp(
    bio_affected_units: int, bio_total_units: int, bio_severity_bp: int
) -> int | None:
    """Yield loss when part of the habitat parcel fleet is affected."""
    validation.require_non_negative_fields(
        bio_affected_units=bio_affected_units,
        bio_total_units=bio_total_units,
    )
    validation.require_bp("bio_severity_bp", bio_severity_bp)
    if bio_affected_units > bio_total_units:
        raise errors.InputError("bad_value", "bio_affected_units exceeds bio_total_units")
    if bio_total_units == 0:
        return None
    return bio_affected_units * bio_severity_bp // bio_total_units


def biodiversity_offset_gross_required_watts(bio_net_watts: int, bio_loss_bp: int) -> int:
    """Gross watts the habitat parcel must produce for a net target."""
    validation.require_non_negative("bio_net_watts", bio_net_watts)
    validation.require_bp("bio_loss_bp", bio_loss_bp)
    if bio_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "bio_loss_bp leaves no net output")
    return validation.ceil_div(bio_net_watts * validation.FULL_BP, validation.FULL_BP - bio_loss_bp)


def biodiversity_offset_payback_months(bio_cost_cents: int, bio_monthly_saving_cents: int) -> int:
    """Months for habitat management savings to repay the habitat parcel outlay."""
    validation.require_non_negative("bio_cost_cents", bio_cost_cents)
    validation.require_positive("bio_monthly_saving_cents", bio_monthly_saving_cents)
    return validation.ceil_div(bio_cost_cents, bio_monthly_saving_cents)
