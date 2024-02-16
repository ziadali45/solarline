"""Fire risk, suppression and access arithmetic in exact integer units.

Vegetation heights, break widths and access widths are whole
millimetres, areas are square metres, water is litres, temperatures
are whole degrees Celsius, durations are minutes or seconds as
named, electrical energy is watt-hours, money is integer cents and
shares are basis points (bp, 10_000 bp is 100%).  Every result is
reproducible by hand from the stated model.  A ratio whose
denominator is absent returns ``None`` -- unknown -- rather than a
fabricated zero.  Margins stay signed: a thermal margin below zero
or an access road too narrow for the appliance is a real negative
answer, never floored at zero.  Out-of-band readings are refused
with a typed error, never clamped into the model's span.
"""

from __future__ import annotations

from solarline import validation

# Typed refusals and shared exact-integer guards, as elsewhere.
from solarline.errors import InputError

__all__ = [
    "arc_fault_energy_wh",
    "battery_enclosure_vent_area_cm2",
    "cable_fire_rating_margin_minutes",
    "defensible_space_width_mm",
    "emergency_access_width_margin_mm",
    "fire_break_effectiveness_bp",
    "fire_insurance_loading_bp",
    "fire_watch_interval_minutes",
    "inverter_thermal_runaway_margin_celsius",
    "smoke_detection_coverage_bp",
    "suppression_water_volume_litres",
    "vegetation_fuel_load_kg_per_ha",
]

_MAX_VEGETATION_MM = 5_000
_MIN_TEMPERATURE_CELSIUS = -40
_MAX_TEMPERATURE_CELSIUS = 300


def vegetation_fuel_load_kg_per_ha(vegetation_height_mm: int, ground_cover_bp: int) -> int:
    """Dry fuel mass per hectare from sward height and ground cover.

    Taller, denser vegetation carries proportionally more fuel;
    the scaling puts a half-metre sward at 80% cover near four
    tonnes per hectare, the range grass-fire models start from.
    """
    validation.require_range("vegetation_height_mm", vegetation_height_mm, 0, _MAX_VEGETATION_MM)
    validation.require_bp("ground_cover_bp", ground_cover_bp)
    return vegetation_height_mm * ground_cover_bp // 1_000


def fire_break_effectiveness_bp(break_width_mm: int, flame_length_mm: int) -> int | None:
    """Share of flame reach a cleared break defeats, in bp.

    A break as wide as the flames are long scores half; wider
    breaks approach but never claim total effectiveness.  With no
    break and no flame there is nothing to judge, so ``None``.
    """
    validation.require_non_negative("break_width_mm", break_width_mm)
    validation.require_non_negative("flame_length_mm", flame_length_mm)
    if break_width_mm + flame_length_mm == 0:
        return None
    return validation.FULL_BP * break_width_mm // (break_width_mm + flame_length_mm)


def inverter_thermal_runaway_margin_celsius(
    runaway_threshold_celsius: int, operating_celsius: int
) -> int:
    """Degrees between inverter operating temperature and runaway.

    Positive is headroom before thermal runaway behaviour begins;
    negative means the unit already runs past its threshold and
    the signed figure says by how much, not merely that it does.
    """
    validation.require_range(
        "runaway_threshold_celsius",
        runaway_threshold_celsius,
        _MIN_TEMPERATURE_CELSIUS,
        _MAX_TEMPERATURE_CELSIUS,
    )
    validation.require_range(
        "operating_celsius",
        operating_celsius,
        _MIN_TEMPERATURE_CELSIUS,
        _MAX_TEMPERATURE_CELSIUS,
    )
    return runaway_threshold_celsius - operating_celsius


def arc_fault_energy_wh(voltage_v: int, current_a: int, duration_seconds: int) -> int:
    """Electrical energy an arc fault releases before it is cleared.

    Power is voltage times current; multiplied by the seconds the
    arc burns and divided by 3_600 it becomes watt-hours, the heat
    load nearby cable insulation and vegetation must survive.
    """
    validation.require_non_negative("voltage_v", voltage_v)
    validation.require_non_negative("current_a", current_a)
    validation.require_non_negative("duration_seconds", duration_seconds)
    return voltage_v * current_a * duration_seconds // 3_600


def suppression_water_volume_litres(
    area_m2: int, application_litres_per_m2_per_minute: int, duration_minutes: int
) -> int:
    """Water a suppression attack must deliver over its duration.

    Volume scales with the area being wetted, the application
    rate and how long crews sustain it, sizing the tank or tender
    shuttle the site plan has to guarantee.
    """
    validation.require_non_negative("area_m2", area_m2)
    validation.require_non_negative(
        "application_litres_per_m2_per_minute", application_litres_per_m2_per_minute
    )
    validation.require_non_negative("duration_minutes", duration_minutes)
    return area_m2 * application_litres_per_m2_per_minute * duration_minutes


def fire_watch_interval_minutes(
    perimeter_m: int, patrol_speed_m_per_minute: int, watchers: int
) -> int:
    """Minutes for the fire watch to complete one perimeter circuit.

    Watchers split the perimeter between them, so doubling the
    watch halves the revisit interval; partial minutes round up
    because a circuit is not complete until the last metre is seen.
    """
    validation.require_non_negative("perimeter_m", perimeter_m)
    validation.require_positive("patrol_speed_m_per_minute", patrol_speed_m_per_minute)
    validation.require_positive("watchers", watchers)
    return validation.ceil_div(perimeter_m, patrol_speed_m_per_minute * watchers)


def cable_fire_rating_margin_minutes(rated_minutes: int, required_minutes: int) -> int:
    """Survival minutes a fire-rated cable holds beyond the requirement.

    The rating must outlast the evacuation and shutdown window it
    protects; a negative margin means the cable is expected to
    fail before that window closes, stated in whole minutes.
    """
    validation.require_non_negative("rated_minutes", rated_minutes)
    validation.require_non_negative("required_minutes", required_minutes)
    return rated_minutes - required_minutes


def battery_enclosure_vent_area_cm2(
    cell_count: int, vent_cm2_per_cell: int, safety_margin_bp: int
) -> int:
    """Venting area a battery enclosure needs for cell gas release.

    Each cell contributes its vent area and the safety margin
    scales the total up, so a larger rack or a more cautious
    margin both demand proportionally more open vent face.
    """
    validation.require_non_negative("cell_count", cell_count)
    validation.require_non_negative("vent_cm2_per_cell", vent_cm2_per_cell)
    validation.require_bp("safety_margin_bp", safety_margin_bp)
    base_area = cell_count * vent_cm2_per_cell
    return base_area * (validation.FULL_BP + safety_margin_bp) // validation.FULL_BP


def smoke_detection_coverage_bp(covered_area_m2: int, total_area_m2: int) -> int | None:
    """Share of the protected area under smoke detection, in bp.

    An enclosure with no stated area has no coverage share, so
    ``None``; claiming more covered area than exists contradicts
    the survey and is refused rather than reported above 100%.
    """
    return validation.ratio_bp("covered_area_m2", covered_area_m2, "total_area_m2", total_area_m2)


def fire_insurance_loading_bp(base_loading_bp: int, fuel_load_kg_per_ha: int) -> int:
    """Premium loading for fire exposure, growing with the fuel load.

    Every ten kilograms per hectare of standing fuel adds a basis
    point on top of the base loading; a combined loading beyond
    100% is refused as outside the pricing model, not capped.
    """
    validation.require_bp("base_loading_bp", base_loading_bp)
    validation.require_non_negative("fuel_load_kg_per_ha", fuel_load_kg_per_ha)
    loading = base_loading_bp + fuel_load_kg_per_ha // 10
    if loading > validation.FULL_BP:
        raise InputError("bad_value", "fire loading must not exceed 10000 bp")
    return loading


def defensible_space_width_mm(vegetation_height_mm: int, slope_bp: int) -> int:
    """Cleared width around equipment that the vegetation demands.

    The rule of thumb is three times the vegetation height, plus
    a slope allowance because fire runs uphill faster than it
    spreads on the flat; steeper ground earns a wider clearing.
    """
    validation.require_range("vegetation_height_mm", vegetation_height_mm, 0, _MAX_VEGETATION_MM)
    validation.require_bp("slope_bp", slope_bp)
    return vegetation_height_mm * 3 + vegetation_height_mm * slope_bp // validation.FULL_BP


def emergency_access_width_margin_mm(
    available_width_mm: int, appliance_width_mm: int, clearance_mm_each_side: int
) -> int:
    """Spare width for a fire appliance between fences and arrays.

    The appliance needs its own width plus working clearance on
    both sides; a negative margin is the shortfall the layout
    must recover before crews can reach the seat of a fire.
    """
    validation.require_non_negative("available_width_mm", available_width_mm)
    validation.require_positive("appliance_width_mm", appliance_width_mm)
    validation.require_non_negative("clearance_mm_each_side", clearance_mm_each_side)
    return available_width_mm - appliance_width_mm - 2 * clearance_mm_each_side
