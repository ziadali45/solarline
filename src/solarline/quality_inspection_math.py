"""Inspection, yield and rework arithmetic, in exact integers.

Units, defects and samples are whole counts; money is integer
cents; time is whole minutes (inspection effort per unit is stated
in thousandths of a minute); rates are basis points (bp, 10_000 bp
is 100%).  Defects may outnumber units -- one panel can carry two
faults -- so defect density is not capped at 100%, while a share of
inspected units that contradicts its own total is refused.  A rate
over nothing inspected is ``None`` (unknown), never a clean zero.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "defect_rate_bp",
    "defects_per_thousand_units",
    "escape_rate_bp",
    "expected_escapes",
    "first_pass_yield_bp",
    "inspection_cost_per_unit_cents",
    "inspection_minutes_for_batch",
    "rework_cost_cents",
    "rework_share_bp",
    "sample_size_for_batch",
    "sampling_share_bp",
    "scrap_value_cents",
    "weighted_quality_score_bp",
    "yield_gap_bp",
]


def defect_rate_bp(defective_units: int, inspected_units: int) -> int | None:
    """Share of inspected units found defective, however many faults."""
    return validation.ratio_bp(
        "defective_units", defective_units, "inspected_units", inspected_units
    )


def first_pass_yield_bp(passed_first_time: int, inspected_units: int) -> int | None:
    """Share passing inspection with no rework visit in between."""
    return validation.ratio_bp(
        "passed_first_time", passed_first_time, "inspected_units", inspected_units
    )


def sampling_share_bp(sampled_units: int, batch_units: int) -> int | None:
    """Share of the batch actually put under the inspector's eye."""
    return validation.ratio_bp("sampled_units", sampled_units, "batch_units", batch_units)


def rework_cost_cents(rework_minutes: int, hourly_rate_cents: int) -> int:
    """Labour cost of putting faulty work right, at the hourly rate."""
    validation.require_non_negative("rework_minutes", rework_minutes)
    validation.require_non_negative("hourly_rate_cents", hourly_rate_cents)
    return rework_minutes * hourly_rate_cents // 60


def escape_rate_bp(escaped_defects: int, total_defects: int) -> int | None:
    """Share of all defects that slipped past inspection to the field."""
    return validation.ratio_bp("escaped_defects", escaped_defects, "total_defects", total_defects)


def defects_per_thousand_units(defects: int, units: int) -> int | None:
    """Fault density per thousand units; may exceed a thousand."""
    validation.require_non_negative("defects", defects)
    validation.require_non_negative("units", units)
    if units == 0:
        return None
    return defects * 1_000 // units


def inspection_cost_per_unit_cents(inspection_cents: int, units: int) -> int | None:
    """What looking at each unit cost, spread over units looked at."""
    validation.require_non_negative("inspection_cents", inspection_cents)
    validation.require_non_negative("units", units)
    return None if units == 0 else inspection_cents // units


def rework_share_bp(reworked_units: int, inspected_units: int) -> int | None:
    """Share of inspected units sent back for another pass."""
    return validation.ratio_bp("reworked_units", reworked_units, "inspected_units", inspected_units)


def sample_size_for_batch(batch_units: int, sampling_bp: int) -> int:
    """Units to sample at the stated share, rounded up, never under.

    A sampling share of zero samples nothing on purpose and is
    refused: that is a decision to not inspect, not a sample size.
    """
    validation.require_non_negative("batch_units", batch_units)
    validation.require_bp("sampling_bp", sampling_bp)
    if sampling_bp == 0:
        raise InputError("bad_value", "sampling_bp must be positive")
    return validation.ceil_div(batch_units * sampling_bp, validation.FULL_BP)


def yield_gap_bp(actual_yield_bp: int, target_yield_bp: int) -> int:
    """Signed distance from the yield target; negative is short."""
    validation.require_bp("actual_yield_bp", actual_yield_bp)
    validation.require_bp("target_yield_bp", target_yield_bp)
    return actual_yield_bp - target_yield_bp


def scrap_value_cents(scrapped_units: int, unit_cost_cents: int) -> int:
    """Sunk material value in units written off rather than reworked."""
    validation.require_non_negative("scrapped_units", scrapped_units)
    validation.require_non_negative("unit_cost_cents", unit_cost_cents)
    return scrapped_units * unit_cost_cents


def weighted_quality_score_bp(first_pass_bp: int, escape_bp: int, rework_bp: int) -> int:
    """Quality score: first pass 60%, escapes and rework 20% each.

    Escape and rework shares enter inverted, so a spotless line
    keeps both fifths and a leaky one forfeits them.
    """
    validation.require_bp("first_pass_bp", first_pass_bp)
    validation.require_bp("escape_bp", escape_bp)
    validation.require_bp("rework_bp", rework_bp)
    clean_bp = validation.FULL_BP - escape_bp
    untouched_bp = validation.FULL_BP - rework_bp
    return (6 * first_pass_bp + 2 * clean_bp + 2 * untouched_bp) // 10


def expected_escapes(batch_units: int, defect_bp: int, detection_bp: int) -> int:
    """Defective units expected to leave, given how much inspection catches."""
    validation.require_non_negative("batch_units", batch_units)
    validation.require_bp("defect_bp", defect_bp)
    validation.require_bp("detection_bp", detection_bp)
    undetected_bp = validation.FULL_BP - detection_bp
    return batch_units * defect_bp * undetected_bp // (validation.FULL_BP * validation.FULL_BP)


def inspection_minutes_for_batch(units: int, minutes_per_unit_milli: int) -> int:
    """Inspector minutes for a batch at a per-unit effort in milli-minutes."""
    validation.require_non_negative("units", units)
    validation.require_non_negative("minutes_per_unit_milli", minutes_per_unit_milli)
    return units * minutes_per_unit_milli // 1_000
