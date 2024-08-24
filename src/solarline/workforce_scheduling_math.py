"""Crew scheduling and roster arithmetic, in exact integers.

Time is whole minutes, money is integer cents, shares are basis
points (bp, 10_000 bp is 100%) and jobs or crew-days are whole
counts; jobs per crew-day are reported in thousandths so a part-time
crew is not rounded up to a whole job.  Division truncates toward
zero.  A share or rate with nobody rostered returns ``None``
(unknown) rather than a fabricated zero, and minutes that contradict
the shift they were worked in are refused, never clamped to fit.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "absence_rate_bp",
    "available_crew_minutes",
    "backlog_days",
    "crew_utilisation_bp",
    "crews_needed",
    "idle_minutes",
    "jobs_per_crew_day_milli",
    "labour_cost_per_job_cents",
    "overtime_premium_cents",
    "overtime_share_bp",
    "schedule_adherence_bp",
    "travel_share_bp",
    "utilisation_gap_bp",
    "weighted_roster_score_bp",
]


def crew_utilisation_bp(billable_minutes: int, rostered_minutes: int) -> int | None:
    """Billable share of the minutes crews were rostered for."""
    return validation.ratio_bp(
        "billable_minutes", billable_minutes, "rostered_minutes", rostered_minutes
    )


def overtime_share_bp(overtime_minutes: int, worked_minutes: int) -> int | None:
    """Overtime as a share of all minutes actually worked."""
    return validation.ratio_bp(
        "overtime_minutes", overtime_minutes, "worked_minutes", worked_minutes
    )


def travel_share_bp(travel_minutes: int, shift_minutes: int) -> int | None:
    """Driving time as a share of the shift that contained it."""
    return validation.ratio_bp("travel_minutes", travel_minutes, "shift_minutes", shift_minutes)


def jobs_per_crew_day_milli(jobs: int, crew_days: int) -> int | None:
    """Jobs finished per crew-day, in thousandths of a job.

    Unknown when no crew-day was worked; a crew that never went out
    has no productivity figure, good or bad.
    """
    validation.require_non_negative("jobs", jobs)
    validation.require_non_negative("crew_days", crew_days)
    if crew_days == 0:
        return None
    return jobs * 1_000 // crew_days


def backlog_days(backlog_jobs: int, jobs_per_day: int) -> int:
    """Whole days to clear the backlog at the stated daily rate.

    Rounded up: a part-finished final day still needs a crew out.
    A zero daily rate never clears anything, so it is refused.
    """
    validation.require_non_negative("backlog_jobs", backlog_jobs)
    validation.require_positive("jobs_per_day", jobs_per_day)
    return validation.ceil_div(backlog_jobs, jobs_per_day)


def overtime_premium_cents(overtime_minutes: int, hourly_rate_cents: int, premium_bp: int) -> int:
    """Premium part only of overtime pay, above the plain hourly rate."""
    validation.require_non_negative("overtime_minutes", overtime_minutes)
    validation.require_non_negative("hourly_rate_cents", hourly_rate_cents)
    validation.require_bp("premium_bp", premium_bp)
    return overtime_minutes * hourly_rate_cents * premium_bp // (60 * validation.FULL_BP)


def available_crew_minutes(crew_size: int, shift_minutes: int, absence_bp: int) -> int:
    """Rostered minutes left after the expected absence share.

    A shift is at most a day long; a longer figure is a data error,
    not a long shift, and is refused as such.
    """
    validation.require_non_negative("crew_size", crew_size)
    validation.require_range("shift_minutes", shift_minutes, 1, 1_440)
    validation.require_bp("absence_bp", absence_bp)
    return crew_size * shift_minutes * (validation.FULL_BP - absence_bp) // validation.FULL_BP


def idle_minutes(rostered_minutes: int, billable_minutes: int, travel_minutes: int) -> int:
    """Rostered minutes neither billable nor spent travelling.

    Billable plus travel beyond the roster contradicts itself, so it
    is refused instead of reporting negative idleness.
    """
    validation.require_non_negative("rostered_minutes", rostered_minutes)
    validation.require_non_negative("billable_minutes", billable_minutes)
    validation.require_non_negative("travel_minutes", travel_minutes)
    if billable_minutes + travel_minutes > rostered_minutes:
        raise InputError("bad_value", "billable plus travel must not exceed rostered")
    return rostered_minutes - billable_minutes - travel_minutes


def crews_needed(job_minutes: int, minutes_per_crew_day: int) -> int:
    """Crews for one day to cover the job minutes, rounded up."""
    validation.require_non_negative("job_minutes", job_minutes)
    validation.require_positive("minutes_per_crew_day", minutes_per_crew_day)
    return validation.ceil_div(job_minutes, minutes_per_crew_day)


def schedule_adherence_bp(on_time_jobs: int, scheduled_jobs: int) -> int | None:
    """Share of scheduled jobs that started inside their window."""
    return validation.ratio_bp("on_time_jobs", on_time_jobs, "scheduled_jobs", scheduled_jobs)


def absence_rate_bp(absent_days: int, rostered_days: int) -> int | None:
    """Absent days as a share of the days people were rostered."""
    return validation.ratio_bp("absent_days", absent_days, "rostered_days", rostered_days)


def labour_cost_per_job_cents(labour_cents: int, jobs: int) -> int | None:
    """Labour spend spread over finished jobs; unknown with none."""
    validation.require_non_negative("labour_cents", labour_cents)
    validation.require_non_negative("jobs", jobs)
    return None if jobs == 0 else labour_cents // jobs


def utilisation_gap_bp(actual_bp: int, target_bp: int) -> int:
    """Signed distance from the utilisation target; negative is short."""
    validation.require_bp("actual_bp", actual_bp)
    validation.require_bp("target_bp", target_bp)
    return actual_bp - target_bp


def weighted_roster_score_bp(utilisation_bp: int, adherence_bp: int, absence_bp: int) -> int:
    """Roster score: utilisation half, adherence 40%, attendance 10%.

    Absence enters inverted, so a fully attended roster earns the
    whole attendance tenth and a fully absent one earns none of it.
    """
    validation.require_bp("utilisation_bp", utilisation_bp)
    validation.require_bp("adherence_bp", adherence_bp)
    validation.require_bp("absence_bp", absence_bp)
    attended_bp = validation.FULL_BP - absence_bp
    return (5 * utilisation_bp + 4 * adherence_bp + attended_bp) // 10
