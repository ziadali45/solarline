"""Safety operations workflow gates assert outcomes."""

from solarline import services_safetyops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_confined_space_entry,
    make_incident_action,
    make_lifting_plan,
    make_permit_audit,
)


def test_close_permit_audit_gate(seeded_engine: Engine) -> None:
    make_permit_audit(seeded_engine, "r8safetyops1bad", findings_closed="0")
    seeded_engine.transition("permit_audit", "r8safetyops1bad", "audited", "boss")
    with assert_refusal("permit_findings_open"):
        services_safetyops.close_permit_audit(seeded_engine, "r8safetyops1bad", "boss")
    make_permit_audit(seeded_engine, "r8safetyops1", audited_on="2027-08-15")
    seeded_engine.transition("permit_audit", "r8safetyops1", "audited", "boss")
    done = services_safetyops.close_permit_audit(seeded_engine, "r8safetyops1", "boss")
    assert done["state"] == "closed"


def test_approve_lifting_plan_gate(seeded_engine: Engine) -> None:
    make_lifting_plan(seeded_engine, "r8safetyops2bad", load_kg="7500")
    with assert_refusal("lift_over_capacity"):
        services_safetyops.approve_lifting_plan(seeded_engine, "r8safetyops2bad", "boss")
    make_lifting_plan(seeded_engine, "r8safetyops2", load_ref="TX-40-2")
    done = services_safetyops.approve_lifting_plan(seeded_engine, "r8safetyops2", "boss")
    assert done["state"] == "approved"


def test_enter_confined_space_gate(seeded_engine: Engine) -> None:
    make_confined_space_entry(seeded_engine, "r8safetyops3bad", oxygen_bp="1800")
    with assert_refusal("confined_oxygen_low"):
        services_safetyops.enter_confined_space(seeded_engine, "r8safetyops3bad", "boss")
    make_confined_space_entry(seeded_engine, "r8safetyops3", space_ref="CS-2-2")
    done = services_safetyops.enter_confined_space(seeded_engine, "r8safetyops3", "boss")
    assert done["state"] == "entered"


def test_verify_incident_action_gate(seeded_engine: Engine) -> None:
    make_incident_action(seeded_engine, "r8safetyops4bad", closed_on="2027-08-01")
    with assert_refusal("incident_action_late"):
        services_safetyops.verify_incident_action(seeded_engine, "r8safetyops4bad", "boss")
    make_incident_action(seeded_engine, "r8safetyops4", action_ref="IA-11-2")
    done = services_safetyops.verify_incident_action(seeded_engine, "r8safetyops4", "boss")
    assert done["state"] == "verified"
