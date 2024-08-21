"""Resilience arithmetic for backup duration and critical-load autonomy.

Power is watts (W), energy is watt-hours (Wh), fuel is millilitres (ml), durations are whole
minutes unless named otherwise and ratios are integer basis points (bp, where ``FULL_BP`` is
100%). All arithmetic is exact integer arithmetic; where a division cannot be exact the rounding
direction is stated in the function docstring. A duration or ratio whose denominator is absent
returns ``None`` -- unknown or unbounded -- rather than a fabricated zero, while a positive
numerator against an absent denominator is refused where the domain makes it a contradiction.
Shortfalls and energy balances stay signed: running out early is a real outcome. Basic battery
figures live elsewhere; this module covers what a site can keep running, for how long, and what
it still lacks.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "autonomy_days",
    "autonomy_shortfall_minutes",
    "backup_duration_minutes",
    "critical_load_w",
    "expected_unserved_wh",
    "fuel_required_ml",
    "fuel_runtime_minutes",
    "load_shed_wh",
    "outage_coverage_bp",
    "priority_load_w",
    "recharge_needed_wh",
    "required_backup_wh",
    "resilience_score_bp",
    "solar_extended_autonomy_minutes",
]


def critical_load_w(total_load_w: int, critical_share_bp: int) -> int:
    """Load that must stay powered through an outage, in watts.

    The critical share of total load floors, so backup is sized against whole watts that are
    genuinely critical.
    """
    validation.require_non_negative("total_load_w", total_load_w)
    validation.require_bp("critical_share_bp", critical_share_bp)
    return total_load_w * critical_share_bp // validation.FULL_BP


def backup_duration_minutes(available_wh: int, critical_load_w_value: int) -> int | None:
    """Whole minutes stored energy carries the critical load.

    Floors, because a part minute at the end is a minute the load is not fully carried. No
    critical load has no finite duration to report, so the answer is unknown rather than
    infinite.
    """
    validation.require_non_negative("available_wh", available_wh)
    validation.require_non_negative("critical_load_w", critical_load_w_value)
    if critical_load_w_value == 0:
        return None
    return available_wh * 60 // critical_load_w_value


def required_backup_wh(critical_load_w_value: int, target_minutes: int, reserve_bp: int) -> int:
    """Stored energy needed to carry critical load for a target time.

    A reserve share is added on top of the bare requirement and the result rounds up: sizing
    backup down would plan to run out before the target the reserve was meant to protect.
    """
    validation.require_non_negative("critical_load_w", critical_load_w_value)
    validation.require_non_negative("target_minutes", target_minutes)
    validation.require_bp("reserve_bp", reserve_bp)
    numerator = critical_load_w_value * target_minutes * (validation.FULL_BP + reserve_bp)
    return validation.ceil_div(numerator, 60 * validation.FULL_BP)


def autonomy_shortfall_minutes(target_minutes: int, backup_minutes: int) -> int:
    """Minutes by which backup falls short of the autonomy target.

    Signed: negative means backup exceeds the target with minutes to spare, which is exactly the
    margin a resilience plan trades against cost.
    """
    validation.require_non_negative("target_minutes", target_minutes)
    validation.require_non_negative("backup_minutes", backup_minutes)
    return target_minutes - backup_minutes


def solar_extended_autonomy_minutes(
    available_wh: int,
    critical_load_w_value: int,
    solar_input_w: int,
) -> int | None:
    """Backup minutes when solar input offsets part of the load.

    Only the net drain on storage counts, flooring to whole minutes. Solar input at or above the
    critical load drains nothing, so autonomy is unbounded and reported unknown rather than as a
    fabricated large number.
    """
    validation.require_non_negative("available_wh", available_wh)
    validation.require_non_negative("critical_load_w", critical_load_w_value)
    validation.require_non_negative("solar_input_w", solar_input_w)
    net_drain_w = critical_load_w_value - solar_input_w
    if net_drain_w <= 0:
        return None
    return available_wh * 60 // net_drain_w


def load_shed_wh(load_w: int, shed_bp: int, duration_minutes: int) -> int:
    """Energy avoided by shedding a share of load for a duration.

    Shedding is valued over the whole window before one flooring division, so short sheds still
    register their saved energy.
    """
    validation.require_non_negative("load_w", load_w)
    validation.require_bp("shed_bp", shed_bp)
    validation.require_non_negative("duration_minutes", duration_minutes)
    return load_w * shed_bp * duration_minutes // (validation.FULL_BP * 60)


def priority_load_w(
    essential_w: int,
    important_w: int,
    discretionary_w: int,
    served_tiers: int,
) -> int:
    """Load served when only the first stated priority tiers run.

    Tier one is essential, tier two important, tier three discretionary; serving zero tiers
    serves nothing. A tier count outside that ladder is refused, not clamped to it.
    """
    validation.require_non_negative("essential_w", essential_w)
    validation.require_non_negative("important_w", important_w)
    validation.require_non_negative("discretionary_w", discretionary_w)
    validation.require_range("served_tiers", served_tiers, 0, 3)
    tiers_w = (essential_w, important_w, discretionary_w)
    return sum(tiers_w[:served_tiers])


def fuel_required_ml(load_w: int, consumption_ml_per_kwh: int, duration_minutes: int) -> int:
    """Generator fuel to carry a load for a duration, in millilitres.

    Consumption is stated per kilowatt-hour generated. The result rounds up: planning fuel down
    plans to stop before the duration ends.
    """
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("consumption_ml_per_kwh", consumption_ml_per_kwh)
    validation.require_non_negative("duration_minutes", duration_minutes)
    return validation.ceil_div(load_w * consumption_ml_per_kwh * duration_minutes, 60_000)


def fuel_runtime_minutes(fuel_ml: int, load_w: int, consumption_ml_per_kwh: int) -> int | None:
    """Whole minutes a fuel store carries a generator load.

    Floors to minutes fully carried. No fuel runs no minutes; fuel with no load or no
    consumption has no finite runtime, so the answer is unknown.
    """
    validation.require_non_negative("fuel_ml", fuel_ml)
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("consumption_ml_per_kwh", consumption_ml_per_kwh)
    if fuel_ml == 0:
        return 0
    if load_w == 0 or consumption_ml_per_kwh == 0:
        return None
    return fuel_ml * 60_000 // (load_w * consumption_ml_per_kwh)


def outage_coverage_bp(backup_minutes: int, outage_minutes: int) -> int | None:
    """Backup duration as a share of an outage, in bp, uncapped.

    Covering an outage twice over passes ``FULL_BP`` and is reported as such. No outage and no
    backup is unknown; backup claimed against no outage at all is refused.
    """
    validation.require_non_negative("backup_minutes", backup_minutes)
    validation.require_non_negative("outage_minutes", outage_minutes)
    if outage_minutes == 0:
        if backup_minutes > 0:
            raise InputError("bad_value", "backup_minutes given without an outage")
        return None
    return backup_minutes * validation.FULL_BP // outage_minutes


def expected_unserved_wh(
    critical_load_w_value: int,
    outage_minutes: int,
    outage_probability_bp: int,
) -> int:
    """Expected critical energy lost to an outage of stated chance.

    The load, window and probability combine before one flooring division, so a rare short
    outage still carries its expected loss instead of truncating to nothing early.
    """
    validation.require_non_negative("critical_load_w", critical_load_w_value)
    validation.require_non_negative("outage_minutes", outage_minutes)
    validation.require_bp("outage_probability_bp", outage_probability_bp)
    numerator = critical_load_w_value * outage_minutes * outage_probability_bp
    return numerator // (60 * validation.FULL_BP)


def resilience_score_bp(backup_minutes: int, target_minutes: int, critical_covered_bp: int) -> int:
    """Weighted resilience score from duration and critical cover.

    Stated model: meeting the autonomy target contributes 70% of the score and the share of
    critical load covered contributes 30%. Duration past the target earns no more, so that
    component caps at ``FULL_BP`` by the model's own definition.
    """
    validation.require_non_negative("backup_minutes", backup_minutes)
    validation.require_positive("target_minutes", target_minutes)
    validation.require_bp("critical_covered_bp", critical_covered_bp)
    duration_bp = min(validation.FULL_BP, backup_minutes * validation.FULL_BP // target_minutes)
    return (duration_bp * 7_000 + critical_covered_bp * 3_000) // validation.FULL_BP


def recharge_needed_wh(consumed_wh: int, recharge_efficiency_bp: int) -> int | None:
    """Energy that must be generated to replace what backup consumed.

    Charging losses mean more must go in than came out, and the result rounds up so the store is
    genuinely refilled. Nothing consumed needs nothing; consumption with zero recharge
    efficiency can never be replaced, so unknown.
    """
    validation.require_non_negative("consumed_wh", consumed_wh)
    validation.require_bp("recharge_efficiency_bp", recharge_efficiency_bp)
    if consumed_wh == 0:
        return 0
    if recharge_efficiency_bp == 0:
        return None
    return validation.ceil_div(consumed_wh * validation.FULL_BP, recharge_efficiency_bp)


def autonomy_days(available_wh: int, daily_critical_wh: int, daily_solar_wh: int) -> int | None:
    """Whole days stored energy lasts against net daily drain.

    Daily solar generation offsets daily critical use; only the net drain draws storage down,
    flooring to whole days. Solar at or above daily critical use drains nothing, so autonomy is
    unbounded and reported unknown.
    """
    validation.require_non_negative("available_wh", available_wh)
    validation.require_non_negative("daily_critical_wh", daily_critical_wh)
    validation.require_non_negative("daily_solar_wh", daily_solar_wh)
    net_daily_wh = daily_critical_wh - daily_solar_wh
    if net_daily_wh <= 0:
        return None
    return available_wh // net_daily_wh
