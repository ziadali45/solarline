"""CRM books: pipeline value, lead funnel and campaign economics."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def pipeline_book(store: store.Store, as_of: str) -> Book:
    """Open pipeline by state with probability-weighted value.

    Weighted value truncates per opportunity toward zero, the same
    convention the arithmetic modules state; won and lost deals are
    reported separately so the open figure is never inflated.
    """
    day = validation.parse_date("as_of", as_of)
    by_state = store.query(
        """
        SELECT state, COUNT(*) AS opportunities,
               COALESCE(SUM(value_cents), 0) AS value_cents,
               COALESCE(SUM(value_cents * probability_bp / 10000), 0)
                   AS weighted_value_cents,
               COALESCE(SUM(capacity_w), 0) AS capacity_w
        FROM opportunity
        GROUP BY state ORDER BY state
        """
    )
    open_totals = store.aggregate(
        "SELECT COUNT(*) AS open_count, "
        "COALESCE(SUM(value_cents), 0) AS open_value_cents, "
        "COALESCE(SUM(value_cents * probability_bp / 10000), 0) AS weighted_cents "
        "FROM opportunity WHERE state IN ('open', 'proposal', 'negotiation')"
    )
    overdue = store.query(
        "SELECT id, customer_id, value_cents, expected_close_on FROM opportunity "
        "WHERE state IN ('open', 'proposal', 'negotiation') "
        "AND expected_close_on < ? ORDER BY expected_close_on",
        (day,),
    )
    decided = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'won' THEN 1 ELSE 0 END) AS won, "
        "SUM(CASE WHEN state IN ('won', 'lost') THEN 1 ELSE 0 END) AS decided "
        "FROM opportunity"
    )
    won = validation.int_or_zero(decided, "won")
    decided_count = validation.int_or_zero(decided, "decided")
    return {
        "as_of": day,
        "by_state": by_state,
        "open_opportunities": validation.int_or_zero(open_totals, "open_count"),
        "open_value_cents": validation.int_or_zero(open_totals, "open_value_cents"),
        "weighted_value_cents": validation.int_or_zero(open_totals, "weighted_cents"),
        "overdue_close": overdue,
        "win_rate_bp": validation.ratio_bp("won", won, "decided", decided_count),
    }


def lead_funnel_book(store: store.Store, as_of: str) -> Book:
    """Leads by source and state, conversion and stale next actions."""
    day = validation.parse_date("as_of", as_of)
    by_source = store.query(
        """
        SELECT source, state, COUNT(*) AS leads,
               COALESCE(SUM(estimated_capacity_w), 0) AS capacity_w,
               COALESCE(AVG(score_bp), 0) AS average_score_bp
        FROM lead
        GROUP BY source, state ORDER BY source, state
        """
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS leads, "
        "SUM(CASE WHEN state = 'converted' THEN 1 ELSE 0 END) AS converted, "
        "SUM(CASE WHEN state IN ('converted', 'disqualified') THEN 1 ELSE 0 END) "
        "AS decided FROM lead"
    )
    stale = store.query(
        "SELECT id, contact_name, owner_id, next_action_on FROM lead "
        "WHERE state IN ('new', 'qualified', 'nurture') "
        "AND next_action_on IS NOT NULL AND next_action_on < ? "
        "ORDER BY next_action_on",
        (day,),
    )
    leads = validation.int_or_zero(totals, "leads")
    converted = validation.int_or_zero(totals, "converted")
    decided = validation.int_or_zero(totals, "decided")
    return {
        "as_of": day,
        "by_source": by_source,
        "leads": leads,
        "converted": converted,
        "conversion_rate_bp": validation.ratio_bp("converted", converted, "decided", decided),
        "stale_next_actions": stale,
    }


def campaign_book(store: store.Store, as_of: str) -> Book:
    """Campaign budget burn against target, spend never above budget."""
    day = validation.parse_date("as_of", as_of)
    campaigns = store.query(
        """
        SELECT id, name, channel, state, budget_cents, spent_cents,
               target_leads, ends_on
        FROM campaign ORDER BY ends_on, id
        """
    )
    for row in campaigns:
        budget = int(row["budget_cents"])
        spent = int(row["spent_cents"])
        row["remaining_cents"] = budget - spent
        row["burn_bp"] = validation.ratio_bp("spent_cents", spent, "budget_cents", budget)
        row["overdue"] = bool(row["state"] == "running" and str(row["ends_on"]) < day)
    totals = store.aggregate(
        "SELECT COALESCE(SUM(budget_cents), 0) AS budget_cents, "
        "COALESCE(SUM(spent_cents), 0) AS spent_cents, "
        "COALESCE(SUM(target_leads), 0) AS target_leads FROM campaign "
        "WHERE state IN ('running', 'paused')"
    )
    budget = validation.int_or_zero(totals, "budget_cents")
    spent = validation.int_or_zero(totals, "spent_cents")
    return {
        "as_of": day,
        "campaigns": campaigns,
        "live_budget_cents": budget,
        "live_spent_cents": spent,
        "live_burn_bp": spent * validation.FULL_BP // budget if budget else None,
        "live_target_leads": validation.int_or_zero(totals, "target_leads"),
    }


def activity_book(store: store.Store, as_of: str) -> Book:
    """Planned sales activities due, overdue and completed by kind."""
    day = validation.parse_date("as_of", as_of)
    by_kind = store.query(
        """
        SELECT kind, state, COUNT(*) AS activities
        FROM sales_activity
        GROUP BY kind, state ORDER BY kind, state
        """
    )
    overdue = store.query(
        "SELECT id, kind, owner_id, due_on FROM sales_activity "
        "WHERE state = 'planned' AND due_on < ? ORDER BY due_on",
        (day,),
    )
    totals = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'done' THEN 1 ELSE 0 END) AS done, "
        "SUM(CASE WHEN state IN ('done', 'cancelled') THEN 1 ELSE 0 END) "
        "AS finished FROM sales_activity"
    )
    done = validation.int_or_zero(totals, "done")
    finished = validation.int_or_zero(totals, "finished")
    return {
        "as_of": day,
        "by_kind": by_kind,
        "overdue": overdue,
        "completion_rate_bp": validation.ratio_bp("done", done, "finished", finished),
    }
