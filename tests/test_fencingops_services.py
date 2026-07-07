"""Fencing operations workflow gates assert outcomes."""

from solarline import services_fencingops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_fence_line_inspection = _conftest.make_fence_line_inspection
make_mesh_repair_batch = _conftest.make_mesh_repair_batch
make_post_replacement_record = _conftest.make_post_replacement_record
make_signage_audit_record = _conftest.make_signage_audit_record
make_barbed_wire_check = _conftest.make_barbed_wire_check


def test_pass_fence_line_inspection_gate(seeded_engine: Engine) -> None:
    make_fence_line_inspection(seeded_engine, "r10fencingops1bad", metres_damaged="3100")
    with assert_refusal("fence_damage_over"):
        services_fencingops.pass_fence_line_inspection(seeded_engine, "r10fencingops1bad", "boss")
    make_fence_line_inspection(seeded_engine, "r10fencingops1", inspected_on="2027-12-28")
    done = services_fencingops.pass_fence_line_inspection(seeded_engine, "r10fencingops1", "boss")
    assert done["state"] == "passed"


def test_complete_mesh_repair_batch_gate(seeded_engine: Engine) -> None:
    make_mesh_repair_batch(seeded_engine, "r10fencingops2bad", panels_repaired="17")
    with assert_refusal("mesh_repair_short"):
        services_fencingops.complete_mesh_repair_batch(seeded_engine, "r10fencingops2bad", "boss")
    make_mesh_repair_batch(seeded_engine, "r10fencingops2", due_on="2028-01-13")
    done = services_fencingops.complete_mesh_repair_batch(seeded_engine, "r10fencingops2", "boss")
    assert done["state"] == "completed"


def test_complete_post_replacement_record_gate(seeded_engine: Engine) -> None:
    make_post_replacement_record(seeded_engine, "r10fencingops3bad", posts_replaced="21")
    with assert_refusal("fence_post_short"):
        services_fencingops.complete_post_replacement_record(
            seeded_engine, "r10fencingops3bad", "boss"
        )
    make_post_replacement_record(seeded_engine, "r10fencingops3", due_on="2028-01-14")
    done = services_fencingops.complete_post_replacement_record(
        seeded_engine, "r10fencingops3", "boss"
    )
    assert done["state"] == "completed"


def test_review_signage_audit_record_gate(seeded_engine: Engine) -> None:
    make_signage_audit_record(seeded_engine, "r10fencingops4bad", signs_present="51")
    with assert_refusal("signage_missing"):
        services_fencingops.review_signage_audit_record(seeded_engine, "r10fencingops4bad", "boss")
    make_signage_audit_record(seeded_engine, "r10fencingops4", audited_on="2028-01-01")
    done = services_fencingops.review_signage_audit_record(seeded_engine, "r10fencingops4", "boss")
    assert done["state"] == "reviewed"


def test_pass_barbed_wire_check_gate(seeded_engine: Engine) -> None:
    make_barbed_wire_check(seeded_engine, "r10fencingops5bad", spans_broken="260")
    with assert_refusal("broken_spans_over"):
        services_fencingops.pass_barbed_wire_check(seeded_engine, "r10fencingops5bad", "boss")
    make_barbed_wire_check(seeded_engine, "r10fencingops5", checked_on="2028-01-03")
    done = services_fencingops.pass_barbed_wire_check(seeded_engine, "r10fencingops5", "boss")
    assert done["state"] == "passed"
