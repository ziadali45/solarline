"""Panel-cleaning arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), energy is watt-hours (Wh) where named, water
is millilitres and durations are whole days or minutes as named.
Models are stated per function; unknown denominators return None.
"""

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "break_even_days",
    "cleaning_roi_bp",
    "cleaning_window_minutes",
    "cost_per_mw_cents",
    "crew_productivity_panels_per_hour",
    "detergent_dosing_ml",
    "optimal_interval_days",
    "panel_count_per_day",
    "rain_reset_soiling_bp",
    "soiling_recovery_bp",
    "water_per_panel_ml",
    "yield_gain_value_cents",
]


def soiling_recovery_bp(soiling_before_bp: int, soiling_after_bp: int) -> int | None:
    """Share of the soiling loss a clean actually removed, in bp.

    Measured against the loss present before cleaning, so removing
    half a heavy loss scores the same as half a light one.  A clean
    that leaves panels dirtier scores negative.  No soiling to
    remove leaves recovery unknown.
    """
    validation.require_bp("soiling_before_bp", soiling_before_bp)
    validation.require_bp("soiling_after_bp", soiling_after_bp)
    if soiling_before_bp == 0:
        return None
    return (soiling_before_bp - soiling_after_bp) * 10_000 // soiling_before_bp


def cleaning_roi_bp(gain_cents: int, cost_cents: int) -> int | None:
    """Net return on a clean as a share of its cost, in bp.

    Gain is the value of recovered yield; subtracting cost before
    dividing means a clean that only just pays for itself scores
    zero, and one that loses money scores negative.  A free clean
    with no gain is unknown; gain from no spend is refused.
    """
    validation.require_non_negative("gain_cents", gain_cents)
    validation.require_non_negative("cost_cents", cost_cents)
    if cost_cents == 0:
        if gain_cents > 0:
            raise InputError("bad_value", "gain_cents given without cleaning cost")
        return None
    return (gain_cents - cost_cents) * 10_000 // cost_cents


def water_per_panel_ml(total_water_ml: int, panel_count: int) -> int | None:
    """Water budgeted per panel for a cleaning run, in millilitres.

    The budget rounds up so the last panel is not short of water.
    Water drawn with no panels cleaned is refused as a recording
    error; neither water nor panels is unknown.
    """
    validation.require_non_negative("total_water_ml", total_water_ml)
    validation.require_non_negative("panel_count", panel_count)
    if panel_count == 0:
        if total_water_ml > 0:
            raise InputError("bad_value", "total_water_ml given without panels")
        return None
    return validation.ceil_div(total_water_ml, panel_count)


def crew_productivity_panels_per_hour(
    panels_cleaned: int, crew_size: int, minutes_worked: int
) -> int:
    """Panels cleaned per crew member per hour.

    Normalising by both crew size and elapsed time lets a short
    shift with a large crew compare fairly against a long shift
    with a small one.  Truncates to whole panels.
    """
    validation.require_non_negative("panels_cleaned", panels_cleaned)
    validation.require_positive("crew_size", crew_size)
    validation.require_positive("minutes_worked", minutes_worked)
    return panels_cleaned * 60 // (crew_size * minutes_worked)


def optimal_interval_days(dust_rate_bp_per_day: int, max_soiling_bp: int) -> int:
    """Days between cleans before soiling reaches the tolerated cap.

    Soiling accumulates at the dust rate, so the interval is the
    cap divided by that rate, rounded up to the day the cap is
    reached.  A zero cap means cleaning cannot wait at all.
    """
    validation.require_positive("dust_rate_bp_per_day", dust_rate_bp_per_day)
    validation.require_bp("max_soiling_bp", max_soiling_bp)
    return validation.ceil_div(max_soiling_bp, dust_rate_bp_per_day)


def cost_per_mw_cents(total_cost_cents: int, capacity_kw: int) -> int:
    """Cleaning cost normalised to one megawatt of installed capacity.

    Sites of different sizes compare on this figure rather than on
    raw spend.  Capacity is given in kilowatts, so the cost is
    scaled by the thousand kilowatts in a megawatt before dividing.
    """
    validation.require_non_negative("total_cost_cents", total_cost_cents)
    validation.require_positive("capacity_kw", capacity_kw)
    return total_cost_cents * 1000 // capacity_kw


def rain_reset_soiling_bp(soiling_bp: int, rain_mm: int, reset_bp_per_mm: int) -> int:
    """Soiling left after rain has washed the array, in bp.

    Each millimetre of rain removes a stated share of soiling.
    Rain cannot clean below zero soiling, so heavy rain floors at
    a clean array; that floor is physical, not a hidden clamp.
    """
    validation.require_bp("soiling_bp", soiling_bp)
    validation.require_non_negative("rain_mm", rain_mm)
    validation.require_bp("reset_bp_per_mm", reset_bp_per_mm)
    return max(0, soiling_bp - rain_mm * reset_bp_per_mm)


def cleaning_window_minutes(
    daylight_minutes: int,
    morning_exclusion_minutes: int,
    evening_exclusion_minutes: int,
) -> int:
    """Usable cleaning minutes inside the daylight period.

    Low-sun periods at both ends of the day are excluded because
    glare and dew make cleaning ineffective then.  The result is
    signed: exclusions longer than the day mean no window exists,
    and the shortfall size tells planners by how much.
    """
    validation.require_non_negative("daylight_minutes", daylight_minutes)
    validation.require_non_negative("morning_exclusion_minutes", morning_exclusion_minutes)
    validation.require_non_negative("evening_exclusion_minutes", evening_exclusion_minutes)
    return daylight_minutes - morning_exclusion_minutes - evening_exclusion_minutes


def detergent_dosing_ml(water_litres: int, dose_bp: int) -> int:
    """Detergent to mix into a tank of cleaning water, in millilitres.

    The dose is a share of the water volume in bp.  Litres are
    converted to millilitres first so the result is exact integer
    arithmetic with no fractional-litre rounding in between.
    """
    validation.require_non_negative("water_litres", water_litres)
    validation.require_bp("dose_bp", dose_bp)
    return water_litres * 1000 * dose_bp // 10_000


def panel_count_per_day(
    crew_size: int,
    panels_per_hour_each: int,
    shift_minutes: int,
    break_minutes: int,
) -> int:
    """Panels a crew can clean in one shift, breaks excluded.

    Only productive minutes count, so breaks come off the shift
    before the per-person rate is applied.  Breaks that consume
    the whole shift are refused rather than yielding a zero plan.
    """
    validation.require_positive("crew_size", crew_size)
    validation.require_non_negative("panels_per_hour_each", panels_per_hour_each)
    validation.require_positive("shift_minutes", shift_minutes)
    validation.require_non_negative("break_minutes", break_minutes)
    productive = shift_minutes - break_minutes
    if productive <= 0:
        raise InputError("bad_value", "break_minutes must be less than shift_minutes")
    return crew_size * panels_per_hour_each * productive // 60


def yield_gain_value_cents(
    capacity_kw: int,
    gain_bp: int,
    sun_hours: int,
    price_cents_per_kwh: int,
) -> int:
    """Value of the extra energy a clean recovers over a sun period.

    Recovered energy is capacity times sun hours scaled by the
    gain share, priced per kilowatt-hour.  The product is formed
    before dividing so small gains on small arrays are not lost.
    """
    validation.require_non_negative("capacity_kw", capacity_kw)
    validation.require_bp("gain_bp", gain_bp)
    validation.require_non_negative("sun_hours", sun_hours)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return capacity_kw * sun_hours * gain_bp * price_cents_per_kwh // 10_000


def break_even_days(cleaning_cost_cents: int, daily_gain_cents: int) -> int | None:
    """Days of recovered yield needed to repay a clean.

    A part-used final day still counts, so division rounds up.
    With no daily gain a paid clean never breaks even and the
    answer is unknown; a free clean breaks even immediately.
    """
    validation.require_non_negative("cleaning_cost_cents", cleaning_cost_cents)
    validation.require_non_negative("daily_gain_cents", daily_gain_cents)
    if cleaning_cost_cents == 0:
        return 0
    if daily_gain_cents == 0:
        return None
    return validation.ceil_div(cleaning_cost_cents, daily_gain_cents)
