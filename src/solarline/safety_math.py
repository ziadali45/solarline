"""Site safety arithmetic for solar PV installation and maintenance.

Distances are millimetres, ratios are integer basis points (bp) and
durations are whole days or minutes as named.  Stated models are
spelled out in each docstring; they support planning arithmetic and
do not replace the site's own risk assessment.
"""

from math import isqrt

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "arc_flash_boundary_mm",
    "electrical_safe_distance_mm",
    "fall_clearance_mm",
    "heat_stress_work_rest_bp",
    "incident_rate_per_100k_hours",
    "ladder_angle_is_adequate",
    "manual_handling_load_index_bp",
    "near_miss_ratio_bp",
    "permit_validity_overlap_days",
    "ppe_inspection_days_remaining",
    "rescue_kit_completeness_bp",
    "training_expiry_days_remaining",
]


def _ratio_bp(
    numerator_field: str,
    numerator: int,
    denominator_field: str,
    denominator: int,
) -> int | None:
    """Form a safety share in bp, unknown when the total is absent."""
    require_non_negative(numerator_field, numerator)
    require_non_negative(denominator_field, denominator)
    if numerator > denominator:
        raise InputError(
            "bad_value",
            f"{numerator_field} must not exceed {denominator_field}",
        )
    if denominator == 0:
        return None
    return numerator * 10_000 // denominator


def fall_clearance_mm(
    lanyard_length_mm: int,
    deceleration_distance_mm: int,
    harness_stretch_mm: int,
    safety_margin_mm: int,
) -> int:
    """Clearance needed below an anchor so a fall arrests above ground.

    Lanyard length, deceleration travel and harness stretch all extend
    the fall, and the safety margin is added on top, never absorbed.
    """
    require_positive("lanyard_length_mm", lanyard_length_mm)
    require_non_negative("deceleration_distance_mm", deceleration_distance_mm)
    require_non_negative("harness_stretch_mm", harness_stretch_mm)
    require_non_negative("safety_margin_mm", safety_margin_mm)
    return lanyard_length_mm + deceleration_distance_mm + harness_stretch_mm + safety_margin_mm


def ladder_angle_is_adequate(
    angle_degrees: int,
    minimum_degrees: int,
    maximum_degrees: int,
) -> bool:
    """Whether a ladder pitch sits inside the permitted angle band.

    All angles must be physical ladder pitches between zero and ninety
    degrees, and an inverted band is refused as bad input.
    """
    require_non_negative("angle_degrees", angle_degrees)
    require_non_negative("minimum_degrees", minimum_degrees)
    require_non_negative("maximum_degrees", maximum_degrees)
    if angle_degrees > 90 or minimum_degrees > 90 or maximum_degrees > 90:
        raise InputError("bad_value", "ladder angles must not exceed 90 degrees")
    if minimum_degrees > maximum_degrees:
        raise InputError(
            "bad_value",
            "minimum_degrees must not exceed maximum_degrees",
        )
    return minimum_degrees <= angle_degrees <= maximum_degrees


def electrical_safe_distance_mm(voltage_volts: int) -> int:
    """Approach distance for a voltage under stated planning tiers.

    Stated model: up to 50 V needs no added distance, then 500 mm to
    1000 V, 1000 mm to 11000 V, 2000 mm to 33000 V and 3000 mm to
    132000 V; higher voltages are refused as out of scope.
    """
    require_non_negative("voltage_volts", voltage_volts)
    if voltage_volts <= 50:
        return 0
    if voltage_volts <= 1000:
        return 500
    if voltage_volts <= 11_000:
        return 1000
    if voltage_volts <= 33_000:
        return 2000
    if voltage_volts <= 132_000:
        return 3000
    raise InputError("bad_value", "voltage_volts above 132000 is out of scope")


def arc_flash_boundary_mm(reference_boundary_mm: int, incident_energy_ratio_bp: int) -> int:
    """Arc-flash boundary scaled from a reference by incident energy.

    Stated model: the boundary grows with the square root of the
    incident-energy ratio in bp, computed exactly with ``isqrt`` on
    the squared reference distance.
    """
    require_positive("reference_boundary_mm", reference_boundary_mm)
    require_non_negative("incident_energy_ratio_bp", incident_energy_ratio_bp)
    scaled_square = reference_boundary_mm**2 * incident_energy_ratio_bp // 10_000
    return isqrt(scaled_square)


def ppe_inspection_days_remaining(interval_days: int, days_since_inspection: int) -> int:
    """Days until PPE inspection is due, negative once overdue.

    The overdue magnitude stays visible so the most overdue kit can be
    pulled from service first.
    """
    require_positive("interval_days", interval_days)
    require_non_negative("days_since_inspection", days_since_inspection)
    return interval_days - days_since_inspection


def incident_rate_per_100k_hours(incident_count: int, hours_worked: int) -> int | None:
    """Recordable incidents per hundred thousand hours worked.

    The rate truncates to whole incidents; no hours worked leaves it
    unknown, while incidents without hours are refused as inconsistent.
    """
    require_non_negative("incident_count", incident_count)
    require_non_negative("hours_worked", hours_worked)
    if hours_worked == 0:
        if incident_count > 0:
            raise InputError("bad_value", "incident_count given without hours worked")
        return None
    return incident_count * 100_000 // hours_worked


def near_miss_ratio_bp(near_misses: int, total_events: int) -> int | None:
    """Share of safety events that were near misses rather than harm.

    A high share means reporting is catching hazards early; no events
    at all leaves the ratio unknown instead of flattering.
    """
    return _ratio_bp("near_misses", near_misses, "total_events", total_events)


def training_expiry_days_remaining(validity_days: int, days_since_training: int) -> int:
    """Days of training validity left, negative once expired.

    Expiry is signed so a roster can be sorted by who lapsed longest
    ago when refresher places are allocated.
    """
    require_positive("validity_days", validity_days)
    require_non_negative("days_since_training", days_since_training)
    return validity_days - days_since_training


def permit_validity_overlap_days(
    first_start_day: int,
    first_end_day: int,
    second_start_day: int,
    second_end_day: int,
) -> int:
    """Whole days two permits are simultaneously valid, inclusive.

    Both end days count, so permits touching on one shared day overlap
    by one; disjoint permits overlap by zero.
    """
    require_non_negative("first_start_day", first_start_day)
    require_non_negative("first_end_day", first_end_day)
    require_non_negative("second_start_day", second_start_day)
    require_non_negative("second_end_day", second_end_day)
    if first_start_day > first_end_day:
        raise InputError("bad_value", "first_start_day must not exceed first_end_day")
    if second_start_day > second_end_day:
        raise InputError(
            "bad_value",
            "second_start_day must not exceed second_end_day",
        )
    overlap_start = max(first_start_day, second_start_day)
    overlap_end = min(first_end_day, second_end_day)
    if overlap_end < overlap_start:
        return 0
    return overlap_end - overlap_start + 1


def rescue_kit_completeness_bp(present_items: int, required_items: int) -> int | None:
    """Share of required rescue-kit items present and in date, in bp.

    Counted against the full kit list; an undefined kit returns unknown
    rather than a completeness nobody specified.
    """
    return _ratio_bp("present_items", present_items, "required_items", required_items)


def heat_stress_work_rest_bp(work_minutes: int, rest_minutes: int) -> int | None:
    """Work share of a heat-stress work-rest cycle, in bp.

    The complement is the rest share.  A cycle with neither work nor
    rest defined returns unknown rather than zero work.
    """
    require_non_negative("work_minutes", work_minutes)
    require_non_negative("rest_minutes", rest_minutes)
    cycle_minutes = work_minutes + rest_minutes
    if cycle_minutes == 0:
        return None
    return work_minutes * 10_000 // cycle_minutes


def manual_handling_load_index_bp(load_kg: int, recommended_limit_kg: int) -> int:
    """Handled load as a share of the recommended limit, in bp.

    Loads above the limit exceed 10_000 bp and are reported as-is, so
    an overloaded lift cannot hide behind a capped index.
    """
    require_non_negative("load_kg", load_kg)
    require_positive("recommended_limit_kg", recommended_limit_kg)
    return load_kg * 10_000 // recommended_limit_kg
