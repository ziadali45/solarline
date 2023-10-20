"""Weather adjustment arithmetic for solar yield in exact integer units.

Shares and factors are basis points (bp, 10_000 bp is 100%), irradiance
is watts per square metre, power is watts and energy is watt-hours.
Temperatures are whole degrees Celsius, wind speed is decimetres per
second expressed as tenths of a metre per second, and rainfall and snow
depth are whole millimetres, so every result is reproducible by hand.
A ratio whose denominator is absent returns ``None`` -- unknown --
rather than a fabricated zero.  Losses are reported as positive bp
unless a function returns a factor, in which case 10_000 bp means the
weather neither helped nor hurt.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_bp, require_non_negative, require_positive

__all__ = [
    "altitude_irradiance_gain_bp",
    "cell_temperature_c",
    "clear_sky_index_bp",
    "humidity_loss_bp",
    "plane_of_array_factor_bp",
    "rainfall_cleaning_recovery_bp",
    "seasonal_yield_index_bp",
    "snow_loss_bp",
    "soiling_rain_net_factor_bp",
    "temperature_derate_bp",
    "temperature_factor_bp",
    "weather_adjusted_output_w",
    "wind_cooling_factor_bp",
]

_FULL_BP = 10_000
_REFERENCE_CELL_TEMP_C = 25
_STANDARD_IRRADIANCE_W_M2 = 1_000
_MAX_IRRADIANCE_W_M2 = 2_000
_MIN_AMBIENT_TEMP_C = -40
_MAX_AMBIENT_TEMP_C = 60
_MIN_CELL_TEMP_C = -40
_MAX_CELL_TEMP_C = 120
_MAX_TEMP_COEFF_BP_PER_C = 500
_MAX_WIND_DECI_M_S = 600
_MAX_WIND_COOLING_BP = 1_500
_MAX_ALTITUDE_M = 6_000
_MAX_ALTITUDE_GAIN_BP = 3_000
_HUMIDITY_LOSS_THRESHOLD_BP = 6_000
_RAIN_FULL_CLEAN_MM = 10
_SNOW_FULL_COVER_MM = 40


def _require_range(field: str, value: int, minimum: int, maximum: int) -> int:
    """Refuse a signed reading outside the band the model covers."""
    if value < minimum or value > maximum:
        raise InputError(
            "bad_value",
            f"{field} must be between {minimum} and {maximum}",
        )
    return value


def _require_irradiance(field: str, value: int) -> int:
    """Refuse irradiance beyond anything the surface can receive."""
    return _require_range(field, value, 0, _MAX_IRRADIANCE_W_M2)


def plane_of_array_factor_bp(
    plane_irradiance_w_m2: int,
    horizontal_irradiance_w_m2: int,
) -> int | None:
    """Tilt gain over horizontal sun, unknown when no sun was measured."""
    _require_irradiance("plane_irradiance_w_m2", plane_irradiance_w_m2)
    _require_irradiance("horizontal_irradiance_w_m2", horizontal_irradiance_w_m2)
    if horizontal_irradiance_w_m2 == 0:
        if plane_irradiance_w_m2 > 0:
            raise InputError(
                "bad_value",
                "plane_irradiance_w_m2 given without horizontal irradiance",
            )
        return None
    # A well tilted plane can beat the horizontal reading, so the
    # factor is deliberately allowed above 10_000 bp.
    return plane_irradiance_w_m2 * _FULL_BP // horizontal_irradiance_w_m2


def clear_sky_index_bp(
    measured_irradiance_w_m2: int,
    clear_sky_irradiance_w_m2: int,
) -> int | None:
    """Measured sun as a share of clear-sky sun, unknown at night."""
    _require_irradiance("measured_irradiance_w_m2", measured_irradiance_w_m2)
    _require_irradiance("clear_sky_irradiance_w_m2", clear_sky_irradiance_w_m2)
    if clear_sky_irradiance_w_m2 == 0:
        if measured_irradiance_w_m2 > 0:
            raise InputError(
                "bad_value",
                "measured_irradiance_w_m2 given without clear-sky irradiance",
            )
        return None
    return measured_irradiance_w_m2 * _FULL_BP // clear_sky_irradiance_w_m2


def cell_temperature_c(
    ambient_temp_c: int,
    irradiance_w_m2: int,
    noct_c: int,
) -> int:
    """Estimate cell heat from ambient air, sun and the NOCT rating."""
    _require_range(
        "ambient_temp_c",
        ambient_temp_c,
        _MIN_AMBIENT_TEMP_C,
        _MAX_AMBIENT_TEMP_C,
    )
    _require_irradiance("irradiance_w_m2", irradiance_w_m2)
    _require_range("noct_c", noct_c, 30, 60)
    # NOCT is defined at 800 W/m2 and 20 C ambient, so the rise above
    # ambient scales from that reference point, not from nameplate sun.
    rise_c = irradiance_w_m2 * (noct_c - 20) // 800
    return ambient_temp_c + rise_c


def temperature_derate_bp(cell_temp_c: int, temp_coeff_bp_per_c: int) -> int:
    """Output lost to heat above the 25 C rating point, never a gain."""
    _require_range("cell_temp_c", cell_temp_c, _MIN_CELL_TEMP_C, _MAX_CELL_TEMP_C)
    _require_range(
        "temp_coeff_bp_per_c",
        temp_coeff_bp_per_c,
        0,
        _MAX_TEMP_COEFF_BP_PER_C,
    )
    excess_degrees = cell_temp_c - _REFERENCE_CELL_TEMP_C
    if excess_degrees <= 0:
        return 0
    derate_bp = excess_degrees * temp_coeff_bp_per_c
    if derate_bp > _FULL_BP:
        return _FULL_BP
    return derate_bp


def temperature_factor_bp(cell_temp_c: int, temp_coeff_bp_per_c: int) -> int:
    """Signed temperature factor, so cold bright days earn their gain."""
    _require_range("cell_temp_c", cell_temp_c, _MIN_CELL_TEMP_C, _MAX_CELL_TEMP_C)
    _require_range(
        "temp_coeff_bp_per_c",
        temp_coeff_bp_per_c,
        0,
        _MAX_TEMP_COEFF_BP_PER_C,
    )
    offset_bp = (cell_temp_c - _REFERENCE_CELL_TEMP_C) * temp_coeff_bp_per_c
    factor_bp = _FULL_BP - offset_bp
    if factor_bp < 0:
        return 0
    return factor_bp


def wind_cooling_factor_bp(wind_speed_deci_m_s: int) -> int:
    """Output regained by wind cooling, saturating in strong wind."""
    _require_range("wind_speed_deci_m_s", wind_speed_deci_m_s, 0, _MAX_WIND_DECI_M_S)
    cooling_bp = wind_speed_deci_m_s * 10
    if cooling_bp > _MAX_WIND_COOLING_BP:
        return _MAX_WIND_COOLING_BP
    return cooling_bp


def snow_loss_bp(snow_depth_mm: int, tilt_degrees: int) -> int:
    """Snow cover loss, shed faster as the array tilts toward vertical."""
    require_non_negative("snow_depth_mm", snow_depth_mm)
    _require_range("tilt_degrees", tilt_degrees, 0, 90)
    cover_bp = snow_depth_mm * _FULL_BP // _SNOW_FULL_COVER_MM
    if cover_bp > _FULL_BP:
        cover_bp = _FULL_BP
    return cover_bp * (90 - tilt_degrees) // 90


def rainfall_cleaning_recovery_bp(rainfall_mm: int, soiling_loss_bp: int) -> int:
    """Soiling loss washed away by rain, complete after a soaking fall."""
    require_non_negative("rainfall_mm", rainfall_mm)
    require_bp("soiling_loss_bp", soiling_loss_bp)
    cleaned_bp = rainfall_mm * _FULL_BP // _RAIN_FULL_CLEAN_MM
    if cleaned_bp > _FULL_BP:
        cleaned_bp = _FULL_BP
    return soiling_loss_bp * cleaned_bp // _FULL_BP


def humidity_loss_bp(relative_humidity_bp: int) -> int:
    """Haze and moisture loss, counted only above humid-air threshold."""
    require_bp("relative_humidity_bp", relative_humidity_bp)
    if relative_humidity_bp <= _HUMIDITY_LOSS_THRESHOLD_BP:
        return 0
    excess_bp = relative_humidity_bp - _HUMIDITY_LOSS_THRESHOLD_BP
    return excess_bp // 10


def altitude_irradiance_gain_bp(altitude_m: int) -> int:
    """Thinner-air irradiance gain with height, capped at high sites."""
    _require_range("altitude_m", altitude_m, 0, _MAX_ALTITUDE_M)
    gain_bp = altitude_m * 4 // 5
    if gain_bp > _MAX_ALTITUDE_GAIN_BP:
        return _MAX_ALTITUDE_GAIN_BP
    return gain_bp


def seasonal_yield_index_bp(month_yield_wh: int, annual_yield_wh: int) -> int | None:
    """Month against the average month, unknown without a yearly total."""
    require_non_negative("month_yield_wh", month_yield_wh)
    require_non_negative("annual_yield_wh", annual_yield_wh)
    if annual_yield_wh == 0:
        if month_yield_wh > 0:
            raise InputError(
                "bad_value",
                "month_yield_wh given without annual_yield_wh",
            )
        return None
    if month_yield_wh > annual_yield_wh:
        raise InputError("bad_value", "month_yield_wh must not exceed annual_yield_wh")
    # Twelve average months make the year, so an average month is
    # exactly 10_000 bp and a strong summer month sits above it.
    return month_yield_wh * 12 * _FULL_BP // annual_yield_wh


def soiling_rain_net_factor_bp(soiling_loss_bp: int, rainfall_mm: int) -> int:
    """Net output factor after soiling and the rain that cleans it."""
    require_bp("soiling_loss_bp", soiling_loss_bp)
    require_non_negative("rainfall_mm", rainfall_mm)
    recovery_bp = rainfall_cleaning_recovery_bp(rainfall_mm, soiling_loss_bp)
    return _FULL_BP - soiling_loss_bp + recovery_bp


def weather_adjusted_output_w(
    nameplate_w: int,
    irradiance_w_m2: int,
    derate_bp: int,
    soiling_loss_bp: int,
) -> int:
    """Nameplate output under actual sun, heat and dirt, in that order."""
    require_positive("nameplate_w", nameplate_w)
    _require_irradiance("irradiance_w_m2", irradiance_w_m2)
    require_bp("derate_bp", derate_bp)
    require_bp("soiling_loss_bp", soiling_loss_bp)
    sun_output_w = nameplate_w * irradiance_w_m2 // _STANDARD_IRRADIANCE_W_M2
    cooled_output_w = sun_output_w * (_FULL_BP - derate_bp) // _FULL_BP
    return cooled_output_w * (_FULL_BP - soiling_loss_bp) // _FULL_BP
