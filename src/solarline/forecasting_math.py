"""Yield forecasting arithmetic for solar PV portfolios.

Energy is watt-hours, power is watts and ratios are basis points (bp,
10_000 bp is 100%).  Signed errors keep their sign, and a ratio with an
absent denominator returns ``None`` instead of an invented figure.
"""

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "capacity_factor_bp",
    "cloud_cover_derated_yield_wh",
    "confidence_interval_width_wh",
    "curtailment_forecast_wh",
    "day_ahead_export_estimate_wh",
    "expected_yield_wh",
    "forecast_error_bp",
    "forecast_skill_vs_persistence_bp",
    "p90_yield_wh",
    "ramp_rate_w_per_minute",
    "seasonal_index_bp",
    "specific_yield_wh_per_kw",
]


def _signed_ratio_bp(numerator: int, denominator: int) -> int:
    """Divide toward zero so signed errors truncate symmetrically."""
    quotient = abs(numerator) // denominator
    if numerator < 0:
        return -quotient
    return quotient


def expected_yield_wh(
    capacity_w: int,
    irradiance_wh_per_m2: int,
    performance_ratio_bp: int,
) -> int:
    """Turn forecast irradiation into energy through the performance ratio.

    Irradiation of 1_000 Wh/m2 is one peak-sun hour, so nameplate watts
    times peak-sun hours, derated by the performance ratio, is yield.
    """
    validation.require_positive("capacity_w", capacity_w)
    validation.require_non_negative("irradiance_wh_per_m2", irradiance_wh_per_m2)
    validation.require_bp("performance_ratio_bp", performance_ratio_bp)
    return capacity_w * irradiance_wh_per_m2 * performance_ratio_bp // 10_000_000


def forecast_error_bp(forecast_wh: int, actual_wh: int) -> int | None:
    """Signed forecast miss relative to what the array actually produced.

    Positive means the forecast ran hot.  A period with zero actual
    production has no meaningful relative error, hence unknown.
    """
    validation.require_non_negative("forecast_wh", forecast_wh)
    validation.require_non_negative("actual_wh", actual_wh)
    if actual_wh == 0:
        return None
    return _signed_ratio_bp((forecast_wh - actual_wh) * 10_000, actual_wh)


def p90_yield_wh(p50_wh: int, haircut_bp: int) -> int:
    """Derate the median forecast to the cautious P90 planning figure.

    Lenders size debt on the yield expected to be beaten nine years in
    ten, which this haircut approximates from the P50 estimate.
    """
    validation.require_non_negative("p50_wh", p50_wh)
    validation.require_bp("haircut_bp", haircut_bp)
    return p50_wh * (10_000 - haircut_bp) // 10_000


def seasonal_index_bp(month_yield_wh: int, average_month_yield_wh: int) -> int | None:
    """Place one month's yield against the average month of the year.

    Summer months score above 10_000 bp and winter months below; the
    index is unknown when the reference average itself is absent.
    """
    validation.require_non_negative("month_yield_wh", month_yield_wh)
    validation.require_non_negative("average_month_yield_wh", average_month_yield_wh)
    if average_month_yield_wh == 0:
        return None
    return month_yield_wh * 10_000 // average_month_yield_wh


def cloud_cover_derated_yield_wh(
    clear_sky_yield_wh: int,
    cloud_cover_bp: int,
    cloud_attenuation_bp: int,
) -> int:
    """Dim a clear-sky forecast by the covered share of the sky.

    Only the covered fraction loses the attenuation share of its light,
    so thin broken cloud costs far less than a solid overcast deck.
    """
    validation.require_non_negative("clear_sky_yield_wh", clear_sky_yield_wh)
    validation.require_bp("cloud_cover_bp", cloud_cover_bp)
    validation.require_bp("cloud_attenuation_bp", cloud_attenuation_bp)
    loss_bp = cloud_cover_bp * cloud_attenuation_bp // 10_000
    return clear_sky_yield_wh * (10_000 - loss_bp) // 10_000


def forecast_skill_vs_persistence_bp(
    forecast_error_wh: int,
    persistence_error_wh: int,
) -> int | None:
    """Score a model against naively repeating the previous period.

    Positive skill means the model beat persistence; negative skill
    means the forecast would have been better left unmade.
    """
    validation.require_non_negative("forecast_error_wh", forecast_error_wh)
    validation.require_non_negative("persistence_error_wh", persistence_error_wh)
    if persistence_error_wh == 0:
        return None
    return _signed_ratio_bp(
        (persistence_error_wh - forecast_error_wh) * 10_000,
        persistence_error_wh,
    )


def day_ahead_export_estimate_wh(
    expected_generation_wh: int,
    expected_self_consumption_wh: int,
    export_limit_wh: int,
) -> int:
    """Estimate grid export after on-site load and the connection limit.

    Self-consumption is served first; whatever surplus remains is
    exported up to the agreed limit, and never below zero.
    """
    validation.require_non_negative("expected_generation_wh", expected_generation_wh)
    validation.require_non_negative("expected_self_consumption_wh", expected_self_consumption_wh)
    validation.require_non_negative("export_limit_wh", export_limit_wh)
    surplus_wh = expected_generation_wh - expected_self_consumption_wh
    if surplus_wh <= 0:
        return 0
    if surplus_wh > export_limit_wh:
        return export_limit_wh
    return surplus_wh


def ramp_rate_w_per_minute(
    start_power_w: int,
    end_power_w: int,
    interval_minutes: int,
) -> int:
    """Average rate of output change across a cloud-edge interval.

    The sign is preserved so grid operators can distinguish a collapsing
    ramp from a recovering one of the same magnitude.
    """
    validation.require_non_negative("start_power_w", start_power_w)
    validation.require_non_negative("end_power_w", end_power_w)
    validation.require_positive("interval_minutes", interval_minutes)
    return _signed_ratio_bp(end_power_w - start_power_w, interval_minutes)


def curtailment_forecast_wh(
    expected_yield_wh_value: int,
    export_limit_wh: int,
    self_consumption_wh: int,
) -> int:
    """Forecast energy that must be spilled for want of an outlet.

    Generation beyond on-site use plus the export limit has nowhere to
    go; a shortfall against those outlets curtails nothing.
    """
    validation.require_non_negative("expected_yield_wh_value", expected_yield_wh_value)
    validation.require_non_negative("export_limit_wh", export_limit_wh)
    validation.require_non_negative("self_consumption_wh", self_consumption_wh)
    surplus_wh = expected_yield_wh_value - export_limit_wh - self_consumption_wh
    if surplus_wh <= 0:
        return 0
    return surplus_wh


def confidence_interval_width_wh(lower_wh: int, upper_wh: int) -> int:
    """Measure the spread between cautious and optimistic yield bounds.

    A widening interval at unchanged median is the signal that weather
    uncertainty, not expected output, is what changed.
    """
    validation.require_non_negative("lower_wh", lower_wh)
    validation.require_non_negative("upper_wh", upper_wh)
    if upper_wh < lower_wh:
        raise InputError("bad_value", "upper_wh must not be below lower_wh")
    return upper_wh - lower_wh


def capacity_factor_bp(yield_wh: int, capacity_w: int, period_hours: int) -> int | None:
    """Compare delivered energy with running at nameplate all period.

    The figure folds night, weather and downtime into one utilisation
    number; a zero-length period leaves it unknown.
    """
    validation.require_non_negative("yield_wh", yield_wh)
    validation.require_positive("capacity_w", capacity_w)
    validation.require_non_negative("period_hours", period_hours)
    if period_hours == 0:
        return None
    return yield_wh * 10_000 // (capacity_w * period_hours)


def specific_yield_wh_per_kw(yield_wh: int, capacity_w: int) -> int:
    """Normalise production per installed kilowatt for site comparison.

    Dividing out array size lets a rooftop and a utility plant be ranked
    on resource and build quality rather than on scale.
    """
    validation.require_non_negative("yield_wh", yield_wh)
    validation.require_positive("capacity_w", capacity_w)
    return yield_wh * 1_000 // capacity_w
