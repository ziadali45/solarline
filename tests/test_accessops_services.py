"""Access operations workflow gates assert outcomes."""

from solarline import services_accessops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_track_repair_record = _conftest.make_track_repair_record
make_gate_maintenance_record = _conftest.make_gate_maintenance_record
make_bridge_inspection_record = _conftest.make_bridge_inspection_record
make_wayfinding_sign_audit = _conftest.make_wayfinding_sign_audit
make_winter_gritting_round = _conftest.make_winter_gritting_round


def test_complete_track_repair_record_gate(seeded_engine: Engine) -> None:
    make_track_repair_record(seeded_engine, "r10accessops1bad", metres_repaired="260")
    with assert_refusal("track_repair_short"):
        services_accessops.complete_track_repair_record(seeded_engine, "r10accessops1bad", "boss")
    make_track_repair_record(seeded_engine, "r10accessops1", due_on="2028-01-28")
    done = services_accessops.complete_track_repair_record(seeded_engine, "r10accessops1", "boss")
    assert done["state"] == "completed"


def test_complete_gate_maintenance_record_gate(seeded_engine: Engine) -> None:
    make_gate_maintenance_record(seeded_engine, "r10accessops2bad", gates_serviced="9")
    with assert_refusal("gate_maintenance_short"):
        services_accessops.complete_gate_maintenance_record(
            seeded_engine, "r10accessops2bad", "boss"
        )
    make_gate_maintenance_record(seeded_engine, "r10accessops2", due_on="2028-01-29")
    done = services_accessops.complete_gate_maintenance_record(
        seeded_engine, "r10accessops2", "boss"
    )
    assert done["state"] == "completed"


def test_pass_bridge_inspection_record_gate(seeded_engine: Engine) -> None:
    make_bridge_inspection_record(seeded_engine, "r10accessops3bad", bridges_failed="11")
    with assert_refusal("bridge_failures_over"):
        services_accessops.pass_bridge_inspection_record(seeded_engine, "r10accessops3bad", "boss")
    make_bridge_inspection_record(seeded_engine, "r10accessops3", inspected_on="2028-01-13")
    done = services_accessops.pass_bridge_inspection_record(seeded_engine, "r10accessops3", "boss")
    assert done["state"] == "passed"


def test_review_wayfinding_sign_audit_gate(seeded_engine: Engine) -> None:
    make_wayfinding_sign_audit(seeded_engine, "r10accessops4bad", signs_missing="160")
    with assert_refusal("missing_signs_over"):
        services_accessops.review_wayfinding_sign_audit(seeded_engine, "r10accessops4bad", "boss")
    make_wayfinding_sign_audit(seeded_engine, "r10accessops4", audited_on="2028-01-22")
    done = services_accessops.review_wayfinding_sign_audit(seeded_engine, "r10accessops4", "boss")
    assert done["state"] == "reviewed"


def test_complete_winter_gritting_round_gate(seeded_engine: Engine) -> None:
    make_winter_gritting_round(seeded_engine, "r10accessops5bad", routes_gritted="5")
    with assert_refusal("gritting_round_short"):
        services_accessops.complete_winter_gritting_round(seeded_engine, "r10accessops5bad", "boss")
    make_winter_gritting_round(seeded_engine, "r10accessops5", due_on="2028-01-31")
    done = services_accessops.complete_winter_gritting_round(seeded_engine, "r10accessops5", "boss")
    assert done["state"] == "completed"
