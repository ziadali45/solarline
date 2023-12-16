"""Service command parsers: cross-record operations, declared once."""

from __future__ import annotations

from typing import Any

from solarline import (
    services,
    services_contracts,
    services_design,
    services_dispatch,
    services_procurement,
    services_returns,
    services_safety,
)

# Service command -> (callable, namespace fields in call order). The actor
# is appended by the dispatcher; a result dict with failures exits 1.
SERVICE_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "accept-quote": (
        services.accept_quote_to_project,
        ("quote_id", "project_id", "manager_id", "planned_start", "planned_finish"),
    ),
    "schedule-visits": (services.schedule_maintenance_visits, ("plan_id", "count")),
    "raise-fault": (services.raise_fault_from_alert, ("alert_id", "ticket_id", "due_on")),
    "assess-performance": (
        services.assess_performance,
        ("site_id", "as_of", "threshold_bp"),
    ),
    "overdue-invoices": (services.overdue_invoices, ("as_of",)),
    "check-string": (services.check_string_layout, ("layout_id",)),
    "build-quote": (
        services_design.build_quote,
        (
            "quote_id",
            "customer_id",
            "site_id",
            "panel_model_id",
            "panel_count",
            "inverter_model_id",
            "battery_model_id",
            "labour_cents",
            "discount_bp",
            "tax_bp",
            "valid_until",
        ),
    ),
    "expire": (services.expire_warranties, ("as_of",)),
    "accept-renewal": (services_contracts.accept_renewal, ("renewal_id",)),
    "close-incident": (services_safety.close_incident, ("incident_id",)),
    "expire-training": (services_safety.expire_training, ("as_of",)),
    "receive-goods": (
        services_procurement.receive_goods,
        ("order_id", "receipt_id", "received_on", "units_received", "units_rejected"),
    ),
    "apply-sla-credit": (services_contracts.apply_sla_credit, ("credit_id",)),
    "approve-rma": (services_returns.approve_rma, ("rma_id", "assessment_id")),
    "ship-rma": (
        services_returns.ship_rma,
        (
            "rma_id",
            "shipment_id",
            "carrier",
            "tracking_reference",
            "shipped_on",
            "expected_on",
            "freight_cents",
        ),
    ),
    "settle-assessment": (services_returns.settle_assessment, ("assessment_id",)),
    "execute-dispatch": (
        services_dispatch.execute_dispatch,
        (
            "schedule_id",
            "event_id",
            "event_on",
            "direction",
            "energy_wh",
            "peak_power_w",
            "starting_soc_bp",
            "ending_soc_bp",
            "revenue_cents",
            "trigger",
        ),
    ),
}


def add_service_parsers(sub: Any) -> None:
    """Register every service command parser on the subparsers action."""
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
