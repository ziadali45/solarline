"""Archive operations workflow gates assert outcomes."""

from solarline import services_archiveops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_drawing_register_review = _conftest.make_drawing_register_review
make_retention_disposal_record = _conftest.make_retention_disposal_record
make_retrieval_audit_record = _conftest.make_retrieval_audit_record
make_scan_quality_check = _conftest.make_scan_quality_check
make_handover_pack_audit = _conftest.make_handover_pack_audit


def test_accept_drawing_register_review_gate(seeded_engine: Engine) -> None:
    make_drawing_register_review(seeded_engine, "r10archiveops1bad", drawings_stale="300")
    with assert_refusal("stale_drawings_over"):
        services_archiveops.accept_drawing_register_review(
            seeded_engine, "r10archiveops1bad", "boss"
        )
    make_drawing_register_review(seeded_engine, "r10archiveops1", reviewed_on="2028-01-11")
    done = services_archiveops.accept_drawing_register_review(
        seeded_engine, "r10archiveops1", "boss"
    )
    assert done["state"] == "accepted"


def test_complete_retention_disposal_record_gate(seeded_engine: Engine) -> None:
    make_retention_disposal_record(seeded_engine, "r10archiveops2bad", boxes_disposed="22")
    with assert_refusal("retention_disposal_short"):
        services_archiveops.complete_retention_disposal_record(
            seeded_engine, "r10archiveops2bad", "boss"
        )
    make_retention_disposal_record(seeded_engine, "r10archiveops2", due_on="2028-01-29")
    done = services_archiveops.complete_retention_disposal_record(
        seeded_engine, "r10archiveops2", "boss"
    )
    assert done["state"] == "completed"


def test_complete_retrieval_audit_record_gate(seeded_engine: Engine) -> None:
    make_retrieval_audit_record(seeded_engine, "r10archiveops3bad", retrievals_done="12")
    with assert_refusal("retrieval_short"):
        services_archiveops.complete_retrieval_audit_record(
            seeded_engine, "r10archiveops3bad", "boss"
        )
    make_retrieval_audit_record(seeded_engine, "r10archiveops3", due_on="2028-01-30")
    done = services_archiveops.complete_retrieval_audit_record(
        seeded_engine, "r10archiveops3", "boss"
    )
    assert done["state"] == "completed"


def test_verify_scan_quality_check_gate(seeded_engine: Engine) -> None:
    make_scan_quality_check(seeded_engine, "r10archiveops4bad", pages_illegible="620")
    with assert_refusal("illegible_pages_over"):
        services_archiveops.verify_scan_quality_check(seeded_engine, "r10archiveops4bad", "boss")
    make_scan_quality_check(seeded_engine, "r10archiveops4", checked_on="2028-01-18")
    done = services_archiveops.verify_scan_quality_check(seeded_engine, "r10archiveops4", "boss")
    assert done["state"] == "verified"


def test_review_handover_pack_audit_gate(seeded_engine: Engine) -> None:
    make_handover_pack_audit(seeded_engine, "r10archiveops5bad", sections_missing="80")
    with assert_refusal("pack_sections_over"):
        services_archiveops.review_handover_pack_audit(seeded_engine, "r10archiveops5bad", "boss")
    make_handover_pack_audit(seeded_engine, "r10archiveops5", audited_on="2028-01-19")
    done = services_archiveops.review_handover_pack_audit(seeded_engine, "r10archiveops5", "boss")
    assert done["state"] == "reviewed"
