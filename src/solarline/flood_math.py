"""Flood depth, drainage and recovery arithmetic in exact integer units.

Levels, depths, elevations and widths are whole millimetres,
distances are metres or kilometres as named, water volumes are
litres, durations are minutes, hours or days as named, money is
integer cents and shares are basis points (bp, 10_000 bp is 100%).
Power elsewhere in Solarline is watts and watt-hours; flood figures
need neither, so none is invented.  Every result is reproducible by
hand from the stated model.  A ratio whose denominator is absent
returns ``None`` -- unknown -- rather than a fabricated zero.
Margins stay signed: equipment below the design flood level or a
road too deep to wade is a real negative answer, never floored at
zero.  Out-of-band readings are refused, never clamped.
"""

from __future__ import annotations

from solarline import validation

# Typed refusals and shared exact-integer guards, as elsewhere.
from solarline.errors import InputError

__all__ = [
    "access_road_passability_margin_mm",
    "cable_trench_water_ingress_litres",
    "drainage_channel_capacity_litres_per_second",
    "elevation_certificate_margin_mm",
    "flood_depth_at_inverter_mm",
    "flood_insurance_premium_cents",
    "flood_recovery_cost_cents",
    "flood_return_period_risk_bp",
    "flood_warning_lead_time_minutes",
    "freeboard_margin_mm",
    "panel_inundation_loss_bp",
    "scour_depth_proxy_mm",
]

_MAX_HORIZON_YEARS = 100
_MAX_RETURN_PERIOD_YEARS = 10_000


def flood_depth_at_inverter_mm(flood_level_mm: int, inverter_base_mm: int) -> int:
    """Water depth against the inverter base, signed against dry.

    Positive depth is water standing over the base; negative is
    the dry clearance remaining before the flood reaches it, kept
    signed so near misses read differently from deep inundation.
    """
    validation.require_non_negative("flood_level_mm", flood_level_mm)
    validation.require_non_negative("inverter_base_mm", inverter_base_mm)
    return flood_level_mm - inverter_base_mm


def freeboard_margin_mm(
    equipment_elevation_mm: int, design_flood_level_mm: int, required_freeboard_mm: int
) -> int:
    """Elevation spare beyond the design flood plus required freeboard.

    Compliance needs the equipment above the design flood by at
    least the freeboard allowance; a negative margin is exactly
    how far the plinth must rise to comply, in millimetres.
    """
    validation.require_non_negative("equipment_elevation_mm", equipment_elevation_mm)
    validation.require_non_negative("design_flood_level_mm", design_flood_level_mm)
    validation.require_non_negative("required_freeboard_mm", required_freeboard_mm)
    return equipment_elevation_mm - design_flood_level_mm - required_freeboard_mm


def drainage_channel_capacity_litres_per_second(
    channel_width_mm: int, channel_depth_mm: int, flow_speed_mm_per_second: int
) -> int:
    """Flow a rectangular drainage channel carries at the stated speed.

    Cross-section area times flow speed gives cubic millimetres
    per second; a million of those make a litre, so the division
    lands in litres per second without any floating point.
    """
    validation.require_non_negative("channel_width_mm", channel_width_mm)
    validation.require_non_negative("channel_depth_mm", channel_depth_mm)
    validation.require_non_negative("flow_speed_mm_per_second", flow_speed_mm_per_second)
    return channel_width_mm * channel_depth_mm * flow_speed_mm_per_second // 1_000_000


def panel_inundation_loss_bp(submerged_modules: int, total_modules: int) -> int | None:
    """Submerged share of the array in bp, unknown for an empty array.

    With no modules installed there is no loss share to state, so
    ``None``; more submerged modules than exist contradicts the
    asset register and is refused rather than capped at 100%.
    """
    return validation.ratio_bp(
        "submerged_modules", submerged_modules, "total_modules", total_modules
    )


def flood_return_period_risk_bp(return_period_years: int, horizon_years: int) -> int:
    """Chance of at least one design flood inside the horizon, in bp.

    Each year independently escapes with probability
    (period - 1) / period, so the horizon risk is one minus that
    share raised to the horizon; a 1-in-10 flood over two years
    is 1_900 bp, not the naive double of the annual figure.
    """
    validation.require_range(
        "return_period_years", return_period_years, 1, _MAX_RETURN_PERIOD_YEARS
    )
    validation.require_range("horizon_years", horizon_years, 0, _MAX_HORIZON_YEARS)
    escape_share = (return_period_years - 1) ** horizon_years
    return int(
        validation.FULL_BP - validation.FULL_BP * escape_share // return_period_years**horizon_years
    )


def cable_trench_water_ingress_litres(
    trench_length_m: int, trench_width_mm: int, water_depth_mm: int
) -> int:
    """Water volume standing in a flooded cable trench, in litres.

    Length in metres converts to millimetres inside the product,
    so length times width times depth over a thousand is litres
    to pump out before joints can be inspected or re-energised.
    """
    validation.require_non_negative("trench_length_m", trench_length_m)
    validation.require_non_negative("trench_width_mm", trench_width_mm)
    validation.require_non_negative("water_depth_mm", water_depth_mm)
    return trench_length_m * trench_width_mm * water_depth_mm // 1_000


def access_road_passability_margin_mm(wading_depth_mm: int, water_depth_mm: int) -> int:
    """Spare wading depth a vehicle holds over the flooded access road.

    Positive means the crew vehicle can still reach the plant;
    negative is the depth by which the road defeats it, which is
    the figure a raised causeway or a different vehicle must fix.
    """
    validation.require_non_negative("wading_depth_mm", wading_depth_mm)
    validation.require_non_negative("water_depth_mm", water_depth_mm)
    return wading_depth_mm - water_depth_mm


def flood_insurance_premium_cents(
    insured_value_cents: int, premium_rate_bp: int, elevation_credit_bp: int
) -> int:
    """Annual flood premium after the elevation credit is applied.

    Raising equipment above the base flood elevation earns a
    credit against the rate; a credit larger than the rate itself
    would price the cover below zero and is refused as an error.
    """
    validation.require_non_negative("insured_value_cents", insured_value_cents)
    validation.require_bp("premium_rate_bp", premium_rate_bp)
    validation.require_bp("elevation_credit_bp", elevation_credit_bp)
    if elevation_credit_bp > premium_rate_bp:
        raise InputError("bad_value", "elevation_credit_bp must not exceed premium_rate_bp")
    return insured_value_cents * (premium_rate_bp - elevation_credit_bp) // validation.FULL_BP


def elevation_certificate_margin_mm(
    certified_elevation_mm: int, base_flood_elevation_mm: int
) -> int:
    """Certified elevation against the base flood elevation, signed.

    The certificate figure decides insurance class: above the
    base flood elevation is favourable, below it is not, and the
    signed millimetres show how close the boundary call is.
    """
    validation.require_non_negative("certified_elevation_mm", certified_elevation_mm)
    validation.require_non_negative("base_flood_elevation_mm", base_flood_elevation_mm)
    return certified_elevation_mm - base_flood_elevation_mm


def scour_depth_proxy_mm(
    flow_speed_mm_per_second: int, duration_hours: int, soil_erodibility_bp: int
) -> int:
    """Foundation scour proxy from flow speed, duration and soil type.

    Faster water running longer over more erodible soil digs
    deeper around pile foundations; the scaling puts a two-metre
    per second flow for ten hours on half-erodible soil near a
    metre of scour, the order crews inspect for after a flood.
    """
    validation.require_non_negative("flow_speed_mm_per_second", flow_speed_mm_per_second)
    validation.require_non_negative("duration_hours", duration_hours)
    validation.require_bp("soil_erodibility_bp", soil_erodibility_bp)
    return flow_speed_mm_per_second * duration_hours * soil_erodibility_bp // 100_000


def flood_warning_lead_time_minutes(
    upstream_distance_km: int, flood_wave_speed_km_per_hour: int
) -> int:
    """Minutes before an upstream flood wave reaches the plant.

    Distance over wave speed, in minutes and rounded up, is the
    window crews have to stow trackers and isolate equipment; a
    gauge at the plant itself gives no lead time at all.
    """
    validation.require_non_negative("upstream_distance_km", upstream_distance_km)
    validation.require_positive("flood_wave_speed_km_per_hour", flood_wave_speed_km_per_hour)
    return validation.ceil_div(upstream_distance_km * 60, flood_wave_speed_km_per_hour)


def flood_recovery_cost_cents(
    damaged_modules: int,
    replacement_cents_per_module: int,
    downtime_days: int,
    lost_revenue_cents_per_day: int,
) -> int:
    """Total recovery bill: hardware replacement plus lost generation.

    Module replacement and the revenue lost while the plant is
    down are separate costs that both land after a flood, so the
    recovery figure carries both rather than hardware alone.
    """
    validation.require_non_negative("damaged_modules", damaged_modules)
    validation.require_non_negative("replacement_cents_per_module", replacement_cents_per_module)
    validation.require_non_negative("downtime_days", downtime_days)
    validation.require_non_negative("lost_revenue_cents_per_day", lost_revenue_cents_per_day)
    hardware = damaged_modules * replacement_cents_per_module
    return hardware + downtime_days * lost_revenue_cents_per_day
