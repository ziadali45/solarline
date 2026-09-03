"""Snagging operations workflow gates assert outcomes."""

from solarline import services_snaggingops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_snag_list_record = _conftest.make_snag_list_record
make_defect_closure_batch = _conftest.make_defect_closure_batch
make_handover_walk_record = _conftest.make_handover_walk_record
make_punch_item_review = _conftest.make_punch_item_review
make_completion_certificate_check = _conftest.make_completion_certificate_check


def test_accept_snag_list_record_gate(seeded_engine: Engine) -> None:
    make_snag_list_record(seeded_engine, "r10snaggingops1bad", snags_open="140")
    with assert_refusal("open_snags_over_total"):
        services_snaggingops.accept_snag_list_record(seeded_engine, "r10snaggingops1bad", "boss")
    make_snag_list_record(seeded_engine, "r10snaggingops1", listed_on="2028-01-02")
    done = services_snaggingops.accept_snag_list_record(seeded_engine, "r10snaggingops1", "boss")
    assert done["state"] == "accepted"


def test_complete_defect_closure_batch_gate(seeded_engine: Engine) -> None:
    make_defect_closure_batch(seeded_engine, "r10snaggingops2bad", defects_closed="22")
    with assert_refusal("defect_closure_short"):
        services_snaggingops.complete_defect_closure_batch(
            seeded_engine, "r10snaggingops2bad", "boss"
        )
    make_defect_closure_batch(seeded_engine, "r10snaggingops2", due_on="2028-01-21")
    done = services_snaggingops.complete_defect_closure_batch(
        seeded_engine, "r10snaggingops2", "boss"
    )
    assert done["state"] == "completed"


def test_complete_handover_walk_record_gate(seeded_engine: Engine) -> None:
    make_handover_walk_record(seeded_engine, "r10snaggingops3bad", areas_walked="5")
    with assert_refusal("handover_walk_short"):
        services_snaggingops.complete_handover_walk_record(
            seeded_engine, "r10snaggingops3bad", "boss"
        )
    make_handover_walk_record(seeded_engine, "r10snaggingops3", walked_on="2028-01-04")
    done = services_snaggingops.complete_handover_walk_record(
        seeded_engine, "r10snaggingops3", "boss"
    )
    assert done["state"] == "completed"


def test_accept_punch_item_review_gate(seeded_engine: Engine) -> None:
    make_punch_item_review(seeded_engine, "r10snaggingops4bad", items_reviewed="31")
    with assert_refusal("punch_review_short"):
        services_snaggingops.accept_punch_item_review(seeded_engine, "r10snaggingops4bad", "boss")
    make_punch_item_review(seeded_engine, "r10snaggingops4", reviewed_on="2028-01-06")
    done = services_snaggingops.accept_punch_item_review(seeded_engine, "r10snaggingops4", "boss")
    assert done["state"] == "accepted"


def test_verify_completion_certificate_check_gate(seeded_engine: Engine) -> None:
    make_completion_certificate_check(seeded_engine, "r10snaggingops5bad", conditions_met="4")
    with assert_refusal("completion_conditions_short"):
        services_snaggingops.verify_completion_certificate_check(
            seeded_engine, "r10snaggingops5bad", "boss"
        )
    make_completion_certificate_check(seeded_engine, "r10snaggingops5", due_on="2028-01-22")
    done = services_snaggingops.verify_completion_certificate_check(
        seeded_engine, "r10snaggingops5", "boss"
    )
    assert done["state"] == "verified"
