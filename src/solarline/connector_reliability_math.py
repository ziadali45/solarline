"""Connector reliability arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the connector pair;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "connector_reliability_area_capacity_watts",
    "connector_reliability_cost_per_kw_cents",
    "connector_reliability_days_to_threshold",
    "connector_reliability_energy_after_loss_wh",
    "connector_reliability_gross_required_watts",
    "connector_reliability_headroom_watts",
    "connector_reliability_interval_days",
    "connector_reliability_loss_wh",
    "connector_reliability_payback_months",
    "connector_reliability_share_loss_bp",
    "connector_reliability_units_required",
    "connector_reliability_utilisation_bp",
]


def connector_reliability_headroom_watts(
    connector_capacity_watts: int, connector_committed_watts: int, connector_reserve_watts: int
) -> int:
    """Spare mated pairs after commitments and reserve for the connector pair."""
    validation.require_non_negative_fields(
        connector_capacity_watts=connector_capacity_watts,
        connector_committed_watts=connector_committed_watts,
        connector_reserve_watts=connector_reserve_watts,
    )
    return connector_capacity_watts - connector_committed_watts - connector_reserve_watts


def connector_reliability_utilisation_bp(
    connector_used_watts: int, connector_capacity_watts: int
) -> int | None:
    """Share of mated pairs in use by the connector pair, in basis points."""
    validation.require_non_negative_fields(
        connector_used_watts=connector_used_watts,
        connector_capacity_watts=connector_capacity_watts,
    )
    return validation.ratio_bp(
        "connector_used_watts",
        connector_used_watts,
        "connector_capacity_watts",
        connector_capacity_watts,
    )


def connector_reliability_units_required(
    connector_target_watts: int, connector_unit_watts: int
) -> int:
    """Whole units of connector pair needed to reach a watt target."""
    validation.require_non_negative("connector_target_watts", connector_target_watts)
    validation.require_positive("connector_unit_watts", connector_unit_watts)
    return validation.ceil_div(connector_target_watts, connector_unit_watts)


def connector_reliability_energy_after_loss_wh(
    connector_gross_wh: int, connector_loss_bp: int
) -> int:
    """Net watt-hours from the connector pair after a stated loss share."""
    validation.require_non_negative("connector_gross_wh", connector_gross_wh)
    validation.require_bp("connector_loss_bp", connector_loss_bp)
    return connector_gross_wh * (validation.FULL_BP - connector_loss_bp) // validation.FULL_BP


def connector_reliability_loss_wh(connector_gross_wh: int, connector_loss_bp: int) -> int:
    """Watt-hours lost by the connector pair at a stated loss share."""
    validation.require_non_negative("connector_gross_wh", connector_gross_wh)
    validation.require_bp("connector_loss_bp", connector_loss_bp)
    return connector_gross_wh * connector_loss_bp // validation.FULL_BP


def connector_reliability_days_to_threshold(
    connector_current_units: int, connector_threshold_units: int, connector_units_per_day: int
) -> int:
    """Days until the connector pair reaches a stated threshold."""
    validation.require_non_negative("connector_current_units", connector_current_units)
    validation.require_positive_fields(
        connector_threshold_units=connector_threshold_units,
        connector_units_per_day=connector_units_per_day,
    )
    if connector_current_units >= connector_threshold_units:
        return 0
    return validation.ceil_div(
        connector_threshold_units - connector_current_units, connector_units_per_day
    )


def connector_reliability_interval_days(
    connector_units_per_day: int, connector_allowable_units: int
) -> int:
    """Whole days the connector pair stays inside an allowance."""
    validation.require_positive("connector_units_per_day", connector_units_per_day)
    validation.require_non_negative("connector_allowable_units", connector_allowable_units)
    return connector_allowable_units // connector_units_per_day


def connector_reliability_cost_per_kw_cents(
    connector_total_cents: int, connector_capacity_watts: int
) -> int:
    """Connector replacement cost per kilowatt of mated pairs, in cents."""
    validation.require_non_negative("connector_total_cents", connector_total_cents)
    validation.require_positive("connector_capacity_watts", connector_capacity_watts)
    return validation.ceil_div(connector_total_cents * 1000, connector_capacity_watts)


def connector_reliability_area_capacity_watts(
    connector_area_m2: int, connector_watts_per_m2: int
) -> int:
    """Watts the mated pairs carries at a stated density."""
    validation.require_non_negative_fields(
        connector_area_m2=connector_area_m2,
        connector_watts_per_m2=connector_watts_per_m2,
    )
    return connector_area_m2 * connector_watts_per_m2


def connector_reliability_share_loss_bp(
    connector_affected_units: int, connector_total_units: int, connector_severity_bp: int
) -> int | None:
    """Yield loss when part of the connector pair fleet is affected."""
    validation.require_non_negative_fields(
        connector_affected_units=connector_affected_units,
        connector_total_units=connector_total_units,
    )
    validation.require_bp("connector_severity_bp", connector_severity_bp)
    if connector_affected_units > connector_total_units:
        raise errors.InputError(
            "bad_value", "connector_affected_units exceeds connector_total_units"
        )
    if connector_total_units == 0:
        return None
    return connector_affected_units * connector_severity_bp // connector_total_units


def connector_reliability_gross_required_watts(
    connector_net_watts: int, connector_loss_bp: int
) -> int:
    """Gross watts the connector pair must produce for a net target."""
    validation.require_non_negative("connector_net_watts", connector_net_watts)
    validation.require_bp("connector_loss_bp", connector_loss_bp)
    if connector_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "connector_loss_bp leaves no net output")
    return validation.ceil_div(
        connector_net_watts * validation.FULL_BP, validation.FULL_BP - connector_loss_bp
    )


def connector_reliability_payback_months(
    connector_cost_cents: int, connector_monthly_saving_cents: int
) -> int:
    """Months for connector replacement savings to repay the connector pair outlay."""
    validation.require_non_negative("connector_cost_cents", connector_cost_cents)
    validation.require_positive("connector_monthly_saving_cents", connector_monthly_saving_cents)
    return validation.ceil_div(connector_cost_cents, connector_monthly_saving_cents)
