"""Structured logging, optional error tracking and health probes."""

from __future__ import annotations

import contextlib
import sys
from typing import Any

import sentry_sdk
import structlog

from solarline import __version__, schema, secrets
from solarline.store import Store

log = structlog.get_logger("solarline")
_configured = False


def configure() -> None:
    """Configure logging once; Sentry only when a DSN is supplied."""
    global _configured
    if _configured:
        return
    _configured = True
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )
    dsn = secrets.sentry_dsn()
    if dsn:
        sentry_sdk.init(dsn=dsn, release=f"solarline@{__version__}")


def health(store: Store) -> dict[str, Any]:
    """Health answer that survives a broken log sink."""
    version = schema.schema_version(store)
    result: dict[str, Any] = {
        "status": "ok" if version == schema.latest_version() else "degraded",
        "version": __version__,
        "schema_version": version,
        "latest_schema_version": schema.latest_version(),
    }
    with contextlib.suppress(OSError, ValueError):
        log.info("health", **result)
    return result


def metrics(store: Store, catalog: Any) -> dict[str, Any]:
    """Operational gauges: schema, record counts and open work.

    Counts come from aggregate queries only. A figure with no
    denominator stays absent rather than reporting a fake zero ratio.
    """
    by_entity: dict[str, int] = {}
    for entity in catalog.entities():
        by_entity[entity.name] = store.count_rows(entity.table)
    open_faults = store.aggregate(
        "SELECT COUNT(*) AS n FROM fault_ticket WHERE state IN ('open', 'triaged', 'in_progress')"
    )
    overdue = store.aggregate(
        "SELECT COUNT(*) AS n, COALESCE(SUM(total_cents), 0) AS cents "
        "FROM invoice WHERE state IN ('issued', 'part_paid')"
    )
    gauges = {
        "new_leads": "SELECT COUNT(*) AS n FROM lead WHERE state = 'new'",
        "open_opportunities": (
            "SELECT COUNT(*) AS n FROM opportunity "
            "WHERE state IN ('open', 'proposal', 'negotiation')"
        ),
        "active_tariff_plans": ("SELECT COUNT(*) AS n FROM tariff_plan WHERE state = 'active'"),
        "failed_components": ("SELECT COUNT(*) AS n FROM asset_component WHERE state = 'failed'"),
        "open_commitments": (
            "SELECT COUNT(*) AS n FROM savings_commitment WHERE state = 'committed'"
        ),
        "active_communities": ("SELECT COUNT(*) AS n FROM energy_community WHERE state = 'active'"),
        "open_member_bills": (
            "SELECT COUNT(*) AS n FROM member_bill WHERE state IN ('issued', 'overdue')"
        ),
        "faulted_charge_points": ("SELECT COUNT(*) AS n FROM charge_point WHERE state = 'faulted'"),
        "open_charging_sessions": (
            "SELECT COUNT(*) AS n FROM charging_session WHERE state = 'open'"
        ),
    }
    gauge_values = {name: int(store.aggregate(sql).get("n") or 0) for name, sql in gauges.items()}
    generation = store.aggregate(
        "SELECT COALESCE(SUM(energy_wh), 0) AS wh FROM meter_reading "
        "WHERE channel = 'generation' AND state IN ('recorded', 'verified')"
    )
    return {
        "schema_version": schema.schema_version(store),
        "latest_schema_version": schema.latest_version(),
        "records_by_entity": by_entity,
        "records_total": sum(by_entity.values()),
        "open_fault_tickets": int(open_faults.get("n") or 0),
        "unpaid_invoices": int(overdue.get("n") or 0),
        "unpaid_invoice_cents": int(overdue.get("cents") or 0),
        "generation_wh_total": int(generation.get("wh") or 0),
        **gauge_values,
    }


def render_prometheus(values: dict[str, Any]) -> str:
    """Render gauges in Prometheus text exposition format."""
    lines = [
        "# HELP solarline_schema_version Applied schema version.",
        "# TYPE solarline_schema_version gauge",
        f"solarline_schema_version {values['schema_version']}",
        "# HELP solarline_records_total Records across all entities.",
        "# TYPE solarline_records_total gauge",
        f"solarline_records_total {values['records_total']}",
        "# HELP solarline_records Records by entity.",
        "# TYPE solarline_records gauge",
    ]
    for name in sorted(values["records_by_entity"]):
        lines.append(f'solarline_records{{entity="{name}"}} {values["records_by_entity"][name]}')
    for key in (
        "open_fault_tickets",
        "unpaid_invoices",
        "unpaid_invoice_cents",
        "generation_wh_total",
        "new_leads",
        "open_opportunities",
        "active_tariff_plans",
        "failed_components",
        "open_commitments",
        "active_communities",
        "open_member_bills",
        "faulted_charge_points",
        "open_charging_sessions",
    ):
        lines.append(f"# TYPE solarline_{key} gauge")
        lines.append(f"solarline_{key} {values[key]}")
    return "\n".join(lines) + "\n"
