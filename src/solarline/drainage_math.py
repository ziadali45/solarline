"""Drainage arithmetic: runoff and attenuation, exact integers.

Rainfall depth over impermeable area is a volume; attenuation must
hold the design event less what the discharge limit releases while
it falls.  Volumes are whole cubic metres rounded up, because a
fraction of a cubic metre still floods.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "attenuation_shortfall_m3",
    "discharge_volume_m3",
    "required_attenuation_m3",
    "runoff_volume_m3",
]


def runoff_volume_m3(impermeable_area_m2: int, design_rainfall_mm: int) -> int:
    """Runoff volume of the design event, rounded up to whole m3."""
    validation.require_non_negative_fields(
        impermeable_area_m2=impermeable_area_m2,
        design_rainfall_mm=design_rainfall_mm,
    )
    litres = impermeable_area_m2 * design_rainfall_mm
    return -(-litres // 1000)


def discharge_volume_m3(discharge_limit_lps: int, storm_duration_minutes: int) -> int:
    """Volume the discharge limit releases during the storm, whole m3."""
    validation.require_non_negative_fields(
        discharge_limit_lps=discharge_limit_lps,
        storm_duration_minutes=storm_duration_minutes,
    )
    litres = discharge_limit_lps * storm_duration_minutes * 60
    return litres // 1000


def required_attenuation_m3(
    impermeable_area_m2: int,
    design_rainfall_mm: int,
    discharge_limit_lps: int,
    storm_duration_minutes: int,
) -> int:
    """Attenuation the design event needs beyond permitted discharge."""
    runoff = runoff_volume_m3(impermeable_area_m2, design_rainfall_mm)
    discharge = discharge_volume_m3(discharge_limit_lps, storm_duration_minutes)
    return max(0, runoff - discharge)


def attenuation_shortfall_m3(provided_m3: int, required_m3: int) -> int:
    """Cubic metres short of requirement; surplus is not negative."""
    validation.require_non_negative_fields(provided_m3=provided_m3, required_m3=required_m3)
    return max(0, required_m3 - provided_m3)
