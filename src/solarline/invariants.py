"""Cross-record invariants enforced through engine hooks.

Each rule re-reads inside the write transaction, so concurrent
writers cannot slip past a check-then-write gap.  Single-record
rules are stated as data through the engine hook factories; rules
that aggregate other records stay explicit.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store


def _invoice_paid_needs_cover(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    paid = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS paid FROM payment "
        "WHERE invoice_id = ? AND state = 'cleared'",
        (row["id"],),
    )
    if int(paid.get("paid") or 0) < int(row["total_cents"]):
        raise errors.RefusalError(
            "invoice_unpaid",
            f"cleared payments {paid.get('paid')} below total {row['total_cents']}",
        )


def _stock_never_negative(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    balance = store.aggregate(
        "SELECT COALESCE(SUM(quantity_delta), 0) AS balance FROM stock_movement "
        "WHERE part_id = ? AND id != ? AND state IN ('recorded', 'verified')",
        (row["part_id"], row["id"]),
    )
    if int(balance.get("balance") or 0) + int(row["quantity_delta"]) < 0:
        raise errors.RefusalError(
            "stock_negative",
            f"movement would take {row['part_id']} below zero stock",
        )


def _assignment_no_overlap(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM assignment WHERE crew_id = ? "
        "AND state IN ('booked', 'on_site') "
        "AND id != ? AND starts_on <= ? AND ends_on >= ?",
        (row["crew_id"], row["id"], row["ends_on"], row["starts_on"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "crew_double_booked",
            f"crew {row['crew_id']} already assigned in {clash['id']}",
        )


def _milestone_shares_within_whole(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    total = store.aggregate(
        "SELECT COALESCE(SUM(share_bp), 0) AS shares FROM milestone "
        "WHERE project_id = ? AND id != ? AND state != 'cancelled'",
        (row["project_id"], row["id"]),
    )
    if int(total.get("shares") or 0) + int(row["share_bp"]) > 10000:
        raise errors.RefusalError(
            "milestone_shares_exceed",
            "milestone shares for a project cannot exceed 100 percent",
        )


def _project_commissioning_needs_tests(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    failed = store.aggregate(
        "SELECT COUNT(*) AS n FROM commissioning_test "
        "WHERE project_id = ? AND state IN ('recorded', 'failed', 'retest')",
        (row["id"],),
    )
    passed = store.aggregate(
        "SELECT COUNT(*) AS n FROM commissioning_test WHERE project_id = ? AND state = 'passed'",
        (row["id"],),
    )
    if int(failed.get("n") or 0) or not int(passed.get("n") or 0):
        raise errors.RefusalError(
            "commissioning_incomplete",
            "handover needs passed commissioning tests and none outstanding",
        )


def _renewal_extends_contract(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    contract = store.fetch("service_contract", str(row["contract_id"]))
    if contract is not None and str(row["new_ends_on"]) <= str(contract["ends_on"]):
        raise errors.RefusalError(
            "renewal_not_extending",
            "renewal must end after the current contract end",
        )


def _incident_lost_days_match_severity(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    if row["severity"] == "minor" and int(row["lost_days"]) > 0:
        raise errors.RefusalError(
            "incident_severity_mismatch",
            "minor incidents record no lost days",
        )


def _goods_receipt_units_positive(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    if int(row["units_received"]) + int(row["units_rejected"]) < 1:
        raise errors.RefusalError(
            "empty_receipt",
            "a goods receipt records at least one unit",
        )


def register(catalog: engine.Catalog) -> None:
    catalog.on_transition(
        "safety_permit",
        "active",
        catalog.flag_hook(
            "risk_assessment_done",
            "risk_assessment_missing",
            "safety permit cannot activate without a risk assessment",
        ),
    )
    catalog.on_transition("invoice", "paid", _invoice_paid_needs_cover)
    catalog.on_transition("project", "handover", _project_commissioning_needs_tests)
    catalog.on_create("stock_movement", _stock_never_negative)
    catalog.on_create("assignment", _assignment_no_overlap)
    catalog.on_create("milestone", _milestone_shares_within_whole)
    catalog.on_create(
        "service_contract",
        catalog.ordered_hook(
            "starts_on",
            "ends_on",
            "contract_dates_unordered",
            "service contract must end after it starts",
        ),
    )
    catalog.on_create(
        "purchase_order",
        catalog.sum_total_hook(
            ("subtotal_cents", "freight_cents"),
            "total_cents",
            "purchase_total_mismatch",
            "purchase total",
        ),
    )
    catalog.on_create(
        "training_record",
        catalog.ordered_hook(
            "completed_on",
            "expires_on",
            "training_dates_unordered",
            "training must expire after it was completed",
        ),
    )
    catalog.on_create("contract_renewal", _renewal_extends_contract)
    catalog.on_create("incident_report", _incident_lost_days_match_severity)
    catalog.on_create(
        "toolbox_talk",
        catalog.positive_hook(
            "attendees", "toolbox_no_attendees", "a toolbox talk needs at least one attendee"
        ),
    )
    catalog.on_create("goods_receipt", _goods_receipt_units_positive)
    catalog.on_create(
        "sla_credit",
        catalog.ordered_hook(
            "period_start",
            "period_end",
            "sla_period_unordered",
            "SLA credit period must end on or after it starts",
            allow_equal=True,
        ),
    )
    catalog.on_create(
        "purchase_line",
        catalog.product_total_hook(
            "quantity", "unit_price_cents", "line_total_cents", "purchase_line_total_mismatch"
        ),
    )
    catalog.on_create(
        "quote_line",
        catalog.product_total_hook(
            "quantity", "unit_price_cents", "line_total_cents", "quote_line_total_mismatch"
        ),
    )
