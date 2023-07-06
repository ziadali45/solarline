"""Electrical protection sizing and adequacy arithmetic for PV installations.

All quantities are exact integers: amperes, volts, milliohms, joules and
basis points (bp, where 10_000 bp is 100%).  No result is silently clamped;
a physically impossible or out-of-range input raises a typed error instead.
"""

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "arc_fault_energy_joules",
    "breaker_size_a",
    "combiner_box_loading_bp",
    "conductor_ampacity_margin_bp",
    "earth_fault_loop_impedance_limit_milliohms",
    "fuse_coordination_ratio_bp",
    "insulation_resistance_minimum_kiloohms",
    "lightning_risk_index",
    "polarity_test_expected_voltage_v",
    "rcd_trip_threshold_adequate",
    "string_fuse_count_needed",
    "surge_arrester_rating_margin_bp",
]

_STANDARD_BREAKER_SIZES_A = (
    6,
    10,
    16,
    20,
    25,
    32,
    40,
    50,
    63,
    80,
    100,
    125,
    160,
    200,
    250,
    315,
    400,
    500,
    630,
)


def _ceil_div(numerator: int, denominator: int) -> int:
    """Return the smallest integer not below the exact quotient."""
    return -(-numerator // denominator)


def _require_bp(value: int, field: str, maximum: int = 10_000) -> None:
    """Refuse a basis-point figure outside its stated admissible band."""
    require_non_negative(field, value)
    if value > maximum:
        raise InputError("bad_value", f"{field} must not exceed {maximum} bp")


def breaker_size_a(continuous_current_a: int) -> int:
    """Pick the smallest standard breaker covering 125% of a continuous load.

    The 125% factor is applied with ceiling division before the standard
    size ladder is consulted, so a load needing 21.25 A lands on 25 A.
    """
    require_positive("continuous_current_a", continuous_current_a)
    required_a = _ceil_div(continuous_current_a * 125, 100)
    for size_a in _STANDARD_BREAKER_SIZES_A:
        if size_a >= required_a:
            return size_a
    raise InputError(
        "bad_value",
        f"continuous_current_a {continuous_current_a} exceeds the largest standard breaker",
    )


def conductor_ampacity_margin_bp(ampacity_a: int, load_a: int) -> int:
    """Express spare conductor capacity as a share of its rated ampacity.

    A negative result is returned, not hidden, when the load already
    exceeds the conductor rating; that sign is the overload signal.
    """
    require_positive("ampacity_a", ampacity_a)
    require_non_negative("load_a", load_a)
    return (ampacity_a - load_a) * 10_000 // ampacity_a


def earth_fault_loop_impedance_limit_milliohms(
    supply_voltage_v: int,
    device_rating_a: int,
    trip_multiple: int,
) -> int:
    """Bound loop impedance so fault current reaches the magnetic trip band.

    The device is assumed to disconnect instantly at ``trip_multiple``
    times its rating, so the ceiling is voltage divided by that current.
    """
    require_positive("supply_voltage_v", supply_voltage_v)
    require_positive("device_rating_a", device_rating_a)
    require_positive("trip_multiple", trip_multiple)
    if trip_multiple > 20:
        raise InputError("bad_value", "trip_multiple must not exceed 20")
    return supply_voltage_v * 1_000 // (device_rating_a * trip_multiple)


def rcd_trip_threshold_adequate(rated_residual_ma: int, measured_trip_ma: int) -> bool:
    """Judge an RCD against the band between half and full rated residual.

    Tripping below half rating indicates nuisance sensitivity; failing to
    trip by full rating indicates the device cannot be relied upon.
    """
    require_positive("rated_residual_ma", rated_residual_ma)
    require_positive("measured_trip_ma", measured_trip_ma)
    if rated_residual_ma > 1_000:
        raise InputError("bad_value", "rated_residual_ma must not exceed 1000 mA")
    return rated_residual_ma // 2 <= measured_trip_ma <= rated_residual_ma


def surge_arrester_rating_margin_bp(arrester_uc_v: int, max_system_voltage_v: int) -> int:
    """Measure headroom between arrester continuous rating and system peak.

    The margin is relative to the highest voltage the system can present,
    and goes negative when the arrester is under-rated for that voltage.
    """
    require_positive("arrester_uc_v", arrester_uc_v)
    require_positive("max_system_voltage_v", max_system_voltage_v)
    return (arrester_uc_v - max_system_voltage_v) * 10_000 // max_system_voltage_v


def fuse_coordination_ratio_bp(upstream_rating_a: int, downstream_rating_a: int) -> int:
    """Compare an upstream fuse rating against the device it backs up.

    Selectivity studies read this ratio directly: values near or below
    10_000 bp mean the two devices are too close to coordinate reliably.
    """
    require_positive("upstream_rating_a", upstream_rating_a)
    require_positive("downstream_rating_a", downstream_rating_a)
    return upstream_rating_a * 10_000 // downstream_rating_a


def arc_fault_energy_joules(arc_voltage_v: int, arc_current_a: int, duration_ms: int) -> int:
    """Integrate a rectangular arc-power pulse over its clearing time.

    Voltage and current are treated as constant for the stated duration,
    which is the conservative envelope used for incident-energy screening.
    """
    require_positive("arc_voltage_v", arc_voltage_v)
    require_positive("arc_current_a", arc_current_a)
    require_positive("duration_ms", duration_ms)
    return arc_voltage_v * arc_current_a * duration_ms // 1_000


def insulation_resistance_minimum_kiloohms(system_voltage_v: int) -> int:
    """Return the acceptance floor for insulation testing at a system voltage.

    Bands follow the usual commissioning thresholds: 250 kohm up to
    120 V, 500 kohm up to 500 V, and 1_000 kohm above that, to 1_500 V.
    """
    require_positive("system_voltage_v", system_voltage_v)
    if system_voltage_v > 1_500:
        raise InputError("bad_value", "system_voltage_v must not exceed 1500 V")
    if system_voltage_v <= 120:
        return 250
    if system_voltage_v <= 500:
        return 500
    return 1_000


def polarity_test_expected_voltage_v(
    module_count: int,
    module_voc_v: int,
    temperature_derate_bp: int,
) -> int:
    """Predict open-circuit string voltage after a temperature derate.

    A polarity check compares the meter reading against this figure; a
    reading near its negative indicates reversed string leads.
    """
    require_positive("module_count", module_count)
    require_positive("module_voc_v", module_voc_v)
    _require_bp(temperature_derate_bp, "temperature_derate_bp", maximum=5_000)
    return module_count * module_voc_v * (10_000 - temperature_derate_bp) // 10_000


def string_fuse_count_needed(
    parallel_strings: int,
    module_max_series_fuse_a: int,
    string_short_circuit_a: int,
) -> int:
    """Decide whether backfeed from sibling strings forces per-string fuses.

    When the remaining strings can drive more than the module series-fuse
    rating into a faulted string, every string is fused; otherwise none.
    """
    require_positive("parallel_strings", parallel_strings)
    require_positive("module_max_series_fuse_a", module_max_series_fuse_a)
    require_positive("string_short_circuit_a", string_short_circuit_a)
    backfeed_a = (parallel_strings - 1) * string_short_circuit_a
    if backfeed_a <= module_max_series_fuse_a:
        return 0
    return parallel_strings


def combiner_box_loading_bp(connected_current_a: int, busbar_rating_a: int) -> int:
    """State how much of a combiner busbar rating the strings already use.

    Values above 10_000 bp are reported as-is so an overloaded box is
    visible in the number rather than masked by a cap.
    """
    require_non_negative("connected_current_a", connected_current_a)
    require_positive("busbar_rating_a", busbar_rating_a)
    return connected_current_a * 10_000 // busbar_rating_a


def lightning_risk_index(
    ground_flash_density_per_km2_year_x10: int,
    exposed_area_m2: int,
    structure_height_m: int,
) -> int:
    """Score strike exposure from flash density, footprint and height.

    Density is supplied in tenths of a flash per square kilometre per
    year; the index scales linearly in each factor for ranking sites.
    """
    require_non_negative("ground_flash_density_per_km2_year_x10", ground_flash_density_per_km2_year_x10)
    require_positive("exposed_area_m2", exposed_area_m2)
    require_positive("structure_height_m", structure_height_m)
    if ground_flash_density_per_km2_year_x10 > 1_000:
        raise InputError(
            "bad_value",
            "ground_flash_density_per_km2_year_x10 must not exceed 1000",
        )
    if structure_height_m > 200:
        raise InputError("bad_value", "structure_height_m must not exceed 200 m")
    return ground_flash_density_per_km2_year_x10 * exposed_area_m2 * structure_height_m // 10_000
