"""Soiling accumulation and cleaning-economics arithmetic for PV arrays.

Losses and recoveries are basis points (bp, 10_000 bp is 100%), energy is
watt-hours, money is cents and water is whole litres.  Every model below
is stated in its docstring; nothing is silently clamped to fit a range.
"""

from math import isqrt

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "bird_fouling_hotspot_loss_bp",
    "cleaning_cost_per_panel_cents",
    "cleaning_frequency_per_year",
    "cleaning_recovery_wh",
    "cleaning_water_litres",
    "crew_cleaning_productivity_panels_per_day",
    "net_cleaning_benefit_cents",
    "optimal_cleaning_interval_days",
    "pollen_season_loss_bp",
    "rain_wash_recovery_bp",
    "residual_soiling_after_cleaning_bp",
    "soiling_loss_bp",
]


def _ceil_div(numerator: int, denominator: int) -> int:
    """Return the smallest integer not below the exact quotient."""
    return -(-numerator // denominator)


def _require_bp(value: int, field: str, maximum: int = 10_000) -> None:
    """Refuse a basis-point figure outside its stated admissible band."""
    require_non_negative(field, value)
    if value > maximum:
        raise InputError("bad_value", f"{field} must not exceed {maximum} bp")


def soiling_loss_bp(days_since_cleaning: int, dust_rate_bp_per_day: int) -> int:
    """Accumulate dust loss linearly from the last effective cleaning.

    The linear model is only meaningful while the accumulated loss stays
    below total output, so a product beyond 10_000 bp is refused.
    """
    require_non_negative("days_since_cleaning", days_since_cleaning)
    _require_bp(dust_rate_bp_per_day, "dust_rate_bp_per_day", maximum=1_000)
    loss_bp = days_since_cleaning * dust_rate_bp_per_day
    if loss_bp > 10_000:
        raise InputError("bad_value", "accumulated soiling loss exceeds 10000 bp")
    return loss_bp


def cleaning_recovery_wh(
    expected_yield_wh: int,
    soiling_loss_bp_value: int,
    recovery_bp: int,
) -> int:
    """Recover the share of soiled-away energy a cleaning pass restores.

    Only the recovered fraction of the loss is credited; the remainder is
    the residual film a single pass leaves behind.
    """
    require_non_negative("expected_yield_wh", expected_yield_wh)
    _require_bp(soiling_loss_bp_value, "soiling_loss_bp_value")
    _require_bp(recovery_bp, "recovery_bp")
    return expected_yield_wh * soiling_loss_bp_value * recovery_bp // 100_000_000


def cleaning_cost_per_panel_cents(total_cost_cents: int, panel_count: int) -> int:
    """Spread a cleaning invoice across panels, rounding the share up.

    Ceiling division keeps the per-panel figure from understating the
    invoice when it does not divide evenly.
    """
    require_non_negative("total_cost_cents", total_cost_cents)
    require_positive("panel_count", panel_count)
    return _ceil_div(total_cost_cents, panel_count)


def optimal_cleaning_interval_days(
    daily_yield_value_cents: int,
    dust_rate_bp_per_day: int,
    cleaning_cost_cents: int,
) -> int:
    """Balance average soiling loss against amortised cleaning cost.

    With linear dust build-up the mean daily loss over an interval of T
    days is value * rate * T / 20_000 and cleaning costs cost / T per
    day; equating the two gives T as the integer square root below.
    """
    require_positive("daily_yield_value_cents", daily_yield_value_cents)
    _require_bp(dust_rate_bp_per_day, "dust_rate_bp_per_day", maximum=1_000)
    require_positive("dust_rate_bp_per_day", dust_rate_bp_per_day)
    require_positive("cleaning_cost_cents", cleaning_cost_cents)
    interval_days = isqrt(
        2 * cleaning_cost_cents * 10_000 // (daily_yield_value_cents * dust_rate_bp_per_day)
    )
    if interval_days == 0:
        raise InputError(
            "bad_value",
            "cleaning economics imply an interval below one day",
        )
    return interval_days


def rain_wash_recovery_bp(rainfall_mm_x10: int, current_soiling_loss_bp: int) -> int:
    """Credit rainfall with a saturating share of the current dust loss.

    Recovery follows loss * rain / (rain + 5 mm): light rain removes a
    little, and each further millimetre matters less than the one before.
    The result is basis points of output regained, not a fraction.
    """
    require_non_negative("rainfall_mm_x10", rainfall_mm_x10)
    _require_bp(current_soiling_loss_bp, "current_soiling_loss_bp")
    if rainfall_mm_x10 > 2_000:
        raise InputError("bad_value", "rainfall_mm_x10 must not exceed 2000")
    return current_soiling_loss_bp * rainfall_mm_x10 // (rainfall_mm_x10 + 50)


def pollen_season_loss_bp(base_loss_bp: int, pollen_factor_bp: int) -> int:
    """Inflate ordinary dust loss by a seasonal pollen multiplier.

    The factor is an uplift on top of the base loss, so 5_000 bp means
    half again as much loss during the pollen peak.
    """
    _require_bp(base_loss_bp, "base_loss_bp")
    _require_bp(pollen_factor_bp, "pollen_factor_bp", maximum=20_000)
    loss_bp = base_loss_bp * (10_000 + pollen_factor_bp) // 10_000
    if loss_bp > 10_000:
        raise InputError("bad_value", "pollen-adjusted loss exceeds 10000 bp")
    return loss_bp


def bird_fouling_hotspot_loss_bp(
    affected_panels: int,
    total_panels: int,
    hotspot_derate_bp: int,
) -> int:
    """Weight localised fouling by the share of panels it shades.

    A fouled panel drags its string down by the stated derate; spreading
    that over the whole array gives the fleet-level loss.
    """
    require_non_negative("affected_panels", affected_panels)
    require_positive("total_panels", total_panels)
    _require_bp(hotspot_derate_bp, "hotspot_derate_bp")
    if affected_panels > total_panels:
        raise InputError("bad_value", "affected_panels must not exceed total_panels")
    return affected_panels * hotspot_derate_bp // total_panels


def cleaning_water_litres(panel_count: int, litres_per_panel_x10: int) -> int:
    """Total wash water for an array, rounded up to whole litres.

    Per-panel usage arrives in tenths of a litre so low-water methods
    stay exact; the total rounds up because part-litres are still drawn.
    """
    require_positive("panel_count", panel_count)
    require_positive("litres_per_panel_x10", litres_per_panel_x10)
    if litres_per_panel_x10 > 1_000:
        raise InputError("bad_value", "litres_per_panel_x10 must not exceed 1000")
    return _ceil_div(panel_count * litres_per_panel_x10, 10)


def crew_cleaning_productivity_panels_per_day(
    crew_size: int,
    panels_per_person_hour_x10: int,
    shift_hours: int,
) -> int:
    """Scale a per-person cleaning rate to a full crew shift.

    The hourly rate is in tenths of a panel to keep slow, careful work
    on fragile modules representable without fractions.
    """
    require_positive("crew_size", crew_size)
    require_positive("panels_per_person_hour_x10", panels_per_person_hour_x10)
    require_positive("shift_hours", shift_hours)
    if shift_hours > 24:
        raise InputError("bad_value", "shift_hours must not exceed 24")
    return crew_size * panels_per_person_hour_x10 * shift_hours // 10


def net_cleaning_benefit_cents(
    recovered_energy_wh: int,
    energy_price_cents_per_kwh: int,
    cleaning_cost_cents: int,
) -> int:
    """Value recovered energy at the export price, net of cleaning cost.

    A negative result is a genuine finding: the wash cost more than the
    energy it bought back at the stated price.
    """
    require_non_negative("recovered_energy_wh", recovered_energy_wh)
    require_non_negative("energy_price_cents_per_kwh", energy_price_cents_per_kwh)
    require_non_negative("cleaning_cost_cents", cleaning_cost_cents)
    return recovered_energy_wh * energy_price_cents_per_kwh // 1_000 - cleaning_cost_cents


def cleaning_frequency_per_year(interval_days: int) -> int:
    """Convert a cleaning cadence into visits per calendar year.

    A partial final interval still needs its visit, hence ceiling
    division over the 365-day year.
    """
    require_positive("interval_days", interval_days)
    if interval_days > 365:
        raise InputError("bad_value", "interval_days must not exceed 365")
    return _ceil_div(365, interval_days)


def residual_soiling_after_cleaning_bp(loss_bp: int, recovery_bp: int) -> int:
    """Leave behind the share of dust a cleaning pass fails to remove.

    This residual becomes the starting point for the next accumulation
    period instead of assuming a perfectly clean module.
    """
    _require_bp(loss_bp, "loss_bp")
    _require_bp(recovery_bp, "recovery_bp")
    return loss_bp * (10_000 - recovery_bp) // 10_000
