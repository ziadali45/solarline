"""Operations reporting books: crews, projects and assignments."""

from __future__ import annotations

from typing import Any

from solarline.errors import InputError
from solarline.reliability_math import age_days, ageing_bucket
from solarline.store import Store
from solarline.validation import parse_date

Book = dict[str, Any]


def crew_book(store: Store, as_of: str) -> Book:
    """Crew capacity and booked assignment load at the as-of date."""
    day = parse_date("as_of", as_of)
    crews = store.query(
        """
        SELECT c.id AS crew_id, c.name, c.specialism, c.size, c.state,
               COUNT(a.id) AS assignments
        FROM crew c
        LEFT JOIN assignment a
          ON a.crew_id = c.id AND a.state IN ('booked', 'on_site')
        GROUP BY c.id ORDER BY c.name
        """
    )
    active = store.aggregate(
        "SELECT COALESCE(SUM(size), 0) AS people FROM crew WHERE state = 'active'"
    )
    return {
        "as_of": day,
        "crews": crews,
        "active_people": int(active.get("people") or 0),
    }


def project_book(store: Store, as_of: str) -> Book:
    """Project pipeline: capacity, budget and progress by state."""
    day = parse_date("as_of", as_of)
    by_state = store.query(
        """
        SELECT state, COUNT(*) AS projects,
               COALESCE(SUM(capacity_w), 0) AS capacity_w,
               COALESCE(SUM(budget_cents), 0) AS budget_cents,
               COALESCE(AVG(progress_bp), 0) AS avg_progress_bp
        FROM project WHERE state != 'cancelled'
        GROUP BY state ORDER BY state
        """
    )
    overdue = store.query(
        "SELECT id, site_id, planned_finish, progress_bp FROM project "
        "WHERE state NOT IN ('complete', 'cancelled') AND planned_finish < ? "
        "ORDER BY planned_finish",
        (day,),
    )
    return {"as_of": day, "by_state": by_state, "overdue_projects": overdue}


def billing_book(store: Store, as_of: str) -> Book:
    """Receivables: invoiced, received and overdue by customer kind."""
    day = parse_date("as_of", as_of)
    by_kind = store.query(
        """
        SELECT c.kind, COUNT(i.id) AS invoices,
               COALESCE(SUM(i.total_cents), 0) AS invoiced_cents
        FROM customer c
        LEFT JOIN invoice i ON i.customer_id = c.id AND i.state != 'void'
        GROUP BY c.kind ORDER BY c.kind
        """
    )
    received = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS cents FROM payment WHERE state = 'cleared'"
    )
    overdue = store.aggregate(
        "SELECT COUNT(*) AS n, COALESCE(SUM(total_cents), 0) AS cents "
        "FROM invoice WHERE state IN ('issued', 'part_paid', 'overdue') AND due_on < ?",
        (day,),
    )
    return {
        "as_of": day,
        "invoiced_by_customer_kind": by_kind,
        "received_cents": int(received.get("cents") or 0),
        "overdue_invoices": int(overdue.get("n") or 0),
        "overdue_cents": int(overdue.get("cents") or 0),
    }


def metering_book(store: Store, as_of: str) -> Book:
    """Metered energy by channel and quality at the as-of date."""
    day = parse_date("as_of", as_of)
    channels = store.query(
        """
        SELECT channel, quality, COUNT(*) AS readings,
               COALESCE(SUM(energy_wh), 0) AS energy_wh
        FROM meter_reading
        WHERE state IN ('recorded', 'verified') AND reading_on <= ?
        GROUP BY channel, quality ORDER BY channel, quality
        """,
        (day,),
    )
    imports = store.query(
        "SELECT state, COUNT(*) AS imports, "
        "COALESCE(SUM(rows_received), 0) AS rows_received, "
        "COALESCE(SUM(rows_accepted), 0) AS rows_accepted "
        "FROM telemetry_import GROUP BY state ORDER BY state"
    )
    return {"as_of": day, "by_channel_quality": channels, "telemetry_imports": imports}


def quote_book(store: Store, as_of: str) -> Book:
    """Quote pipeline: counts and value by state, win rate unknown-safe."""
    day = parse_date("as_of", as_of)
    by_state = store.query(
        "SELECT state, COUNT(*) AS quotes, "
        "COALESCE(SUM(total_cents), 0) AS total_cents "
        "FROM quote GROUP BY state ORDER BY state"
    )
    decided = store.aggregate(
        "SELECT SUM(CASE WHEN state = 'accepted' THEN 1 ELSE 0 END) AS won, "
        "SUM(CASE WHEN state IN ('accepted', 'rejected') THEN 1 ELSE 0 END) AS decided "
        "FROM quote"
    )
    won = int(decided.get("won") or 0)
    total = int(decided.get("decided") or 0)
    expiring = store.query(
        "SELECT id, customer_id, valid_until, total_cents FROM quote "
        "WHERE state = 'sent' AND valid_until <= ? ORDER BY valid_until",
        (day,),
    )
    return {
        "as_of": day,
        "by_state": by_state,
        "win_rate_bp": (won * 10000 // total) if total else None,
        "expiring_quotes": expiring,
    }


def maintenance_due_book(store: Store, as_of: str) -> Book:
    """Maintenance plans due within thirty days of the as-of date."""
    day = parse_date("as_of", as_of)
    due = store.query(
        "SELECT id, site_id, kind, next_due_on, visit_price_cents "
        "FROM maintenance_plan "
        "WHERE state = 'active' AND next_due_on <= date(?, '+30 days') "
        "ORDER BY next_due_on",
        (day,),
    )
    overdue = [row for row in due if str(row["next_due_on"]) < day]
    return {
        "as_of": day,
        "due_within_30_days": due,
        "overdue": overdue,
        "due_value_cents": sum(int(row["visit_price_cents"]) for row in due),
    }


def fault_age_book(store: Store, as_of: str) -> Book:
    """Open faults by severity with oldest age in days."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT severity, COUNT(*) AS open_faults, "
        "CAST(julianday(?) - julianday(MIN(reported_on)) AS INTEGER) AS oldest_days "
        "FROM fault_ticket "
        "WHERE state IN ('open', 'triaged', 'in_progress') "
        "GROUP BY severity ORDER BY severity",
        (day,),
    )
    return {"as_of": day, "by_severity": rows}


def supplier_book(store: Store, as_of: str) -> Book:
    """Supplier exposure: approved credit and open order value."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT s.id AS supplier_id, s.name, s.category, s.on_time_bp,
               s.credit_limit_cents,
               COALESCE(SUM(CASE WHEN o.state IN
                   ('sent', 'acknowledged', 'part_received')
                   THEN o.total_cents ELSE 0 END), 0) AS open_order_cents
        FROM supplier s
        LEFT JOIN purchase_order o ON o.supplier_id = s.id
        WHERE s.state = 'approved'
        GROUP BY s.id ORDER BY s.name
        """
    )
    for row in rows:
        limit = int(row["credit_limit_cents"])
        row["credit_used_bp"] = int(row["open_order_cents"]) * 10000 // limit if limit else None
    return {"as_of": day, "suppliers": rows}


def contract_expiry_book(store: Store, as_of: str) -> Book:
    """Active contracts expiring within ninety days, fee at risk."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT id, customer_id, site_id, tier, ends_on, annual_fee_cents "
        "FROM service_contract "
        "WHERE state = 'active' AND ends_on <= date(?, '+90 days') "
        "ORDER BY ends_on",
        (day,),
    )
    return {
        "as_of": day,
        "expiring": rows,
        "fee_at_risk_cents": sum(int(row["annual_fee_cents"]) for row in rows),
    }


def training_book(store: Store, as_of: str) -> Book:
    """Training currency by course: verified, expiring and expired."""
    day = parse_date("as_of", as_of)
    by_course = store.query(
        "SELECT course, state, COUNT(*) AS records "
        "FROM training_record GROUP BY course, state ORDER BY course, state"
    )
    expiring = store.query(
        "SELECT id, staff_id, course, expires_on FROM training_record "
        "WHERE state = 'verified' AND expires_on <= date(?, '+60 days') "
        "ORDER BY expires_on",
        (day,),
    )
    return {"as_of": day, "by_course_state": by_course, "expiring": expiring}


def incident_book(store: Store, as_of: str) -> Book:
    """Incident load by kind and severity, open and closed."""
    day = parse_date("as_of", as_of)
    by_kind = store.query(
        "SELECT kind, severity, state, COUNT(*) AS incidents, "
        "COALESCE(SUM(lost_days), 0) AS lost_days "
        "FROM incident_report GROUP BY kind, severity, state "
        "ORDER BY kind, severity, state"
    )
    open_rows = store.aggregate(
        "SELECT COUNT(*) AS n FROM incident_report "
        "WHERE state IN ('reported', 'investigating', 'actions_open')"
    )
    return {
        "as_of": day,
        "by_kind_severity_state": by_kind,
        "open_incidents": int(open_rows.get("n") or 0),
    }


def alert_book(store: Store, as_of: str) -> Book:
    """Monitoring alerts by kind and state with lost yield."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT kind, state, COUNT(*) AS alerts, "
        "COALESCE(SUM(lost_yield_wh), 0) AS lost_yield_wh "
        "FROM monitoring_alert GROUP BY kind, state ORDER BY kind, state"
    )
    open_rows = store.aggregate(
        "SELECT COUNT(*) AS n FROM monitoring_alert WHERE state != 'cleared'"
    )
    return {"as_of": day, "by_kind_state": rows, "open_alerts": int(open_rows.get("n") or 0)}


def document_book(store: Store, as_of: str) -> Book:
    """Documents by kind and state, with filed count."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT kind, state, COUNT(*) AS documents "
        "FROM document GROUP BY kind, state ORDER BY kind, state"
    )
    filed = store.aggregate("SELECT COUNT(*) AS n FROM document WHERE state = 'filed'")
    return {"as_of": day, "by_kind_state": rows, "filed": int(filed.get("n") or 0)}


def task_book(store: Store, as_of: str) -> Book:
    """Open tasks by priority with overdue count."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT priority, state, COUNT(*) AS tasks "
        "FROM task WHERE state IN ('open', 'doing') "
        "GROUP BY priority, state ORDER BY priority, state"
    )
    overdue = store.aggregate(
        "SELECT COUNT(*) AS n FROM task WHERE state IN ('open', 'doing') AND due_on < ?",
        (day,),
    )
    return {"as_of": day, "by_priority_state": rows, "overdue": int(overdue.get("n") or 0)}


def permit_book(store: Store, as_of: str) -> Book:
    """Permits by kind and state with expiring approved count."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT kind, state, COUNT(*) AS permits, "
        "COALESCE(SUM(fee_cents), 0) AS fee_cents "
        "FROM permit GROUP BY kind, state ORDER BY kind, state"
    )
    expiring = store.aggregate(
        "SELECT COUNT(*) AS n FROM permit "
        "WHERE state = 'approved' AND expires_on IS NOT NULL "
        "AND expires_on <= date(?, '+90 days')",
        (day,),
    )
    return {"as_of": day, "by_kind_state": rows, "expiring": int(expiring.get("n") or 0)}


def customer_book(store: Store, as_of: str) -> Book:
    """Customers by kind and state with credit exposure."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT kind, state, COUNT(*) AS customers, "
        "COALESCE(SUM(credit_limit_cents), 0) AS credit_limit_cents "
        "FROM customer GROUP BY kind, state ORDER BY kind, state"
    )
    sites = store.aggregate("SELECT COUNT(*) AS n FROM site")
    return {"as_of": day, "by_kind_state": rows, "sites": int(sites.get("n") or 0)}


def staff_book(store: Store, as_of: str) -> Book:
    """Staff by role and state, with verified training holders."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT role, state, COUNT(*) AS staff FROM staff GROUP BY role, state ORDER BY role, state"
    )
    trained = store.aggregate(
        "SELECT COUNT(DISTINCT staff_id) AS n FROM training_record WHERE state = 'verified'"
    )
    return {"as_of": day, "by_role_state": rows, "trained_staff": int(trained.get("n") or 0)}


_CATALOG_QUERIES = {
    "panels": (
        "SELECT COUNT(*) AS models, "
        "COALESCE(MIN(unit_price_cents), 0) AS min_price_cents, "
        "COALESCE(MAX(unit_price_cents), 0) AS max_price_cents "
        "FROM panel_model WHERE state IN ('listed', 'preferred')"
    ),
    "inverters": (
        "SELECT COUNT(*) AS models, "
        "COALESCE(MIN(unit_price_cents), 0) AS min_price_cents, "
        "COALESCE(MAX(unit_price_cents), 0) AS max_price_cents "
        "FROM inverter_model WHERE state IN ('listed', 'preferred')"
    ),
    "batteries": (
        "SELECT COUNT(*) AS models, "
        "COALESCE(MIN(unit_price_cents), 0) AS min_price_cents, "
        "COALESCE(MAX(unit_price_cents), 0) AS max_price_cents "
        "FROM battery_model WHERE state IN ('listed', 'preferred')"
    ),
}


def catalog_book(store: Store, as_of: str) -> Book:
    """Equipment catalog: listed models by family with price span."""
    day = parse_date("as_of", as_of)
    families = {label: store.aggregate(sql) for label, sql in _CATALOG_QUERIES.items()}
    return {"as_of": day, "families": families}


def ageing_book(store: Store, as_of: str) -> Book:
    """Open invoice totals by ageing bucket at the as-of date."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT due_on, total_cents FROM invoice WHERE state IN ('issued', 'part_paid', 'overdue')"
    )
    buckets: dict[str, dict[str, int]] = {}
    for row in rows:
        bucket = ageing_bucket(age_days(str(row["due_on"]), day))
        entry = buckets.setdefault(bucket, {"invoices": 0, "total_cents": 0})
        entry["invoices"] += 1
        entry["total_cents"] += int(row["total_cents"])
    return {"as_of": day, "buckets": buckets}


def export_book(store: Store, export_price_cents_per_kwh: int = 8) -> Book:
    """Exported energy and its value at a stated feed-in price."""
    if export_price_cents_per_kwh < 0:
        raise InputError("bad_value", "export price must not be negative")
    rows = store.query(
        """
        SELECT site_id, COALESCE(SUM(energy_wh), 0) AS export_wh
        FROM meter_reading
        WHERE channel = 'export' AND state IN ('recorded', 'verified')
        GROUP BY site_id ORDER BY site_id
        """
    )
    for row in rows:
        row["revenue_cents"] = int(row["export_wh"]) * export_price_cents_per_kwh // 1000
    total_wh = sum(int(row["export_wh"]) for row in rows)
    return {
        "export_price_cents_per_kwh": export_price_cents_per_kwh,
        "sites": rows,
        "total_export_wh": total_wh,
        "total_revenue_cents": total_wh * export_price_cents_per_kwh // 1000,
    }


def maintenance_book(store: Store, as_of: str) -> Book:
    day = parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT kind, COUNT(*) AS plans,
               SUM(CASE WHEN next_due_on <= ? THEN 1 ELSE 0 END) AS due,
               COALESCE(SUM(visit_price_cents), 0) AS visit_value_cents
        FROM maintenance_plan WHERE state = 'active'
        GROUP BY kind ORDER BY kind
        """,
        (day,),
    )
    visits = store.query("SELECT state, COUNT(*) AS visits FROM maintenance_visit GROUP BY state")
    return {"as_of": day, "plans_by_kind": rows, "visits_by_state": visits}


def asset_book(store: Store) -> Book:
    rows = store.query(
        """
        SELECT kind, state, COUNT(*) AS assets,
               COALESCE(SUM(capacity_w), 0) AS capacity_w
        FROM installed_asset GROUP BY kind, state ORDER BY kind, state
        """
    )
    alerts = store.query(
        "SELECT kind, COUNT(*) AS alerts, "
        "COALESCE(SUM(lost_yield_wh), 0) AS lost_yield_wh "
        "FROM monitoring_alert WHERE state != 'cleared' GROUP BY kind"
    )
    return {"assets": rows, "open_alerts": alerts}


def survey_book(store: Store, as_of: str) -> Book:
    """Surveys by structure and state, with shading exposure."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT structure, state, COUNT(*) AS surveys, "
        "COALESCE(AVG(shading_loss_bp), 0) AS avg_shading_loss_bp "
        "FROM survey GROUP BY structure, state ORDER BY structure, state"
    )
    return {"as_of": day, "by_structure_state": rows}


def grid_book(store: Store, as_of: str) -> Book:
    """Grid connections by type and state, export capacity total."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT connection_type, state, COUNT(*) AS connections, "
        "COALESCE(SUM(export_limit_w), 0) AS export_limit_w, "
        "COALESCE(SUM(connection_fee_cents), 0) AS connection_fee_cents "
        "FROM grid_connection GROUP BY connection_type, state "
        "ORDER BY connection_type, state"
    )
    return {"as_of": day, "by_type_state": rows}


def rma_book(store: Store, as_of: str) -> Book:
    """Returns by warranty component and state, claim value open."""
    day = parse_date("as_of", as_of)
    rows = store.query(
        "SELECT w.component, r.state, COUNT(*) AS returns, "
        "COALESCE(SUM(r.claim_value_cents), 0) AS claim_value_cents "
        "FROM rma r JOIN warranty w ON w.id = r.warranty_id "
        "GROUP BY w.component, r.state ORDER BY w.component, r.state"
    )
    open_rows = store.aggregate(
        "SELECT COUNT(*) AS n, COALESCE(SUM(claim_value_cents), 0) AS cents "
        "FROM rma WHERE state IN ('raised', 'approved', 'shipped')"
    )
    return {
        "as_of": day,
        "by_component_state": rows,
        "open_returns": int(open_rows.get("n") or 0),
        "open_claim_cents": int(open_rows.get("cents") or 0),
    }


def safety_book(store: Store, as_of: str) -> Book:
    """Open incidents, expiring training and overdue PPE inspections."""
    day = parse_date("as_of", as_of)
    incidents = store.query(
        """
        SELECT kind, severity, COUNT(*) AS incidents,
               COALESCE(SUM(lost_days), 0) AS lost_days
        FROM incident_report
        WHERE state IN ('reported', 'investigating', 'actions_open')
        GROUP BY kind, severity ORDER BY kind, severity
        """
    )
    training = store.aggregate(
        "SELECT COUNT(*) AS expiring FROM training_record "
        "WHERE state = 'verified' AND expires_on <= ?",
        (day,),
    )
    ppe = store.aggregate(
        "SELECT COUNT(*) AS overdue FROM ppe_item "
        "WHERE state = 'issued' AND inspection_due_on <= ?",
        (day,),
    )
    talks = store.aggregate(
        "SELECT COUNT(*) AS held, COALESCE(SUM(attendees), 0) AS attendees "
        "FROM toolbox_talk WHERE state = 'held'"
    )
    return {
        "as_of": day,
        "open_incidents": incidents,
        "training_expiring_by": int(training.get("expiring") or 0),
        "ppe_inspections_overdue": int(ppe.get("overdue") or 0),
        "toolbox_talks_held": int(talks.get("held") or 0),
        "toolbox_attendees": int(talks.get("attendees") or 0),
    }
