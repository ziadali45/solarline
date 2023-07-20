"""Commissioning test arithmetic for solar PV handovers.

Currents are milliamps, voltages millivolts, resistances milliohms or
kilohms as named, and ratios are integer basis points (bp).  A ratio
whose denominator is absent returns ``None``; failing margins stay
negative rather than being clamped to zero.
"""

from collections.abc import Sequence

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "earth_continuity_limit_milliohms",
    "handover_defect_density_bp",
    "insulation_test_pass_margin_kohms",
    "iv_curve_fill_factor_bp",
    "labelling_completeness_bp",
    "polarity_voltage_expectation_mv",
    "punch_list_closure_bp",
    "retest_interval_days",
    "string_current_balance_bp",
    "string_test_coverage_bp",
    "thermography_delta_is_adequate",
    "torque_sample_pass_rate_bp",
]


def _require_bp(field: str, value: int) -> None:
    """Refuse a commissioning rate outside the zero-to-total band."""
    require_non_negative(field, value)
    if value > 10_000:
        raise InputError("bad_value", f"{field} must not exceed 10000 bp")


def _ratio_bp(
    numerator_field: str,
    numerator: int,
    denominator_field: str,
    denominator: int,
) -> int | None:
    """Form a completion share in bp, unknown when nothing was in scope."""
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


def insulation_test_pass_margin_kohms(measured_kohms: int, minimum_kohms: int) -> int:
    """Headroom of an insulation resistance reading over its minimum.

    The margin is signed: a negative result is a failed test whose
    shortfall stays visible for the retest record.
    """
    require_non_negative("measured_kohms", measured_kohms)
    require_positive("minimum_kohms", minimum_kohms)
    return measured_kohms - minimum_kohms


def earth_continuity_limit_milliohms(
    conductor_length_m: int,
    resistance_per_metre_milliohms: int,
    termination_allowance_milliohms: int,
) -> int:
    """Acceptable earth continuity resistance for a conductor run.

    The limit grows with run length at the conductor's per-metre rate,
    plus a fixed allowance for the terminations at both ends.
    """
    require_positive("conductor_length_m", conductor_length_m)
    require_non_negative(
        "resistance_per_metre_milliohms",
        resistance_per_metre_milliohms,
    )
    require_non_negative(
        "termination_allowance_milliohms",
        termination_allowance_milliohms,
    )
    return conductor_length_m * resistance_per_metre_milliohms + termination_allowance_milliohms


def polarity_voltage_expectation_mv(
    module_count: int,
    module_voltage_mv: int,
    temperature_derate_bp: int,
) -> int:
    """Expected string voltage magnitude before a polarity check.

    Module voltages add in series, scaled down by the temperature
    derate; the sign is what the polarity test itself establishes.
    """
    require_positive("module_count", module_count)
    require_positive("module_voltage_mv", module_voltage_mv)
    _require_bp("temperature_derate_bp", temperature_derate_bp)
    series_mv = module_count * module_voltage_mv
    return series_mv * (10_000 - temperature_derate_bp) // 10_000


def string_current_balance_bp(string_currents_ma: Sequence[int]) -> int | None:
    """Weakest string current as a share of the strongest, in bp.

    A balanced array sits near 10_000 bp.  When every string reads
    zero there is no strongest string, so balance is unknown.
    """
    if not string_currents_ma:
        raise InputError("bad_value", "string_currents_ma must not be empty")
    for current_ma in string_currents_ma:
        require_non_negative("string_current_ma", current_ma)
    strongest_ma = max(string_currents_ma)
    if strongest_ma == 0:
        return None
    return min(string_currents_ma) * 10_000 // strongest_ma


def iv_curve_fill_factor_bp(
    max_power_w: int,
    open_circuit_voltage_mv: int,
    short_circuit_current_ma: int,
) -> int | None:
    """Fill factor: maximum power over the Voc by Isc rectangle, in bp.

    Millivolts times milliamps are microwatts, so watts are scaled by
    a million before the ratio.  A factor above 10_000 bp is physically
    impossible and refused as a measurement error.
    """
    require_non_negative("max_power_w", max_power_w)
    require_non_negative("open_circuit_voltage_mv", open_circuit_voltage_mv)
    require_non_negative("short_circuit_current_ma", short_circuit_current_ma)
    rectangle_microwatts = open_circuit_voltage_mv * short_circuit_current_ma
    if rectangle_microwatts == 0:
        if max_power_w > 0:
            raise InputError(
                "bad_value",
                "max_power_w given without voltage and current",
            )
        return None
    max_power_microwatts = max_power_w * 1_000_000
    if max_power_microwatts > rectangle_microwatts:
        raise InputError("bad_value", "fill factor must not exceed 10000 bp")
    return max_power_microwatts * 10_000 // rectangle_microwatts


def thermography_delta_is_adequate(
    measured_delta_centidegrees: int,
    limit_centidegrees: int,
) -> bool:
    """Whether a thermal hotspot rise stays within its allowed delta.

    Temperatures are centidegrees so fractional degree rises stay exact
    integers; a rise exactly at the limit still passes.
    """
    require_non_negative("measured_delta_centidegrees", measured_delta_centidegrees)
    require_non_negative("limit_centidegrees", limit_centidegrees)
    return measured_delta_centidegrees <= limit_centidegrees


def torque_sample_pass_rate_bp(passed_samples: int, sampled_connections: int) -> int | None:
    """Share of sampled bolted connections found at specified torque.

    Sampling nothing leaves the rate unknown, not perfect, so an empty
    torque audit cannot sign off a mounting structure.
    """
    return _ratio_bp(
        "passed_samples",
        passed_samples,
        "sampled_connections",
        sampled_connections,
    )


def labelling_completeness_bp(labelled_items: int, total_items: int) -> int | None:
    """Share of required labels actually fitted at handover, in bp.

    Counted against every label the design calls for, including the
    ones on equipment that was awkward to reach.
    """
    return _ratio_bp("labelled_items", labelled_items, "total_items", total_items)


def handover_defect_density_bp(defects_found: int, inspected_items: int) -> int | None:
    """Defects per inspected item expressed in bp of one defect each.

    Several defects on one item push the density past 10_000 bp, which
    is allowed: it signals concentrated rework, not bad arithmetic.
    """
    require_non_negative("defects_found", defects_found)
    require_non_negative("inspected_items", inspected_items)
    if inspected_items == 0:
        if defects_found > 0:
            raise InputError(
                "bad_value",
                "defects_found given without inspected items",
            )
        return None
    return defects_found * 10_000 // inspected_items


def punch_list_closure_bp(closed_items: int, total_items: int) -> int | None:
    """Share of punch-list items closed and verified, in bp.

    An empty punch list returns unknown rather than a fabricated full
    closure, keeping a clean handover distinguishable from no list.
    """
    return _ratio_bp("closed_items", closed_items, "total_items", total_items)


def string_test_coverage_bp(tested_strings: int, total_strings: int) -> int | None:
    """Share of installed strings that received a commissioning test.

    Coverage is judged against the as-built string count, so strings
    added late in construction still owe a test record.
    """
    return _ratio_bp("tested_strings", tested_strings, "total_strings", total_strings)


def retest_interval_days(base_interval_days: int, defect_rate_bp: int) -> int:
    """Days until retest, shortened in proportion to the defect rate.

    Stated model: the base interval scales down linearly with the bp
    defect rate, reaching zero -- retest immediately -- when every
    inspected item carried a defect.
    """
    require_positive("base_interval_days", base_interval_days)
    _require_bp("defect_rate_bp", defect_rate_bp)
    return base_interval_days * (10_000 - defect_rate_bp) // 10_000
