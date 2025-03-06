"""Obsolescence workflows: cover arithmetic and order deadlines.

Expected demand is installed base times failure rate times
horizon, rounded up because a fraction of an inverter cannot be
stocked.  A last-time buy orders only before the manufacturer's
last order day, and a supersession with no compatibility path
never becomes effective by assertion.
"""

from __future__ import annotations

from solarline import engine, errors, store, validation, workflow


def expected_demand(installed_base: int, annual_failure_bp: int, horizon_years: int) -> int:
    """Expected failures over the horizon, rounded up to whole units."""
    validation.require_non_negative_fields(
        installed_base=installed_base,
        annual_failure_bp=annual_failure_bp,
        horizon_years=horizon_years,
    )
    numerator = installed_base * annual_failure_bp * horizon_years
    return -(-numerator // 10_000)


def shortfall(forecast: store.Row) -> int:
    """Units short of expected demand; never negative, never hidden."""
    demand = expected_demand(
        int(forecast["installed_base"]),
        int(forecast["annual_failure_bp"]),
        int(forecast["horizon_years"]),
    )
    return max(0, demand - int(forecast["stock_on_hand"]))


def approve_last_time_buy(engine: engine.Engine, buy_id: str, actor: str) -> store.Row:
    """Approve a buy that orders before the last order day."""
    with workflow.guarded(engine, actor, "finance.manage") as actor:
        buy = workflow.fetch_in_state(
            engine, "last_time_buy", buy_id, "proposed", "buy_not_proposed"
        )
        notice = engine.store.fetch_required("obsolescence_notice", str(buy["notice_id"]))
        if str(buy["order_by_on"]) > str(notice["last_order_on"]):
            raise errors.RefusalError(
                "order_after_last_day",
                f"order by {buy['order_by_on']} after last order {notice['last_order_on']}",
            )
        if int(buy["quantity"]) <= 0 or int(buy["cover_years"]) <= 0:
            raise errors.RefusalError("buy_no_cover", "last-time buy states no quantity or cover")
        return engine.transition("last_time_buy", buy_id, "approved", actor)


def issue_spare_forecast(engine: engine.Engine, forecast_id: str, actor: str) -> store.Row:
    """Issue a forecast with a real installed base and horizon."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        forecast = workflow.fetch_in_state(
            engine, "spare_forecast", forecast_id, "draft", "forecast_not_draft"
        )
        if int(forecast["installed_base"]) <= 0 or int(forecast["horizon_years"]) <= 0:
            raise errors.RefusalError(
                "forecast_no_base", "forecast states no installed base or horizon"
            )
        return engine.transition("spare_forecast", forecast_id, "issued", actor)


def make_supersession_effective(
    engine: engine.Engine, supersession_id: str, actor: str
) -> store.Row:
    """Make a supersession effective only with a compatibility path."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        record = workflow.fetch_in_state(
            engine, "supersession", supersession_id, "approved", "supersession_not_approved"
        )
        if record["compatibility"] == "none":
            raise errors.RefusalError(
                "supersession_incompatible",
                "replacement part has no compatibility path",
            )
        if str(record["old_part_ref"]) == str(record["new_part_ref"]):
            raise errors.RefusalError("supersession_same_part", "a part does not supersede itself")
        return engine.transition("supersession", supersession_id, "effective", actor)


def action_obsolescence_notice(engine: engine.Engine, notice_id: str, actor: str) -> store.Row:
    """Action an assessed notice once a buy or supersession answers it."""
    with workflow.guarded(engine, actor, "engineering.manage") as actor:
        notice = workflow.fetch_in_state(
            engine, "obsolescence_notice", notice_id, "assessed", "notice_not_assessed"
        )
        buys = engine.store.aggregate(
            "SELECT COUNT(*) AS n FROM last_time_buy WHERE notice_id = ? "
            "AND state IN ('approved', 'ordered', 'received')",
            (notice_id,),
        )
        supersessions = engine.store.aggregate(
            "SELECT COUNT(*) AS n FROM supersession WHERE old_part_ref = ? "
            "AND state IN ('approved', 'effective')",
            (str(notice["part_ref"]),),
        )
        if not int(buys.get("n") or 0) and not int(supersessions.get("n") or 0):
            raise errors.RefusalError(
                "notice_unanswered",
                "no approved last-time buy or supersession answers this notice",
            )
        return engine.transition("obsolescence_notice", notice_id, "actioned", actor)
