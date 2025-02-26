"""Drone workflows: weather limits, coverage and defect closure.

A flight in wind beyond the stated limit is aborted, not flown;
a survey delivers only at full stated coverage with its critical
defects actioned; imagery sends only with a checksum to verify.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow

WIND_LIMIT_MS_X10 = 100
MINIMUM_COVERAGE_BP = 9500


def fly_drone(engine: engine.Engine, flight_id: str, actor: str) -> store.Row:
    """Fly a planned flight inside its wind limit and duration."""
    with workflow.guarded(engine, actor, "ops.write") as actor:
        flight = workflow.fetch_in_state(
            engine, "drone_flight", flight_id, "planned", "flight_not_planned"
        )
        if int(flight["wind_ms_x10"]) > WIND_LIMIT_MS_X10:
            raise errors.RefusalError(
                "wind_limit_exceeded",
                f"wind {flight['wind_ms_x10']} tenths m/s exceeds limit {WIND_LIMIT_MS_X10}",
            )
        if int(flight["duration_minutes"]) <= 0:
            raise errors.RefusalError("flight_no_duration", "flight states no duration")
        return engine.transition("drone_flight", flight_id, "flown", actor)


def deliver_thermography(engine: engine.Engine, survey_id: str, actor: str) -> store.Row:
    """Deliver an analysed survey at coverage, critical defects actioned."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        survey = workflow.fetch_in_state(
            engine, "thermography_survey", survey_id, "analysed", "survey_not_analysed"
        )
        if int(survey["coverage_bp"]) < MINIMUM_COVERAGE_BP:
            raise errors.RefusalError(
                "coverage_below_minimum",
                f"coverage {survey['coverage_bp']}bp below {MINIMUM_COVERAGE_BP}bp",
            )
        if int(survey["modules_scanned"]) <= 0:
            raise errors.RefusalError("survey_no_modules", "survey scanned no modules")
        open_critical = engine.store.query_one(
            "SELECT id FROM defect_finding WHERE survey_id = ? "
            "AND severity = 'critical' AND state = 'open' LIMIT 1",
            (survey_id,),
        )
        if open_critical is not None:
            raise errors.RefusalError(
                "critical_defect_open",
                f"critical defect {open_critical['id']} has no agreed action",
            )
        return engine.transition("thermography_survey", survey_id, "delivered", actor)


def resolve_defect(engine: engine.Engine, defect_id: str, actor: str) -> store.Row:
    """Resolve a defect whose action was agreed and modules counted."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        defect = workflow.fetch_in_state(
            engine, "defect_finding", defect_id, "action_agreed", "defect_not_action_agreed"
        )
        if int(defect["module_count"]) <= 0:
            raise errors.RefusalError("defect_no_modules", "defect states no modules")
        return engine.transition("defect_finding", defect_id, "resolved", actor)


def send_imagery(engine: engine.Engine, delivery_id: str, actor: str) -> store.Row:
    """Send prepared imagery with files and a checksum stated."""
    with workflow.guarded(engine, actor, "engineering.write") as actor:
        delivery = workflow.fetch_in_state(
            engine, "imagery_delivery", delivery_id, "prepared", "delivery_not_prepared"
        )
        if int(delivery["file_count"]) <= 0:
            raise errors.RefusalError("delivery_no_files", "imagery delivery states no files")
        if len(str(delivery["checksum"]).strip()) < 12:
            raise errors.RefusalError(
                "delivery_checksum_short", "imagery checksum is too short to verify"
            )
        return engine.transition("imagery_delivery", delivery_id, "sent", actor)


def hot_spot_rate_bp(hot_spots: int, modules_scanned: int) -> int | None:
    """Hot spots per scanned module in basis points; unknown if none."""
    validation.require_non_negative_fields(hot_spots=hot_spots, modules_scanned=modules_scanned)
    if hot_spots > modules_scanned:
        raise errors.RefusalError("hot_spots_exceed_modules", "hot spots exceed modules scanned")
    return validation.ratio_bp("hot_spots", hot_spots, "modules", modules_scanned)
