"""Thermal arithmetic for modules, inverters, cables and enclosures.

Temperatures are integer deci-degrees Celsius (250 means 25.0 C), so
sub-zero ambients stay exact without floats.  Cell temperature uses
the NOCT model: at 800 W/m2 irradiance and 20 C ambient the cell sits
at its nominal operating cell temperature, and the rise scales
linearly with irradiance.  Derates are basis points per degree above
a stated reference, truncated only at the final integer.  A result
that would derate past the whole output is refused rather than
clamped, because it signals a coefficient or temperature the caller
did not intend.  Airflow uses the standard volumetric heat capacity
of air, about 1200 joules per cubic metre per kelvin.
"""

from __future__ import annotations

from solarline import errors, validation

_REFERENCE_X10 = 250


def _require_temperature(field: str, value_x10: int, maximum_x10: int) -> int:
    """Refuse a temperature outside the physical range being modelled."""
    if not -600 <= value_x10 <= maximum_x10:
        raise errors.InputError("bad_value", f"{field} must be between -600 and {maximum_x10}")
    return value_x10


def _require_coefficient(field: str, coefficient_bp_per_degree: int) -> int:
    """Refuse a per-degree coefficient no real device exhibits."""
    if not 0 <= coefficient_bp_per_degree <= 200:
        raise errors.InputError("bad_value", f"{field} must be between 0 and 200")
    return coefficient_bp_per_degree


def _derate_above_bp(
    temperature_x10: int, reference_x10: int, coefficient_bp_per_degree: int
) -> int:
    """Basis points lost per degree of heat above the reference point."""
    if temperature_x10 <= reference_x10:
        return 0
    derate = (temperature_x10 - reference_x10) * coefficient_bp_per_degree // 10
    if derate > 10000:
        raise errors.InputError("bad_value", "derate exceeds 10000 bp; check inputs")
    return derate


def cell_temperature_x10(ambient_x10: int, irradiance_w_m2: int, noct_x10: int) -> int:
    """Module cell heat under sun, from ambient and the NOCT rating."""
    _require_temperature("ambient_x10", ambient_x10, 600)
    if not 0 <= irradiance_w_m2 <= 1500:
        raise errors.InputError("bad_value", "irradiance_w_m2 must be between 0 and 1500")
    if not 300 <= noct_x10 <= 600:
        raise errors.InputError("bad_value", "noct_x10 must be between 300 and 600")
    return ambient_x10 + irradiance_w_m2 * (noct_x10 - 200) // 800


def temperature_derate_bp(cell_x10: int, coefficient_bp_per_degree: int) -> int:
    """Power surrendered to cell heat beyond the 25 C rating point."""
    _require_temperature("cell_x10", cell_x10, 1200)
    _require_coefficient("coefficient_bp_per_degree", coefficient_bp_per_degree)
    return _derate_above_bp(cell_x10, _REFERENCE_X10, coefficient_bp_per_degree)


def _voltage_at_temperature_mv(
    voltage_mv: int, cell_x10: int, coefficient_bp_per_degree: int
) -> int:
    """A rated voltage shifted by cell heat or cold from 25 C."""
    validation.require_positive("voltage_mv", voltage_mv)
    _require_temperature("cell_x10", cell_x10, 1200)
    _require_coefficient("coefficient_bp_per_degree", coefficient_bp_per_degree)
    shift_bp = (cell_x10 - _REFERENCE_X10) * coefficient_bp_per_degree // 10
    factor_bp = 10000 - shift_bp
    if factor_bp <= 0:
        raise errors.InputError("bad_value", "temperature shift would erase the voltage")
    return voltage_mv * factor_bp // 10000


def voc_at_temperature_mv(voc_mv: int, cell_x10: int, coefficient_bp_per_degree: int) -> int:
    """Open-circuit voltage on a hot roof, for string-length checks."""
    return _voltage_at_temperature_mv(voc_mv, cell_x10, coefficient_bp_per_degree)


def vmp_at_temperature_mv(vmp_mv: int, cell_x10: int, coefficient_bp_per_degree: int) -> int:
    """Maximum-power voltage on a hot roof, for MPPT window checks."""
    return _voltage_at_temperature_mv(vmp_mv, cell_x10, coefficient_bp_per_degree)


def cold_voc_rise_bp(cell_x10: int, coefficient_bp_per_degree: int) -> int:
    """Extra open-circuit voltage appearing on a frosty bright morning."""
    _require_temperature("cell_x10", cell_x10, 1200)
    _require_coefficient("coefficient_bp_per_degree", coefficient_bp_per_degree)
    if cell_x10 >= _REFERENCE_X10:
        return 0
    return (_REFERENCE_X10 - cell_x10) * coefficient_bp_per_degree // 10


def inverter_thermal_derate_bp(
    ambient_x10: int, derate_start_x10: int, full_derate_x10: int
) -> int:
    """Output fraction an inverter sheds as its surroundings heat up."""
    _require_temperature("ambient_x10", ambient_x10, 900)
    _require_temperature("derate_start_x10", derate_start_x10, 900)
    _require_temperature("full_derate_x10", full_derate_x10, 900)
    if full_derate_x10 <= derate_start_x10:
        raise errors.InputError("bad_value", "full_derate_x10 must exceed derate_start_x10")
    if ambient_x10 <= derate_start_x10:
        return 0
    if ambient_x10 >= full_derate_x10:
        return 10000
    span = full_derate_x10 - derate_start_x10
    return (ambient_x10 - derate_start_x10) * 10000 // span


def inverter_output_after_thermal_w(
    rated_w: int, ambient_x10: int, derate_start_x10: int, full_derate_x10: int
) -> int:
    """Watts still available from a heat-limited inverter."""
    validation.require_positive("rated_w", rated_w)
    derate = inverter_thermal_derate_bp(ambient_x10, derate_start_x10, full_derate_x10)
    return rated_w * (10000 - derate) // 10000


def cable_ampacity_derate_bp(
    ambient_x10: int, reference_x10: int, coefficient_bp_per_degree: int
) -> int:
    """Current-carrying capacity surrendered to a hot cable route."""
    _require_temperature("ambient_x10", ambient_x10, 900)
    _require_temperature("reference_x10", reference_x10, 900)
    _require_coefficient("coefficient_bp_per_degree", coefficient_bp_per_degree)
    return _derate_above_bp(ambient_x10, reference_x10, coefficient_bp_per_degree)


def derated_ampacity_ma(
    base_ampacity_ma: int,
    ambient_x10: int,
    reference_x10: int,
    coefficient_bp_per_degree: int,
) -> int:
    """Milliamps a cable may carry once ambient heat is accounted for."""
    validation.require_positive("base_ampacity_ma", base_ampacity_ma)
    derate = cable_ampacity_derate_bp(ambient_x10, reference_x10, coefficient_bp_per_degree)
    return base_ampacity_ma * (10000 - derate) // 10000


def battery_thermal_window_adequacy_bp(temperature_x10: int, min_x10: int, max_x10: int) -> int:
    """How comfortably a battery sits inside its allowed temperature band."""
    _require_temperature("temperature_x10", temperature_x10, 900)
    _require_temperature("min_x10", min_x10, 900)
    _require_temperature("max_x10", max_x10, 900)
    if max_x10 <= min_x10:
        raise errors.InputError("bad_value", "max_x10 must exceed min_x10")
    if min_x10 <= temperature_x10 <= max_x10:
        return 10000
    distance = min_x10 - temperature_x10 if temperature_x10 < min_x10 else temperature_x10 - max_x10
    if distance >= 100:
        return 0
    return 10000 - distance * 100


def heatsink_rise_x10(power_loss_w: int, thermal_resistance_x100: int) -> int:
    """Temperature climb across a heatsink shedding stated waste heat."""
    validation.require_non_negative("power_loss_w", power_loss_w)
    validation.require_positive("thermal_resistance_x100", thermal_resistance_x100)
    return power_loss_w * thermal_resistance_x100 // 10


def enclosure_airflow_m3_per_hour(power_loss_w: int, allowed_rise_x10: int) -> int:
    """Ventilation volume holding an enclosure to its allowed rise."""
    validation.require_non_negative("power_loss_w", power_loss_w)
    validation.require_positive("allowed_rise_x10", allowed_rise_x10)
    return power_loss_w * 30 // allowed_rise_x10


def freeze_protection_energy_wh(heater_w: int, hours_below_freezing: int, duty_bp: int) -> int:
    """Energy a trace heater spends keeping equipment above freezing."""
    validation.require_non_negative("heater_w", heater_w)
    validation.require_non_negative("hours_below_freezing", hours_below_freezing)
    if not 0 <= duty_bp <= 10000:
        raise errors.InputError("bad_value", "duty_bp must be between 0 and 10000")
    return heater_w * hours_below_freezing * duty_bp // 10000


def heatwave_yield_loss_bp(
    baseline_cell_x10: int, heatwave_cell_x10: int, coefficient_bp_per_degree: int
) -> int:
    """Extra derate a heatwave adds beyond the normal operating cell."""
    _require_temperature("baseline_cell_x10", baseline_cell_x10, 1200)
    _require_temperature("heatwave_cell_x10", heatwave_cell_x10, 1200)
    _require_coefficient("coefficient_bp_per_degree", coefficient_bp_per_degree)
    if heatwave_cell_x10 <= baseline_cell_x10:
        return 0
    loss = (heatwave_cell_x10 - baseline_cell_x10) * coefficient_bp_per_degree // 10
    if loss > 10000:
        raise errors.InputError("bad_value", "heatwave loss exceeds 10000 bp; check inputs")
    return loss


def thermal_loss_wh(gross_wh: int, cell_x10: int, coefficient_bp_per_degree: int) -> int:
    """Watt-hours heat takes from a gross yield figure."""
    validation.require_non_negative("gross_wh", gross_wh)
    derate = temperature_derate_bp(cell_x10, coefficient_bp_per_degree)
    return gross_wh * derate // 10000
