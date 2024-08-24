"""Training, certification and competency arithmetic, exact integers.

People, skills, certificates and sessions are whole counts; course
time is whole minutes; money is integer cents; pass and coverage
rates are basis points (bp, 10_000 bp is 100%).  Days are counted
from a stated epoch day, so a horizon is a signed difference and an
already-expired certificate reports negative days, not zero.  A rate
over nobody trained or nothing required is ``None`` (unknown), and
more skills held than the role requires is a surplus, not an error.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "average_score_bp",
    "certificates_expiring_share_bp",
    "competency_gap_count",
    "coverage_gap_bp",
    "days_to_expiry",
    "overdue_certificate_share_bp",
    "pass_rate_bp",
    "qualified_share_bp",
    "refresher_days_needed",
    "refresher_load_minutes",
    "sessions_needed",
    "skill_coverage_bp",
    "training_cost_per_learner_cents",
    "weighted_competency_score_bp",
]


def pass_rate_bp(passed: int, sat_exam: int) -> int | None:
    """Share of candidates who sat the exam and passed it."""
    return validation.ratio_bp("passed", passed, "sat_exam", sat_exam)


def certificates_expiring_share_bp(expiring_soon: int, total_certificates: int) -> int | None:
    """Share of live certificates inside their renewal horizon."""
    return validation.ratio_bp(
        "expiring_soon", expiring_soon, "total_certificates", total_certificates
    )


def days_to_expiry(expiry_day: int, today_day: int) -> int:
    """Signed days until expiry; negative means already lapsed."""
    validation.require_non_negative("expiry_day", expiry_day)
    validation.require_non_negative("today_day", today_day)
    return expiry_day - today_day


def skill_coverage_bp(held_skills: int, required_skills: int) -> int | None:
    """Required skills the team actually holds, as a share.

    Holding more than required is capped by refusal rather than
    reported above 100%: coverage is of the requirement, and extra
    skills belong in a different count.
    """
    return validation.ratio_bp("held_skills", held_skills, "required_skills", required_skills)


def refresher_load_minutes(learners: int, minutes_per_learner: int) -> int:
    """Total seat time a refresher round will consume, in minutes."""
    validation.require_non_negative("learners", learners)
    validation.require_non_negative("minutes_per_learner", minutes_per_learner)
    return learners * minutes_per_learner


def competency_gap_count(required_skills: int, held_skills: int) -> int:
    """Signed skill shortfall; negative is a surplus beyond the role."""
    validation.require_non_negative("required_skills", required_skills)
    validation.require_non_negative("held_skills", held_skills)
    return required_skills - held_skills


def training_cost_per_learner_cents(course_cost_cents: int, learners: int) -> int | None:
    """Course spend spread over the people who took it."""
    validation.require_non_negative("course_cost_cents", course_cost_cents)
    validation.require_non_negative("learners", learners)
    if learners == 0:
        return None
    return course_cost_cents // learners


def overdue_certificate_share_bp(overdue: int, total_certificates: int) -> int | None:
    """Share of certificates already past their expiry date."""
    return validation.ratio_bp("overdue", overdue, "total_certificates", total_certificates)


def sessions_needed(learners: int, seats_per_session: int) -> int:
    """Sessions to seat everyone, rounded up; a part-full one still runs.

    A room seating nobody is refused rather than dividing by it.
    """
    validation.require_non_negative("learners", learners)
    validation.require_range("seats_per_session", seats_per_session, 1, 500)
    return validation.ceil_div(learners, seats_per_session)


def average_score_bp(total_score_bp: int, learners: int) -> int | None:
    """Mean exam score in bp, from the sum of individual bp scores.

    A sum above a perfect score for every learner contradicts
    itself and is refused instead of averaging above 100%.
    """
    validation.require_non_negative("total_score_bp", total_score_bp)
    validation.require_non_negative("learners", learners)
    if total_score_bp > learners * validation.FULL_BP:
        raise InputError("bad_value", "total_score_bp exceeds a perfect score per learner")
    if learners == 0:
        return None
    return total_score_bp // learners


def coverage_gap_bp(actual_coverage_bp: int, target_coverage_bp: int) -> int:
    """Signed distance from the coverage target; negative is short."""
    validation.require_bp("actual_coverage_bp", actual_coverage_bp)
    validation.require_bp("target_coverage_bp", target_coverage_bp)
    return actual_coverage_bp - target_coverage_bp


def refresher_days_needed(total_minutes: int, minutes_per_day: int) -> int:
    """Training days the refresher load occupies, rounded up.

    A training day holds at most a day's minutes; more is refused.
    """
    validation.require_non_negative("total_minutes", total_minutes)
    validation.require_range("minutes_per_day", minutes_per_day, 1, 1_440)
    return validation.ceil_div(total_minutes, minutes_per_day)


def qualified_share_bp(qualified_staff: int, total_staff: int) -> int | None:
    """Share of staff holding every certificate their role demands."""
    return validation.ratio_bp("qualified_staff", qualified_staff, "total_staff", total_staff)


def weighted_competency_score_bp(coverage_bp: int, pass_bp: int, currency_bp: int) -> int:
    """Competency score: coverage 40%, pass rate and currency 30% each.

    Currency is the share of certificates still in date, so a team
    that passed once and let it lapse scores below one that kept up.
    """
    validation.require_bp("coverage_bp", coverage_bp)
    validation.require_bp("pass_bp", pass_bp)
    validation.require_bp("currency_bp", currency_bp)
    return (4 * coverage_bp + 3 * pass_bp + 3 * currency_bp) // 10
