"""Audit book: findings by severity, action closure, obligations."""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def audit_book(store: store.Store, as_of: str) -> Book:
    """Open findings, overdue actions and obligations due review."""
    day = validation.parse_date("as_of", as_of)
    findings = store.query(
        """
        SELECT severity, COUNT(*) AS findings,
               SUM(CASE WHEN state != 'closed' THEN 1 ELSE 0 END) AS open_findings
        FROM audit_finding GROUP BY severity ORDER BY severity
        """
    )
    overdue_actions = store.query(
        "SELECT id, finding_id, owner, due_on FROM corrective_action "
        "WHERE state IN ('agreed', 'in_progress', 'done') AND due_on < ? "
        "ORDER BY due_on",
        (day,),
    )
    obligations_due = store.query(
        "SELECT id, title, source, owner, review_on FROM compliance_obligation "
        "WHERE state = 'active' AND review_on <= ? ORDER BY review_on",
        (day,),
    )
    totals = store.aggregate(
        "SELECT COUNT(*) AS findings, "
        "SUM(CASE WHEN state = 'closed' THEN 1 ELSE 0 END) AS closed "
        "FROM audit_finding"
    )
    finding_count = validation.int_or_zero(totals, "findings")
    closed = validation.int_or_zero(totals, "closed")
    programmes = store.aggregate(
        "SELECT COUNT(*) AS programmes, "
        "SUM(CASE WHEN state = 'completed' THEN 1 ELSE 0 END) AS completed "
        "FROM audit_programme"
    )
    return {
        "as_of": day,
        "findings_by_severity": findings,
        "overdue_actions": overdue_actions,
        "obligations_due": obligations_due,
        "finding_closed_bp": validation.ratio_bp("closed", closed, "findings", finding_count),
        "programmes": validation.int_or_zero(programmes, "programmes"),
        "programmes_completed": validation.int_or_zero(programmes, "completed"),
    }
