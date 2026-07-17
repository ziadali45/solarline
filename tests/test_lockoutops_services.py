"""Lockout operations workflow gates assert outcomes."""

from solarline import services_lockoutops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_lockout_audit_record = _conftest.make_lockout_audit_record
make_isolation_verification = _conftest.make_isolation_verification
make_tag_station_check = _conftest.make_tag_station_check
make_hasp_replacement_batch = _conftest.make_hasp_replacement_batch
make_stored_energy_review = _conftest.make_stored_energy_review


def test_review_lockout_audit_record_gate(seeded_engine: Engine) -> None:
    make_lockout_audit_record(seeded_engine, "r10lockoutops1bad", locks_missing="85")
    with assert_refusal("missing_locks_over"):
        services_lockoutops.review_lockout_audit_record(seeded_engine, "r10lockoutops1bad", "boss")
    make_lockout_audit_record(seeded_engine, "r10lockoutops1", audited_on="2028-01-01")
    done = services_lockoutops.review_lockout_audit_record(seeded_engine, "r10lockoutops1", "boss")
    assert done["state"] == "reviewed"


def test_accept_isolation_verification_gate(seeded_engine: Engine) -> None:
    make_isolation_verification(seeded_engine, "r10lockoutops2bad", points_verified="5")
    with assert_refusal("isolation_points_short"):
        services_lockoutops.accept_isolation_verification(
            seeded_engine, "r10lockoutops2bad", "boss"
        )
    make_isolation_verification(seeded_engine, "r10lockoutops2", verified_on="2028-01-03")
    done = services_lockoutops.accept_isolation_verification(
        seeded_engine, "r10lockoutops2", "boss"
    )
    assert done["state"] == "accepted"


def test_verify_tag_station_check_gate(seeded_engine: Engine) -> None:
    make_tag_station_check(seeded_engine, "r10lockoutops3bad", stations_stocked="6")
    with assert_refusal("tag_stations_empty"):
        services_lockoutops.verify_tag_station_check(seeded_engine, "r10lockoutops3bad", "boss")
    make_tag_station_check(seeded_engine, "r10lockoutops3", checked_on="2028-01-05")
    done = services_lockoutops.verify_tag_station_check(seeded_engine, "r10lockoutops3", "boss")
    assert done["state"] == "verified"


def test_complete_hasp_replacement_batch_gate(seeded_engine: Engine) -> None:
    make_hasp_replacement_batch(seeded_engine, "r10lockoutops4bad", hasps_replaced="15")
    with assert_refusal("hasp_replacement_short"):
        services_lockoutops.complete_hasp_replacement_batch(
            seeded_engine, "r10lockoutops4bad", "boss"
        )
    make_hasp_replacement_batch(seeded_engine, "r10lockoutops4", due_on="2028-01-20")
    done = services_lockoutops.complete_hasp_replacement_batch(
        seeded_engine, "r10lockoutops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_stored_energy_review_gate(seeded_engine: Engine) -> None:
    make_stored_energy_review(seeded_engine, "r10lockoutops5bad", sources_live="34")
    with assert_refusal("live_sources_over"):
        services_lockoutops.accept_stored_energy_review(seeded_engine, "r10lockoutops5bad", "boss")
    make_stored_energy_review(seeded_engine, "r10lockoutops5", reviewed_on="2028-01-07")
    done = services_lockoutops.accept_stored_energy_review(seeded_engine, "r10lockoutops5", "boss")
    assert done["state"] == "accepted"
