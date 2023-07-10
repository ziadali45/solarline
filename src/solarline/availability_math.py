"""Fleet availability, monitoring quality and contractual arithmetic.

Ratios are basis points (bp, 10_000 bp is 100%), energy is watt-hours and
money is cents.  A ratio whose denominator is absent returns ``None`` --
unknown -- rather than a fabricated zero or a division failure.
"""

from collections.abc import Sequence

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "alert_precision_bp",
    "capacity_weighted_uptime_bp",
    "contractual_availability_shortfall_bp",
    "data_completeness_bp",
    "downtime_budget_minutes",
    "fault_response_compliance_bp",
    "inverter_availability_excluding_grid_bp",
    "liquidated_damages_cents",
    "lost_yield_from_downtime_wh",
    "mean_time_to_repair_minutes",
    "monitoring_coverage_bp",
    "repeat_fault_rate_bp",
]


def _require_bp(value: int, field: str) -> None:
    """Refuse a basis-point figure outside the zero-to-total band."""
    require_non_negative(field, value)
    if value > 10_000:
        raise InputError("bad_value", f"{field} must not exceed 10000 bp")


def _ratio_bp(numerator: int, denominator: int, numerator_field: str) -> int | None:
    """Form a bp ratio, or report unknown when nothing was observed."""
    require_non_negative(numerator_field, numerator)
    require_non_negative("denominator", denominator)
    if numerator > denominator:
        raise InputError("bad_value", f"{numerator_field} must not exceed its total")
    if denominator == 0:
        return None
    return numerator * 10_000 // denominator


def capacity_weighted_uptime_bp(site_capacity_uptime: Sequence[tuple[int, int]]) -> int:
    """Average site uptime weighted by installed watts, not by site count.

    Each entry pairs a site's capacity in watts with its uptime in bp,
    so a large plant's outage counts for more than a rooftop's.
    """
    if not site_capacity_uptime:
        raise InputError("bad_value", "site_capacity_uptime must not be empty")
    weighted_total = 0
    capacity_total_w = 0
    for capacity_w, uptime_bp in site_capacity_uptime:
        require_positive("capacity_w", capacity_w)
        _require_bp(uptime_bp, "uptime_bp")
        weighted_total += capacity_w * uptime_bp
        capacity_total_w += capacity_w
    return weighted_total // capacity_total_w


def lost_yield_from_downtime_wh(
    capacity_w: int,
    downtime_minutes: int,
    irradiance_factor_bp: int,
) -> int:
    """Price an outage in energy using the sun that was actually available.

    The irradiance factor is the period's mean output as a share of name
    plate, so a night outage correctly loses nothing.
    """
    require_positive("capacity_w", capacity_w)
    require_non_negative("downtime_minutes", downtime_minutes)
    _require_bp(irradiance_factor_bp, "irradiance_factor_bp")
    return capacity_w * downtime_minutes * irradiance_factor_bp // 600_000


def fault_response_compliance_bp(
    responses_within_target: int,
    total_faults: int,
) -> int | None:
    """Share of faults first attended inside the contractual response time.

    With no faults in the period there is nothing to judge, so the
    result is unknown rather than perfect.
    """
    return _ratio_bp(responses_within_target, total_faults, "responses_within_target")


def mean_time_to_repair_minutes(
    total_repair_minutes: int,
    repair_count: int,
) -> int | None:
    """Average repair duration, rounded up to the next whole minute.

    Rounding up keeps a service-level report from flattering the crew;
    no completed repairs means the average is unknown.
    """
    require_non_negative("total_repair_minutes", total_repair_minutes)
    require_non_negative("repair_count", repair_count)
    if repair_count == 0:
        if total_repair_minutes > 0:
            raise InputError(
                "bad_value",
                "total_repair_minutes given without any repairs",
            )
        return None
    return -(-total_repair_minutes // repair_count)


def repeat_fault_rate_bp(repeat_faults: int, total_faults: int) -> int | None:
    """Share of faults that are recurrences of an earlier failure.

    A rising rate points at root causes being patched rather than fixed,
    even when headline availability still looks acceptable.
    """
    return _ratio_bp(repeat_faults, total_faults, "repeat_faults")


def alert_precision_bp(true_alerts: int, total_alerts: int) -> int | None:
    """Share of raised alerts that corresponded to a real fault.

    Low precision trains operators to ignore the alarm stream, so it is
    tracked separately from how many faults were detected at all.
    """
    return _ratio_bp(true_alerts, total_alerts, "true_alerts")


def monitoring_coverage_bp(
    monitored_capacity_w: int,
    total_capacity_w: int,
) -> int | None:
    """Share of installed watts reporting into the monitoring platform.

    Unmonitored capacity cannot raise alerts, so coverage bounds every
    other availability figure the platform produces.
    """
    return _ratio_bp(monitored_capacity_w, total_capacity_w, "monitored_capacity_w")


def data_completeness_bp(
    received_intervals: int,
    expected_intervals: int,
) -> int | None:
    """Share of expected telemetry intervals that actually arrived.

    Gaps are counted against the reporting schedule, not against the
    intervals that happened to be delivered.
    """
    return _ratio_bp(received_intervals, expected_intervals, "received_intervals")


def inverter_availability_excluding_grid_bp(
    total_minutes: int,
    inverter_downtime_minutes: int,
    grid_outage_minutes: int,
) -> int | None:
    """Judge the inverter only over minutes when the grid let it run.

    Grid outage minutes leave the denominator entirely, so a utility
    failure is not charged to the equipment maintainer.
    """
    require_positive("total_minutes", total_minutes)
    require_non_negative("inverter_downtime_minutes", inverter_downtime_minutes)
    require_non_negative("grid_outage_minutes", grid_outage_minutes)
    if inverter_downtime_minutes + grid_outage_minutes > total_minutes:
        raise InputError(
            "bad_value",
            "downtime and grid outage minutes exceed total_minutes",
        )
    judged_minutes = total_minutes - grid_outage_minutes
    if judged_minutes == 0:
        return None
    return (judged_minutes - inverter_downtime_minutes) * 10_000 // judged_minutes


def contractual_availability_shortfall_bp(actual_bp: int, guaranteed_bp: int) -> int:
    """Measure how far delivered availability fell below the guarantee.

    Beating the guarantee yields zero shortfall: the contract pays
    damages on the deficit only, never a bonus for the surplus.
    """
    _require_bp(actual_bp, "actual_bp")
    _require_bp(guaranteed_bp, "guaranteed_bp")
    if actual_bp >= guaranteed_bp:
        return 0
    return guaranteed_bp - actual_bp


def liquidated_damages_cents(
    shortfall_bp: int,
    rate_cents_per_bp: int,
    cap_cents: int,
) -> int:
    """Price an availability shortfall at the contractual per-bp rate.

    The cap is an explicit contract term applied after the rate, so the
    payable amount stops growing once the ceiling is reached.
    """
    _require_bp(shortfall_bp, "shortfall_bp")
    require_non_negative("rate_cents_per_bp", rate_cents_per_bp)
    require_non_negative("cap_cents", cap_cents)
    damages_cents = shortfall_bp * rate_cents_per_bp
    if damages_cents > cap_cents:
        return cap_cents
    return damages_cents


def downtime_budget_minutes(period_minutes: int, guaranteed_bp: int) -> int:
    """Convert an availability guarantee into allowable downtime minutes.

    This is the error budget a maintenance team can spend in the period
    before contractual damages begin to accrue.
    """
    require_positive("period_minutes", period_minutes)
    _require_bp(guaranteed_bp, "guaranteed_bp")
    return period_minutes * (10_000 - guaranteed_bp) // 10_000
