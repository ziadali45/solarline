"""Hail impact, stow and claim arithmetic in exact integer units.

Stone diameters, ratings and widths are whole millimetres, fall speed
is metres per second, tracker angles are degrees, durations are
seconds or days as named, energy proxies are unitless indices, money
is integer cents and shares are basis points (bp, 10_000 bp is 100%).
Power figures elsewhere in Solarline are watts and watt-hours; no
hail figure here needs them, so none is invented.  Every result is
reproducible by hand from the stated model.  A ratio whose
denominator is absent returns ``None`` -- unknown -- rather than a
fabricated zero.  Margins, reserves and net benefits stay signed: a
stone above the module rating, or netting that costs more than the
damage it avoids, is a real negative answer, never floored at zero.
Out-of-band readings are refused with a typed error, never clamped.
"""

from __future__ import annotations

from solarline import validation

# Typed refusals and shared exact-integer guards, as elsewhere.
from solarline.errors import InputError

__all__ = [
    "deductible_after_hail_cents",
    "hail_claim_reserve_cents",
    "hail_impact_energy_index",
    "hail_inspection_sample_modules",
    "hail_loss_bp",
    "hail_netting_cost_benefit_cents",
    "hail_size_class",
    "module_hail_rating_margin_bp",
    "panel_crack_probability_proxy_bp",
    "storm_return_period_years",
    "tracker_stow_angle_benefit_bp",
    "tracker_stow_time_seconds",
]

_MAX_STONE_MM = 150
_MAX_FALL_SPEED_M_PER_S = 60
_MAX_TRACKER_TRAVEL_DEGREES = 90


def hail_impact_energy_index(stone_diameter_mm: int, fall_speed_m_per_s: int) -> int:
    """Kinetic-energy proxy scaling with stone volume and speed squared.

    Mass grows with the cube of diameter, so doubling the stone at
    the same fall speed multiplies the index eightfold; the divisor
    keeps ordinary storms in a readable range without rounding
    small stones away to nothing at realistic speeds.
    """
    validation.require_range("stone_diameter_mm", stone_diameter_mm, 0, _MAX_STONE_MM)
    validation.require_range("fall_speed_m_per_s", fall_speed_m_per_s, 0, _MAX_FALL_SPEED_M_PER_S)
    return stone_diameter_mm**3 * fall_speed_m_per_s**2 // 1_000


def module_hail_rating_margin_bp(rated_diameter_mm: int, stone_diameter_mm: int) -> int:
    """Headroom of the module hail rating over the stone, signed.

    Positive means the rating covers the stone with that share of
    the rated diameter to spare; negative means the stone exceeds
    the rating by that share, which is reported, not hidden.
    """
    validation.require_positive("rated_diameter_mm", rated_diameter_mm)
    validation.require_range("stone_diameter_mm", stone_diameter_mm, 0, _MAX_STONE_MM)
    return (rated_diameter_mm - stone_diameter_mm) * validation.FULL_BP // rated_diameter_mm


def hail_loss_bp(damaged_modules: int, total_modules: int) -> int | None:
    """Damaged share of the array in bp, unknown for an empty array.

    An array with no modules has no loss share to state, so the
    answer is ``None``; more damaged modules than exist is a
    contradiction and is refused rather than capped at 100%.
    """
    return validation.ratio_bp("damaged_modules", damaged_modules, "total_modules", total_modules)


def tracker_stow_angle_benefit_bp(stow_angle_degrees: int, max_reduction_bp: int) -> int:
    """Exposure reduction earned by stowing a tracker off horizontal.

    The benefit grows linearly with stow angle up to the stated
    maximum reduction at vertical, where the module face presents
    the least area to falling stones; flat earns nothing.
    """
    validation.require_range(
        "stow_angle_degrees", stow_angle_degrees, 0, _MAX_TRACKER_TRAVEL_DEGREES
    )
    validation.require_bp("max_reduction_bp", max_reduction_bp)
    return max_reduction_bp * stow_angle_degrees // _MAX_TRACKER_TRAVEL_DEGREES


def hail_claim_reserve_cents(
    expected_damage_cents: int, confidence_bp: int, deductible_cents: int
) -> int:
    """Reserve to hold against a hail claim, after the deductible.

    Only the confidence-weighted share of expected damage is
    reserved, and the deductible the owner absorbs comes off the
    top; a small expected loss under a large deductible leaves a
    negative reserve, signalling no insurer money is expected.
    """
    validation.require_non_negative("expected_damage_cents", expected_damage_cents)
    validation.require_bp("confidence_bp", confidence_bp)
    validation.require_non_negative("deductible_cents", deductible_cents)
    return expected_damage_cents * confidence_bp // validation.FULL_BP - deductible_cents


def panel_crack_probability_proxy_bp(stone_diameter_mm: int, rated_diameter_mm: int) -> int:
    """Crack likelihood proxy rising smoothly through the rating point.

    The squared-diameter share puts a stone exactly at the rating
    at 5_000 bp, small stones near zero and oversize stones
    approaching but never reaching certainty, mirroring how glass
    failure odds saturate rather than step at the test diameter.
    """
    validation.require_range("stone_diameter_mm", stone_diameter_mm, 0, _MAX_STONE_MM)
    validation.require_positive("rated_diameter_mm", rated_diameter_mm)
    stone_sq = stone_diameter_mm * stone_diameter_mm
    return validation.FULL_BP * stone_sq // (stone_sq + rated_diameter_mm * rated_diameter_mm)


def hail_netting_cost_benefit_cents(
    avoided_damage_cents_per_year: int, netting_cost_cents: int, service_years: int
) -> int:
    """Lifetime avoided damage less the installed netting cost, signed.

    Netting pays for itself only when the damage it prevents over
    its service life exceeds its cost; a negative result says the
    premium-style spend is not recovered and is kept visible.
    """
    validation.require_non_negative("avoided_damage_cents_per_year", avoided_damage_cents_per_year)
    validation.require_non_negative("netting_cost_cents", netting_cost_cents)
    validation.require_positive("service_years", service_years)
    return avoided_damage_cents_per_year * service_years - netting_cost_cents


def storm_return_period_years(storms_observed: int, observation_years: int) -> int | None:
    """Mean years between damaging hailstorms in the observed record.

    With no storm on record the return period is unknown, not
    infinite or zero, so ``None`` is returned; storms claimed over
    zero observation years contradict each other and are refused.
    Partial years round up, never understating the interval.
    """
    validation.require_non_negative("storms_observed", storms_observed)
    validation.require_non_negative("observation_years", observation_years)
    if storms_observed == 0:
        return None
    if observation_years == 0:
        raise InputError("bad_value", "storms_observed requires observation_years")
    return validation.ceil_div(observation_years, storms_observed)


def deductible_after_hail_cents(insured_value_cents: int, deductible_bp: int) -> int:
    """Owner's hail deductible as a share of the insured array value.

    Percentage deductibles scale with the sum insured, so a larger
    plant carries a larger first loss; the figure is the exact
    share, not capped at any particular claim amount.
    """
    validation.require_non_negative("insured_value_cents", insured_value_cents)
    validation.require_bp("deductible_bp", deductible_bp)
    return insured_value_cents * deductible_bp // validation.FULL_BP


def hail_inspection_sample_modules(total_modules: int, sample_bp: int, minimum_sample: int) -> int:
    """Modules to inspect after a storm, honouring a minimum sample.

    The sampled share rounds up so the inspected fraction is never
    below the stated rate, and small arrays still get the minimum
    hands-on check; a minimum above the array size is refused.
    """
    validation.require_non_negative("total_modules", total_modules)
    validation.require_bp("sample_bp", sample_bp)
    validation.require_non_negative("minimum_sample", minimum_sample)
    if minimum_sample > total_modules:
        raise InputError("bad_value", "minimum_sample must not exceed total_modules")
    sampled = validation.ceil_div(total_modules * sample_bp, validation.FULL_BP)
    return max(sampled, minimum_sample)


def tracker_stow_time_seconds(
    angle_to_travel_degrees: int, slew_rate_degrees_per_minute: int
) -> int:
    """Seconds a tracker needs to reach its hail-stow position.

    Warning lead time must cover this travel before stones arrive,
    so partial seconds round up; a tracker already stowed needs no
    time however slow its drive, and a stopped drive is refused.
    """
    validation.require_range(
        "angle_to_travel_degrees", angle_to_travel_degrees, 0, _MAX_TRACKER_TRAVEL_DEGREES
    )
    validation.require_positive("slew_rate_degrees_per_minute", slew_rate_degrees_per_minute)
    return validation.ceil_div(angle_to_travel_degrees * 60, slew_rate_degrees_per_minute)


def hail_size_class(stone_diameter_mm: int) -> str:
    """Plain-language size class for a measured hailstone diameter.

    Bands follow the diameters crews report against: pea, marble,
    quarter and golf-ball scale stones, with anything at or beyond
    50 mm called giant because module ratings rarely cover it.
    """
    validation.require_range("stone_diameter_mm", stone_diameter_mm, 0, _MAX_STONE_MM)
    if stone_diameter_mm == 0:
        return "none"
    if stone_diameter_mm < 10:
        return "pea"
    if stone_diameter_mm < 20:
        return "marble"
    if stone_diameter_mm < 30:
        return "quarter"
    if stone_diameter_mm < 50:
        return "golf_ball"
    return "giant"
