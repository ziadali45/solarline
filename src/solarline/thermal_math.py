"""Thermal arithmetic for photovoltaic modules and power electronics.

Temperatures are centi-degrees Celsius (2500 is 25.00 degrees) so a
temperature coefficient can be applied without floats, irradiance is
whole watts per square metre, power is whole watts, thermal
resistance is milli-kelvin per watt and every share or derate is
basis points, where 10000 bp is the whole.  Areas are square
millimetres.  Every result is an exact integer reproducible by hand.

Cell temperature follows the NOCT model.  A module's nominal
operating cell temperature is measured at 800 watts per square metre
with a 20 degree ambient, and the cell's rise above ambient scales
linearly with irradiance: at twice the reference irradiance the rise
doubles, and in darkness the cell sits at ambient.  Power then moves
against temperature at a stated coefficient in basis points per
degree -- a typical crystalline module loses about 40 bp (0.40
percent) of nameplate power per degree above the 25 degree rating
point and gains symmetrically below it, which this module reports as
a signed change rather than hiding cold-weather gain.

Heatsink sizing works from the temperature budget.  The rise a
heatsink may use is the gap between ambient and the hottest case
temperature allowed; dividing that rise by the dissipated power
gives the greatest thermal resistance that still keeps the case in
budget, and a stated heat-flux figure for the chosen fin profile
turns dissipated power into the surface area that must be provided.
Both sizing answers come from the same budget equation, so the
resistance ceiling and the fin area can never disagree.

Nothing is clamped.  A heatsink asked to hold a case at or below
ambient while dissipating power has no finite size, and that request
is refused with a typed ``InputError`` instead of returning a
negative area.  Readings outside the band each model covers, and
non-integer readings such as ``None``, are refused the same way.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "cell_temperature_centi_c",
    "derated_power_w",
    "heatsink_area_mm2",
    "required_thermal_resistance_milli_k_per_w",
    "temperature_derate_bp",
    "temperature_power_change_bp",
]

# NOCT reference conditions and the nameplate rating point.
_NOCT_IRRADIANCE_W_M2 = 800
_NOCT_AMBIENT_CENTI_C = 2000
_RATING_CENTI_C = 2500


def _require_int(field: str, value: int) -> int:
    """Refuse ``None``, booleans and other non-integer readings.

    The shared validators compare values directly, so a missing or
    mistyped reading must become a typed refusal here rather than
    leaking a ``TypeError`` to the caller.
    """
    if type(value) is not int:
        raise InputError("bad_value", f"{field} must be a whole number")
    return value


def _require_temperature(field: str, value: int) -> int:
    """Refuse a temperature outside the band the thermal models cover."""
    _require_int(field, value)
    return validation.require_range(field, value, -4000, 12500)


def _temperature_budget_centi_c(ambient_centi_c: int, max_case_centi_c: int) -> int:
    """Usable rise between ambient and the hottest allowed case.

    A budget of zero or less means no passive heatsink can hold the
    case in limit while it dissipates power, so the request is
    refused rather than sized as a negative or infinite sink.
    """
    _require_temperature("ambient_centi_c", ambient_centi_c)
    _require_temperature("max_case_centi_c", max_case_centi_c)
    budget = max_case_centi_c - ambient_centi_c
    if budget <= 0:
        raise InputError(
            "no_thermal_headroom",
            "max_case_centi_c must exceed ambient_centi_c",
        )
    return budget


def cell_temperature_centi_c(ambient_centi_c: int, irradiance_w_m2: int, noct_centi_c: int) -> int:
    """Cell temperature under stated sun, by the NOCT model.

    The rise above ambient at the 800 watt-per-square-metre NOCT
    reference is ``noct - 20`` degrees; at any other irradiance the
    rise scales in proportion, so 400 watts per square metre gives
    half the reference rise and darkness gives none.  A NOCT at or
    below the 20 degree reference ambient is refused: such a module
    would claim to run at or below ambient in full sun.
    """
    _require_temperature("ambient_centi_c", ambient_centi_c)
    _require_int("irradiance_w_m2", irradiance_w_m2)
    _require_int("noct_centi_c", noct_centi_c)
    validation.require_range("irradiance_w_m2", irradiance_w_m2, 0, 1500)
    validation.require_range("noct_centi_c", noct_centi_c, 3000, 7000)
    reference_rise = noct_centi_c - _NOCT_AMBIENT_CENTI_C
    rise = reference_rise * irradiance_w_m2 // _NOCT_IRRADIANCE_W_M2
    return ambient_centi_c + rise


def temperature_power_change_bp(cell_centi_c: int, coefficient_bp_per_degree: int) -> int:
    """Signed power change from the 25 degree rating point, in bp.

    ``coefficient_bp_per_degree`` is the magnitude of the module's
    temperature coefficient, stated positive: 40 means power moves
    0.40 percent per degree.  Above the rating point the change is
    negative (power lost to heat); below it the change is positive
    (cold modules genuinely produce above nameplate).  The result is
    refused if it would exceed the whole output in either direction,
    which marks the stated coefficient or temperature as unusable.
    """
    _require_temperature("cell_centi_c", cell_centi_c)
    _require_int("coefficient_bp_per_degree", coefficient_bp_per_degree)
    validation.require_bp("coefficient_bp_per_degree", coefficient_bp_per_degree, maximum=500)
    deviation_centi = cell_centi_c - _RATING_CENTI_C
    change_bp = -(deviation_centi * coefficient_bp_per_degree // 100)
    if not -10000 <= change_bp <= 10000:
        raise InputError("bad_value", "temperature change exceeds the whole output")
    return change_bp


def temperature_derate_bp(cell_centi_c: int, coefficient_bp_per_degree: int) -> int:
    """Heat derate alone: basis points of nameplate lost to temperature.

    This is the loss side of :func:`temperature_power_change_bp` for
    yield models that book cold-weather gain separately or not at
    all.  At or below the rating point the derate is zero by
    definition -- there is no heat loss to book -- and above it the
    derate grows at the stated coefficient per degree.
    """
    change_bp = temperature_power_change_bp(cell_centi_c, coefficient_bp_per_degree)
    return -change_bp if change_bp < 0 else 0


def derated_power_w(nameplate_w: int, cell_centi_c: int, coefficient_bp_per_degree: int) -> int:
    """Power a module delivers at a stated cell temperature, in watts.

    The signed temperature change is applied to the nameplate rating,
    so a cold module may deliver above nameplate and a hot one below
    it.  The multiplication is exact integer arithmetic; the result
    is floored to whole watts, never rounded up into power the array
    has not been shown to produce.
    """
    _require_int("nameplate_w", nameplate_w)
    validation.require_positive("nameplate_w", nameplate_w)
    change_bp = temperature_power_change_bp(cell_centi_c, coefficient_bp_per_degree)
    return nameplate_w * (10000 + change_bp) // 10000


def required_thermal_resistance_milli_k_per_w(
    ambient_centi_c: int, max_case_centi_c: int, dissipated_w: int
) -> int:
    """Greatest heatsink resistance that keeps a case within budget.

    The usable rise (hottest allowed case minus ambient) divided by
    the dissipated power is the resistance ceiling: choose a sink at
    or below it.  The result is floored, so a sink bought exactly to
    the stated figure is never marginally too weak through rounding.
    """
    budget_centi_c = _temperature_budget_centi_c(ambient_centi_c, max_case_centi_c)
    _require_int("dissipated_w", dissipated_w)
    validation.require_positive("dissipated_w", dissipated_w)
    # centi-degrees to milli-kelvin: multiply by ten, then per watt.
    return budget_centi_c * 10 // dissipated_w


def heatsink_area_mm2(dissipated_w: int, heat_flux_w_per_m2: int) -> int:
    """Fin surface area needed to shed stated power at a stated flux.

    ``heat_flux_w_per_m2`` is what the chosen fin profile and airflow
    can shed per square metre at the design temperature rise, taken
    from the sink maker's table for that rise.  Area is rounded up
    to the next whole square millimetre: rounding a heatsink down
    would specify a sink smaller than the dissipation demands.
    """
    _require_int("dissipated_w", dissipated_w)
    _require_int("heat_flux_w_per_m2", heat_flux_w_per_m2)
    validation.require_positive("dissipated_w", dissipated_w)
    validation.require_positive("heat_flux_w_per_m2", heat_flux_w_per_m2)
    return validation.ceil_div(dissipated_w * 1_000_000, heat_flux_w_per_m2)
