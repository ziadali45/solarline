"""Thin CLI generated from the catalog: parse, call, format.

Exit codes: 0 answered, 1 negative or partial answer, 2 unusable
input or environment. ``--json`` switches every answer to JSON.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from solarline import (
    __version__,
    audit,
    backup,
    checks,
    diagnostics,
    observability,
    permissions,
    reports,
    schema,
    services,
    services_contracts,
    services_design,
    services_dispatch,
    services_procurement,
    services_returns,
    services_safety,
    transfer,
)
from solarline.catalog import build_catalog
from solarline.declarations import Entity
from solarline.engine import Engine
from solarline.errors import DomainError, InputError
from solarline.store import Row, Store


def _field_option(field_name: str) -> str:
    return "--" + field_name.replace("_", "-")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="solarline", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--db", default=os.environ.get("SOLARLINE_DB", "solarline.db"))
    parser.add_argument("--actor", default=os.environ.get("SOLARLINE_ACTOR"))
    parser.add_argument("--json", action="store_true", help="emit JSON")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="create or migrate the database")
    sub.add_parser("health", help="report database and schema health")
    sub.add_parser("healthcheck", help="container healthcheck probe (health alias)")
    sub.add_parser("metrics", help="operational gauges, Prometheus text or JSON")

    audit_parser = sub.add_parser("audit", help="show the audit trail")
    audit_parser.add_argument("--entity")
    audit_parser.add_argument("--record")
    audit_parser.add_argument("--limit", type=int, default=50)

    report_parser = sub.add_parser("report", help="run a reporting book")
    report_parser.add_argument("name", choices=reports.REPORTS)
    report_parser.add_argument("--as-of", default="9999-12-31")

    search_parser = sub.add_parser("search", help="literal search over summaries")
    search_parser.add_argument("text")
    search_parser.add_argument("--limit", type=int, default=20)

    backup_parser = sub.add_parser("backup", help="create a database backup")
    backup_parser.add_argument("destination")
    restore_parser = sub.add_parser("restore", help="restore a database backup")
    restore_parser.add_argument("source")

    export_parser = sub.add_parser("export", help="export an entity as JSON")
    export_parser.add_argument("entity")
    export_parser.add_argument("path")
    import_parser = sub.add_parser("import", help="import entity records from JSON")
    import_parser.add_argument("entity")
    import_parser.add_argument("path")

    check_parser = sub.add_parser("check", help="run reconciliation checks")
    check_parser.add_argument("--as-of", default="9999-12-31")

    accept_parser = sub.add_parser("accept-quote", help="accept quote, open project")
    accept_parser.add_argument("quote_id")
    accept_parser.add_argument("project_id")
    accept_parser.add_argument("--manager-id", required=True)
    accept_parser.add_argument("--planned-start", required=True)
    accept_parser.add_argument("--planned-finish", required=True)

    visits_parser = sub.add_parser("schedule-visits", help="book maintenance visits")
    visits_parser.add_argument("plan_id")
    visits_parser.add_argument("--count", type=int, default=4)

    fault_parser = sub.add_parser("raise-fault", help="escalate alert to fault ticket")
    fault_parser.add_argument("alert_id")
    fault_parser.add_argument("ticket_id")
    fault_parser.add_argument("--due-on", required=True)

    assess_parser = sub.add_parser("assess-performance", help="assess site yield")
    assess_parser.add_argument("site_id")
    assess_parser.add_argument("--as-of", required=True)
    assess_parser.add_argument("--threshold-bp", type=int, default=8500)

    overdue_parser = sub.add_parser("overdue-invoices", help="sweep overdue invoices")
    overdue_parser.add_argument("--as-of", required=True)

    diagnose_parser = sub.add_parser("diagnose", help="integrity and backlog")
    diagnose_parser.add_argument("--as-of", required=True)

    string_parser = sub.add_parser("check-string", help="verify a string layout")
    string_parser.add_argument("layout_id")

    build_parser_cmd = sub.add_parser("build-quote", help="price a system from catalogue")
    build_parser_cmd.add_argument("quote_id")
    build_parser_cmd.add_argument("--customer-id", required=True)
    build_parser_cmd.add_argument("--site-id", required=True)
    build_parser_cmd.add_argument("--panel-model-id", required=True)
    build_parser_cmd.add_argument("--panel-count", type=int, required=True)
    build_parser_cmd.add_argument("--inverter-model-id", required=True)
    build_parser_cmd.add_argument("--battery-model-id")
    build_parser_cmd.add_argument("--labour-cents", type=int, required=True)
    build_parser_cmd.add_argument("--discount-bp", type=int, default=0)
    build_parser_cmd.add_argument("--tax-bp", type=int, default=0)
    build_parser_cmd.add_argument("--valid-until", required=True)

    telemetry_parser = sub.add_parser("import-telemetry", help="import meter CSV")
    telemetry_parser.add_argument("site_id")
    telemetry_parser.add_argument("import_id")
    telemetry_parser.add_argument("path")

    expire_parser = sub.add_parser("expire", help="expire warranties and permits")
    expire_parser.add_argument("--as-of", required=True)

    renewal_parser = sub.add_parser("accept-renewal", help="accept a contract renewal")
    renewal_parser.add_argument("renewal_id")

    credit_parser = sub.add_parser("apply-sla-credit", help="apply an approved SLA credit")
    credit_parser.add_argument("credit_id")

    receive_parser = sub.add_parser("receive-goods", help="record a verified goods receipt")
    receive_parser.add_argument("order_id")
    receive_parser.add_argument("receipt_id")
    receive_parser.add_argument("--received-on", required=True)
    receive_parser.add_argument("--units-received", type=int, required=True)
    receive_parser.add_argument("--units-rejected", type=int, default=0)

    close_parser = sub.add_parser("close-incident", help="close an incident with actions done")
    close_parser.add_argument("incident_id")

    expire_training_parser = sub.add_parser(
        "expire-training", help="expire lapsed training records"
    )
    expire_training_parser.add_argument("--as-of", required=True)

    approve_rma_parser = sub.add_parser("approve-rma", help="approve RMA on issued assessment")
    approve_rma_parser.add_argument("rma_id")
    approve_rma_parser.add_argument("assessment_id")

    ship_rma_parser = sub.add_parser("ship-rma", help="book outbound RMA shipment")
    ship_rma_parser.add_argument("rma_id")
    ship_rma_parser.add_argument("shipment_id")
    ship_rma_parser.add_argument("--carrier", required=True)
    ship_rma_parser.add_argument("--tracking-reference", required=True)
    ship_rma_parser.add_argument("--shipped-on", required=True)
    ship_rma_parser.add_argument("--expected-on", required=True)
    ship_rma_parser.add_argument("--freight-cents", type=int, required=True)

    settle_parser = sub.add_parser("settle-assessment", help="settle a claim assessment")
    settle_parser.add_argument("assessment_id")

    dispatch_parser = sub.add_parser("execute-dispatch", help="execute a dispatch event")
    dispatch_parser.add_argument("schedule_id")
    dispatch_parser.add_argument("event_id")
    dispatch_parser.add_argument("--event-on", required=True)
    dispatch_parser.add_argument("--direction", required=True)
    dispatch_parser.add_argument("--energy-wh", type=int, required=True)
    dispatch_parser.add_argument("--peak-power-w", type=int, required=True)
    dispatch_parser.add_argument("--starting-soc-bp", type=int, required=True)
    dispatch_parser.add_argument("--ending-soc-bp", type=int, required=True)
    dispatch_parser.add_argument("--revenue-cents", type=int, required=True)
    dispatch_parser.add_argument("--trigger", required=True)

    catalog = build_catalog()
    for entity in catalog.entities():
        _add_entity_commands(sub, entity)
    return parser


def _add_entity_commands(sub: Any, entity: Entity) -> None:
    group = sub.add_parser(entity.name, help=f"{entity.name} records")
    actions = group.add_subparsers(dest="action", required=True)

    create = actions.add_parser("create")
    create.add_argument("id")
    for field in entity.fields:
        create.add_argument(_field_option(field.name), dest=field.name, required=field.required)

    listing = actions.add_parser("list")
    listing.add_argument("--state", choices=entity.states)
    listing.add_argument("--limit", type=int, default=100)
    listing.add_argument("--offset", type=int, default=0)

    show = actions.add_parser("show")
    show.add_argument("id")

    update = actions.add_parser("update")
    update.add_argument("id")
    for field in entity.fields:
        update.add_argument(_field_option(field.name), dest=field.name)

    transition = actions.add_parser("transition")
    transition.add_argument("id")
    transition.add_argument("--to", required=True, choices=entity.states)


def _emit(payload: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True, default=str))
    elif isinstance(payload, list):
        for row in payload:
            print(_format_row(row))
        if not payload:
            print("(none)")
    elif isinstance(payload, dict):
        print(_format_row(payload))
    else:
        print(payload)


def _format_row(row: Row) -> str:
    parts = []
    for key in sorted(row):
        value = row[key]
        if value is None:
            continue
        parts.append(f"{key}={value}")
    return " ".join(parts)


def _actor(args: argparse.Namespace) -> str:
    return audit.require_actor(args.actor)


def run(args: argparse.Namespace) -> int:
    observability.configure()
    store = Store(args.db)
    try:
        schema.migrate(store)
        engine = Engine(store, build_catalog())
        if args.command == "init":
            _emit(
                {"db": args.db, "schema_version": schema.schema_version(store)},
                args.json,
            )
            return 0
        if args.command in ("health", "healthcheck"):
            _emit(observability.health(store), args.json)
            return 0
        if args.command == "metrics":
            permissions.authorize_read(store, args.actor)
            values = observability.metrics(store, engine.catalog)
            if args.json:
                _emit(values, True)
            else:
                print(observability.render_prometheus(values), end="")
            return 0
        if args.command == "audit":
            permissions.authorize_read(store, args.actor)
            rows = audit.history(store, args.entity, args.record, args.limit)
            _emit(rows, args.json)
            return 0
        if args.command == "report":
            permissions.authorize_read(store, args.actor)
            book = reports.run_report(store, engine.catalog, args.name, args.as_of)
            _emit(book, args.json)
            return 0
        if args.command == "search":
            permissions.authorize_read(store, args.actor)
            _emit(reports.search(store, engine.catalog, args.text, args.limit), args.json)
            return 0
        if args.command == "backup":
            _emit(backup.create_backup(store, args.destination, _actor(args)), args.json)
            return 0
        if args.command == "restore":
            _emit(backup.restore_backup(store, args.source, _actor(args)), args.json)
            return 0
        if args.command == "export":
            _emit(transfer.write_export(engine, args.entity, args.path, args.actor), args.json)
            return 0
        if args.command == "import":
            result = transfer.read_import(engine, args.entity, args.path, _actor(args))
            _emit(result, args.json)
            return 1 if result["failures"] else 0
        if args.command == "check":
            permissions.authorize_read(store, args.actor)
            result = checks.run_checks(store, args.as_of)
            _emit(result, args.json)
            return 1 if result["failures"] else 0
        if args.command == "accept-quote":
            project = services.accept_quote_to_project(
                engine,
                args.quote_id,
                args.project_id,
                args.manager_id,
                args.planned_start,
                args.planned_finish,
                _actor(args),
            )
            _emit(project, args.json)
            return 0
        if args.command == "schedule-visits":
            visits = services.schedule_maintenance_visits(
                engine, args.plan_id, args.count, _actor(args)
            )
            _emit(visits, args.json)
            return 0
        if args.command == "raise-fault":
            ticket = services.raise_fault_from_alert(
                engine, args.alert_id, args.ticket_id, args.due_on, _actor(args)
            )
            _emit(ticket, args.json)
            return 0
        if args.command == "assess-performance":
            result = services.assess_performance(
                engine, args.site_id, args.as_of, args.threshold_bp, _actor(args)
            )
            _emit(result, args.json)
            return 0
        if args.command == "overdue-invoices":
            _emit(services.overdue_invoices(engine, args.as_of, _actor(args)), args.json)
            return 0
        if args.command == "diagnose":
            permissions.authorize_read(engine.store, args.actor)
            _emit(
                diagnostics.diagnose(engine.store, engine.catalog, args.as_of),
                args.json,
            )
            return 0
        if args.command == "check-string":
            _emit(services.check_string_layout(engine, args.layout_id, _actor(args)), args.json)
            return 0
        if args.command == "build-quote":
            _emit(
                services_design.build_quote(
                    engine,
                    args.quote_id,
                    args.customer_id,
                    args.site_id,
                    args.panel_model_id,
                    args.panel_count,
                    args.inverter_model_id,
                    args.battery_model_id,
                    args.labour_cents,
                    args.discount_bp,
                    args.tax_bp,
                    args.valid_until,
                    _actor(args),
                ),
                args.json,
            )
            return 0
        if args.command == "import-telemetry":
            text = Path(args.path).read_text()
            result = services_design.import_telemetry_csv(
                engine, args.site_id, args.import_id, text, _actor(args)
            )
            _emit(result, args.json)
            return 1 if result["failures"] else 0
        if args.command == "expire":
            _emit(services.expire_warranties(engine, args.as_of, _actor(args)), args.json)
            return 0
        if args.command == "accept-renewal":
            _emit(
                services_contracts.accept_renewal(engine, args.renewal_id, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "close-incident":
            _emit(
                services_safety.close_incident(engine, args.incident_id, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "expire-training":
            _emit(
                services_safety.expire_training(engine, args.as_of, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "receive-goods":
            _emit(
                services_procurement.receive_goods(
                    engine,
                    args.order_id,
                    args.receipt_id,
                    args.received_on,
                    args.units_received,
                    args.units_rejected,
                    _actor(args),
                ),
                args.json,
            )
            return 0
        if args.command == "apply-sla-credit":
            _emit(
                services_contracts.apply_sla_credit(engine, args.credit_id, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "approve-rma":
            _emit(
                services_returns.approve_rma(engine, args.rma_id, args.assessment_id, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "ship-rma":
            _emit(
                services_returns.ship_rma(
                    engine,
                    args.rma_id,
                    args.shipment_id,
                    args.carrier,
                    args.tracking_reference,
                    args.shipped_on,
                    args.expected_on,
                    args.freight_cents,
                    _actor(args),
                ),
                args.json,
            )
            return 0
        if args.command == "settle-assessment":
            _emit(
                services_returns.settle_assessment(engine, args.assessment_id, _actor(args)),
                args.json,
            )
            return 0
        if args.command == "execute-dispatch":
            _emit(
                services_dispatch.execute_dispatch(
                    engine,
                    args.schedule_id,
                    args.event_id,
                    args.event_on,
                    args.direction,
                    args.energy_wh,
                    args.peak_power_w,
                    args.starting_soc_bp,
                    args.ending_soc_bp,
                    args.revenue_cents,
                    args.trigger,
                    _actor(args),
                ),
                args.json,
            )
            return 0
        entity = engine.catalog.get(args.command)
        if args.action == "create":
            raw = {
                f.name: getattr(args, f.name)
                for f in entity.fields
                if getattr(args, f.name) is not None
            }
            _emit(engine.create(entity.name, args.id, raw, _actor(args)), args.json)
        elif args.action == "update":
            raw = {
                f.name: getattr(args, f.name)
                for f in entity.fields
                if getattr(args, f.name) is not None
            }
            _emit(engine.update(entity.name, args.id, raw, _actor(args)), args.json)
        elif args.action == "transition":
            _emit(
                engine.transition(entity.name, args.id, args.to, _actor(args)),
                args.json,
            )
        elif args.action == "show":
            _emit(engine.show(entity.name, args.id, args.actor), args.json)
        elif args.action == "list":
            rows = engine.list(entity.name, args.actor, args.state, args.limit, args.offset)
            _emit(rows, args.json)
        else:  # pragma: no cover - argparse constrains actions
            raise InputError("bad_value", f"unknown action {args.action}")
        return 0
    finally:
        store.close()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run(args)
    except DomainError as error:
        if getattr(args, "json", False):
            print(
                json.dumps({"error": error.code, "message": error.message}),
                file=sys.stderr,
            )
        else:
            print(f"error [{error.code}]: {error.message}", file=sys.stderr)
        return error.exit_code
