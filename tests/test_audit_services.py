"""Audit workflows: evidence, segregation and closure gates."""

import pytest

from solarline import errors, services_audit
from solarline.engine import Engine
from tests.conftest import (
    make_audit_finding,
    make_audit_programme,
    make_compliance_obligation,
    make_corrective_action,
    make_staff_member,
)


def _done_action(engine: Engine, evidence: str | None = "EV-114") -> None:
    make_audit_programme(engine)
    make_audit_finding(engine)
    payload = {} if evidence is None else {"evidence_ref": evidence}
    make_corrective_action(engine, **payload)
    engine.transition("corrective_action", "ca1", "in_progress", "boss")
    engine.transition("corrective_action", "ca1", "done", "boss")


def test_verify_action_needs_evidence_and_other_verifier(seeded_engine: Engine) -> None:
    _done_action(seeded_engine, evidence=None)
    make_staff_member(seeded_engine, "qa-lead", "Quinn Avery", "admin")
    with pytest.raises(errors.RefusalError) as caught:
        services_audit.verify_corrective_action(seeded_engine, "ca1", "qa-lead")
    assert caught.value.code == "action_no_evidence"
    seeded_engine.update("corrective_action", "ca1", {"evidence_ref": "EV-114"}, "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_audit.verify_corrective_action(seeded_engine, "ca1", "boss")
    assert caught.value.code == "action_self_verified"
    verified = services_audit.verify_corrective_action(seeded_engine, "ca1", "qa-lead")
    assert verified["state"] == "verified"


def test_close_finding_needs_verified_actions(seeded_engine: Engine) -> None:
    _done_action(seeded_engine)
    seeded_engine.transition("audit_finding", "find1", "action_agreed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_audit.close_audit_finding(seeded_engine, "find1", "boss")
    assert caught.value.code == "finding_actions_unverified"
    make_staff_member(seeded_engine, "qa-lead", "Quinn Avery", "admin")
    services_audit.verify_corrective_action(seeded_engine, "ca1", "qa-lead")
    assert services_audit.close_audit_finding(seeded_engine, "find1", "boss")["state"] == "closed"


def test_complete_programme_blocked_by_open_major(seeded_engine: Engine) -> None:
    make_audit_programme(seeded_engine)
    make_audit_finding(seeded_engine, severity="major")
    seeded_engine.transition("audit_programme", "aud1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_audit.complete_audit_programme(seeded_engine, "aud1", "boss")
    assert caught.value.code == "major_finding_open"
    seeded_engine.transition("audit_finding", "find1", "action_agreed", "boss")
    seeded_engine.transition("audit_finding", "find1", "closed", "boss")
    done = services_audit.complete_audit_programme(seeded_engine, "aud1", "boss")
    assert done["state"] == "completed"


def test_review_obligation_advances_by_interval(seeded_engine: Engine) -> None:
    make_compliance_obligation(seeded_engine)
    reviewed = services_audit.review_obligation(seeded_engine, "obl1", "2027-12-01", "boss")
    assert reviewed["review_on"] == "2028-11-30"
    assert reviewed["state"] == "active"
