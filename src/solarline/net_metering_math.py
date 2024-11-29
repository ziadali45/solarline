"""Net metering arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the metered site;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "net_metering_area_capacity_watts",
    "net_metering_cost_per_kw_cents",
    "net_metering_days_to_threshold",
    "net_metering_energy_after_loss_wh",
    "net_metering_gross_required_watts",
    "net_metering_headroom_watts",
    "net_metering_interval_days",
    "net_metering_loss_wh",
    "net_metering_payback_months",
    "net_metering_share_loss_bp",
    "net_metering_units_required",
    "net_metering_utilisation_bp",
]


def net_metering_headroom_watts(
    netmeter_capacity_watts: int, netmeter_committed_watts: int, netmeter_reserve_watts: int
) -> int:
    """Spare export allowance after commitments and reserve for the metered site."""
    validation.require_non_negative_fields(
        netmeter_capacity_watts=netmeter_capacity_watts,
        netmeter_committed_watts=netmeter_committed_watts,
        netmeter_reserve_watts=netmeter_reserve_watts,
    )
    return netmeter_capacity_watts - netmeter_committed_watts - netmeter_reserve_watts


def net_metering_utilisation_bp(
    netmeter_used_watts: int, netmeter_capacity_watts: int
) -> int | None:
    """Share of export allowance in use by the metered site, in basis points."""
    validation.require_non_negative_fields(
        netmeter_used_watts=netmeter_used_watts,
        netmeter_capacity_watts=netmeter_capacity_watts,
    )
    return validation.ratio_bp(
        "netmeter_used_watts",
        netmeter_used_watts,
        "netmeter_capacity_watts",
        netmeter_capacity_watts,
    )


def net_metering_units_required(netmeter_target_watts: int, netmeter_unit_watts: int) -> int:
    """Whole units of metered site needed to reach a watt target."""
    validation.require_non_negative("netmeter_target_watts", netmeter_target_watts)
    validation.require_positive("netmeter_unit_watts", netmeter_unit_watts)
    return validation.ceil_div(netmeter_target_watts, netmeter_unit_watts)


def net_metering_energy_after_loss_wh(netmeter_gross_wh: int, netmeter_loss_bp: int) -> int:
    """Net watt-hours from the metered site after a stated loss share."""
    validation.require_non_negative("netmeter_gross_wh", netmeter_gross_wh)
    validation.require_bp("netmeter_loss_bp", netmeter_loss_bp)
    return netmeter_gross_wh * (validation.FULL_BP - netmeter_loss_bp) // validation.FULL_BP


def net_metering_loss_wh(netmeter_gross_wh: int, netmeter_loss_bp: int) -> int:
    """Watt-hours lost by the metered site at a stated loss share."""
    validation.require_non_negative("netmeter_gross_wh", netmeter_gross_wh)
    validation.require_bp("netmeter_loss_bp", netmeter_loss_bp)
    return netmeter_gross_wh * netmeter_loss_bp // validation.FULL_BP


def net_metering_days_to_threshold(
    netmeter_current_units: int, netmeter_threshold_units: int, netmeter_units_per_day: int
) -> int:
    """Days until the metered site reaches a stated threshold."""
    validation.require_non_negative("netmeter_current_units", netmeter_current_units)
    validation.require_positive_fields(
        netmeter_threshold_units=netmeter_threshold_units,
        netmeter_units_per_day=netmeter_units_per_day,
    )
    if netmeter_current_units >= netmeter_threshold_units:
        return 0
    return validation.ceil_div(
        netmeter_threshold_units - netmeter_current_units, netmeter_units_per_day
    )


def net_metering_interval_days(netmeter_units_per_day: int, netmeter_allowable_units: int) -> int:
    """Whole days the metered site stays inside an allowance."""
    validation.require_positive("netmeter_units_per_day", netmeter_units_per_day)
    validation.require_non_negative("netmeter_allowable_units", netmeter_allowable_units)
    return netmeter_allowable_units // netmeter_units_per_day


def net_metering_cost_per_kw_cents(netmeter_total_cents: int, netmeter_capacity_watts: int) -> int:
    """Meter reading cost per kilowatt of export allowance, in cents."""
    validation.require_non_negative("netmeter_total_cents", netmeter_total_cents)
    validation.require_positive("netmeter_capacity_watts", netmeter_capacity_watts)
    return validation.ceil_div(netmeter_total_cents * 1000, netmeter_capacity_watts)


def net_metering_area_capacity_watts(netmeter_area_m2: int, netmeter_watts_per_m2: int) -> int:
    """Watts the export allowance carries at a stated density."""
    validation.require_non_negative_fields(
        netmeter_area_m2=netmeter_area_m2,
        netmeter_watts_per_m2=netmeter_watts_per_m2,
    )
    return netmeter_area_m2 * netmeter_watts_per_m2


def net_metering_share_loss_bp(
    netmeter_affected_units: int, netmeter_total_units: int, netmeter_severity_bp: int
) -> int | None:
    """Yield loss when part of the metered site fleet is affected."""
    validation.require_non_negative_fields(
        netmeter_affected_units=netmeter_affected_units,
        netmeter_total_units=netmeter_total_units,
    )
    validation.require_bp("netmeter_severity_bp", netmeter_severity_bp)
    if netmeter_affected_units > netmeter_total_units:
        raise errors.InputError("bad_value", "netmeter_affected_units exceeds netmeter_total_units")
    if netmeter_total_units == 0:
        return None
    return netmeter_affected_units * netmeter_severity_bp // netmeter_total_units


def net_metering_gross_required_watts(netmeter_net_watts: int, netmeter_loss_bp: int) -> int:
    """Gross watts the metered site must produce for a net target."""
    validation.require_non_negative("netmeter_net_watts", netmeter_net_watts)
    validation.require_bp("netmeter_loss_bp", netmeter_loss_bp)
    if netmeter_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "netmeter_loss_bp leaves no net output")
    return validation.ceil_div(
        netmeter_net_watts * validation.FULL_BP, validation.FULL_BP - netmeter_loss_bp
    )


def net_metering_payback_months(
    netmeter_cost_cents: int, netmeter_monthly_saving_cents: int
) -> int:
    """Months for meter reading savings to repay the metered site outlay."""
    validation.require_non_negative("netmeter_cost_cents", netmeter_cost_cents)
    validation.require_positive("netmeter_monthly_saving_cents", netmeter_monthly_saving_cents)
    return validation.ceil_div(netmeter_cost_cents, netmeter_monthly_saving_cents)
