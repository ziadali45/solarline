"""Privacy operations workflow gates assert outcomes."""

from solarline import services_privacyops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_data_subject_request = _conftest.make_data_subject_request
make_retention_review_record = _conftest.make_retention_review_record
make_access_audit_record = _conftest.make_access_audit_record
make_consent_record_audit = _conftest.make_consent_record_audit
make_breach_drill_record = _conftest.make_breach_drill_record


def test_complete_data_subject_request_gate(seeded_engine: Engine) -> None:
    make_data_subject_request(seeded_engine, "r10privacyops1bad", requests_done="1")
    with assert_refusal("subject_request_short"):
        services_privacyops.complete_data_subject_request(
            seeded_engine, "r10privacyops1bad", "boss"
        )
    make_data_subject_request(seeded_engine, "r10privacyops1", due_on="2028-01-23")
    done = services_privacyops.complete_data_subject_request(
        seeded_engine, "r10privacyops1", "boss"
    )
    assert done["state"] == "completed"


def test_accept_retention_review_record_gate(seeded_engine: Engine) -> None:
    make_retention_review_record(seeded_engine, "r10privacyops2bad", records_reviewed="180")
    with assert_refusal("retention_review_short"):
        services_privacyops.accept_retention_review_record(
            seeded_engine, "r10privacyops2bad", "boss"
        )
    make_retention_review_record(seeded_engine, "r10privacyops2", reviewed_on="2028-01-07")
    done = services_privacyops.accept_retention_review_record(
        seeded_engine, "r10privacyops2", "boss"
    )
    assert done["state"] == "accepted"


def test_review_access_audit_record_gate(seeded_engine: Engine) -> None:
    make_access_audit_record(seeded_engine, "r10privacyops3bad", accounts_stale="120")
    with assert_refusal("stale_accounts_over"):
        services_privacyops.review_access_audit_record(seeded_engine, "r10privacyops3bad", "boss")
    make_access_audit_record(seeded_engine, "r10privacyops3", audited_on="2028-01-09")
    done = services_privacyops.review_access_audit_record(seeded_engine, "r10privacyops3", "boss")
    assert done["state"] == "reviewed"


def test_review_consent_record_audit_gate(seeded_engine: Engine) -> None:
    make_consent_record_audit(seeded_engine, "r10privacyops4bad", consents_missing="310")
    with assert_refusal("missing_consents_over"):
        services_privacyops.review_consent_record_audit(seeded_engine, "r10privacyops4bad", "boss")
    make_consent_record_audit(seeded_engine, "r10privacyops4", audited_on="2028-01-11")
    done = services_privacyops.review_consent_record_audit(seeded_engine, "r10privacyops4", "boss")
    assert done["state"] == "reviewed"


def test_complete_breach_drill_record_gate(seeded_engine: Engine) -> None:
    make_breach_drill_record(seeded_engine, "r10privacyops5bad", actions_done="6")
    with assert_refusal("breach_drill_short"):
        services_privacyops.complete_breach_drill_record(seeded_engine, "r10privacyops5bad", "boss")
    make_breach_drill_record(seeded_engine, "r10privacyops5", due_on="2028-01-24")
    done = services_privacyops.complete_breach_drill_record(seeded_engine, "r10privacyops5", "boss")
    assert done["state"] == "completed"
