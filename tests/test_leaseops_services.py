"""Lease operations workflow gates assert outcomes."""

from solarline import services_leaseops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_lease_obligation_review = _conftest.make_lease_obligation_review
make_boundary_inspection_record = _conftest.make_boundary_inspection_record
make_rent_review_record = _conftest.make_rent_review_record
make_wayleave_audit_record = _conftest.make_wayleave_audit_record
make_land_restoration_check = _conftest.make_land_restoration_check


def test_accept_lease_obligation_review_gate(seeded_engine: Engine) -> None:
    make_lease_obligation_review(seeded_engine, "r10leaseops1bad", obligations_met="11")
    with assert_refusal("lease_obligations_short"):
        services_leaseops.accept_lease_obligation_review(seeded_engine, "r10leaseops1bad", "boss")
    make_lease_obligation_review(seeded_engine, "r10leaseops1", reviewed_on="2028-01-11")
    done = services_leaseops.accept_lease_obligation_review(seeded_engine, "r10leaseops1", "boss")
    assert done["state"] == "accepted"


def test_verify_boundary_inspection_record_gate(seeded_engine: Engine) -> None:
    make_boundary_inspection_record(seeded_engine, "r10leaseops2bad", markers_missing="90")
    with assert_refusal("boundary_markers_over"):
        services_leaseops.verify_boundary_inspection_record(
            seeded_engine, "r10leaseops2bad", "boss"
        )
    make_boundary_inspection_record(seeded_engine, "r10leaseops2", inspected_on="2028-01-12")
    done = services_leaseops.verify_boundary_inspection_record(
        seeded_engine, "r10leaseops2", "boss"
    )
    assert done["state"] == "verified"


def test_settle_rent_review_record_gate(seeded_engine: Engine) -> None:
    make_rent_review_record(seeded_engine, "r10leaseops3bad", rent_agreed_cents="31000.00")
    with assert_refusal("rent_review_short"):
        services_leaseops.settle_rent_review_record(seeded_engine, "r10leaseops3bad", "boss")
    make_rent_review_record(seeded_engine, "r10leaseops3", due_on="2028-01-30")
    done = services_leaseops.settle_rent_review_record(seeded_engine, "r10leaseops3", "boss")
    assert done["state"] == "settled"


def test_review_wayleave_audit_record_gate(seeded_engine: Engine) -> None:
    make_wayleave_audit_record(seeded_engine, "r10leaseops4bad", agreements_expired="27")
    with assert_refusal("expired_wayleaves_over"):
        services_leaseops.review_wayleave_audit_record(seeded_engine, "r10leaseops4bad", "boss")
    make_wayleave_audit_record(seeded_engine, "r10leaseops4", audited_on="2028-01-20")
    done = services_leaseops.review_wayleave_audit_record(seeded_engine, "r10leaseops4", "boss")
    assert done["state"] == "reviewed"


def test_complete_land_restoration_check_gate(seeded_engine: Engine) -> None:
    make_land_restoration_check(seeded_engine, "r10leaseops5bad", hectares_restored="14")
    with assert_refusal("land_restoration_short"):
        services_leaseops.complete_land_restoration_check(seeded_engine, "r10leaseops5bad", "boss")
    make_land_restoration_check(seeded_engine, "r10leaseops5", due_on="2028-01-31")
    done = services_leaseops.complete_land_restoration_check(seeded_engine, "r10leaseops5", "boss")
    assert done["state"] == "completed"
