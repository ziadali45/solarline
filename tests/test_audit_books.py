"""Audit book, checks and invariants assert outcomes."""

import pytest

from solarline import checks, errors, reports, services_audit
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _seed_audit(engine: Engine) -> None:
    makers.make_audit_programme(engine)
    makers.make_audit_finding(engine)
    makers.make_corrective_action(engine, evidence_ref="EV-114")
    makers.make_compliance_obligation(engine)


def test_audit_book_open_findings_and_due_obligations(seeded_engine: Engine, store: Store) -> None:
    _seed_audit(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "audit", "2027-12-15")
    assert book["findings_by_severity"][0]["open_findings"] == 1
    assert [row["id"] for row in book["overdue_actions"]] == ["ca1"]
    assert [row["id"] for row in book["obligations_due"]] == ["obl1"]
    assert book["finding_closed_bp"] == 0
    assert book["programmes_completed"] == 0


def test_audit_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_audit(seeded_engine)
    store.execute("UPDATE audit_finding SET state = 'closed' WHERE id = 'find1'")
    result = checks.run_checks(store, "2027-12-15")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "closed_finding_unverified_action" in failing


def test_audit_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_audit_programme(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_audit_programme(seeded_engine, "aud2")
    assert caught.value.code == "duplicate_audit_programme"
    makers.make_compliance_obligation(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_compliance_obligation(seeded_engine, "obl2")
    assert caught.value.code == "duplicate_obligation"


def test_audit_review_clears_due_obligation(seeded_engine: Engine, store: Store) -> None:
    _seed_audit(seeded_engine)
    services_audit.review_obligation(seeded_engine, "obl1", "2027-12-01", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "audit", "2027-12-15")
    assert book["obligations_due"] == []
