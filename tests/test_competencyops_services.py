"""Competency operations workflow gates assert outcomes."""

from solarline import services_competencyops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_authorisation_renewal_record = _conftest.make_authorisation_renewal_record
make_refresher_training_batch = _conftest.make_refresher_training_batch
make_competency_assessment_record = _conftest.make_competency_assessment_record
make_permit_holder_audit = _conftest.make_permit_holder_audit
make_induction_completion_record = _conftest.make_induction_completion_record


def test_complete_authorisation_renewal_record_gate(seeded_engine: Engine) -> None:
    make_authorisation_renewal_record(seeded_engine, "r10competencyops1bad", renewals_done="7")
    with assert_refusal("authorisation_renewal_short"):
        services_competencyops.complete_authorisation_renewal_record(
            seeded_engine, "r10competencyops1bad", "boss"
        )
    make_authorisation_renewal_record(seeded_engine, "r10competencyops1", due_on="2028-01-28")
    done = services_competencyops.complete_authorisation_renewal_record(
        seeded_engine, "r10competencyops1", "boss"
    )
    assert done["state"] == "completed"


def test_complete_refresher_training_batch_gate(seeded_engine: Engine) -> None:
    make_refresher_training_batch(seeded_engine, "r10competencyops2bad", staff_trained="15")
    with assert_refusal("refresher_training_short"):
        services_competencyops.complete_refresher_training_batch(
            seeded_engine, "r10competencyops2bad", "boss"
        )
    make_refresher_training_batch(seeded_engine, "r10competencyops2", due_on="2028-01-29")
    done = services_competencyops.complete_refresher_training_batch(
        seeded_engine, "r10competencyops2", "boss"
    )
    assert done["state"] == "completed"


def test_review_competency_assessment_record_gate(seeded_engine: Engine) -> None:
    make_competency_assessment_record(seeded_engine, "r10competencyops3bad", passed="30")
    with assert_refusal("passed_over_assessed"):
        services_competencyops.review_competency_assessment_record(
            seeded_engine, "r10competencyops3bad", "boss"
        )
    make_competency_assessment_record(seeded_engine, "r10competencyops3", assessed_on="2028-01-13")
    done = services_competencyops.review_competency_assessment_record(
        seeded_engine, "r10competencyops3", "boss"
    )
    assert done["state"] == "reviewed"


def test_review_permit_holder_audit_gate(seeded_engine: Engine) -> None:
    make_permit_holder_audit(seeded_engine, "r10competencyops4bad", holders_expired="48")
    with assert_refusal("expired_holders_over"):
        services_competencyops.review_permit_holder_audit(
            seeded_engine, "r10competencyops4bad", "boss"
        )
    make_permit_holder_audit(seeded_engine, "r10competencyops4", audited_on="2028-01-17")
    done = services_competencyops.review_permit_holder_audit(
        seeded_engine, "r10competencyops4", "boss"
    )
    assert done["state"] == "reviewed"


def test_complete_induction_completion_record_gate(seeded_engine: Engine) -> None:
    make_induction_completion_record(seeded_engine, "r10competencyops5bad", inductions_done="10")
    with assert_refusal("induction_short"):
        services_competencyops.complete_induction_completion_record(
            seeded_engine, "r10competencyops5bad", "boss"
        )
    make_induction_completion_record(seeded_engine, "r10competencyops5", due_on="2028-01-31")
    done = services_competencyops.complete_induction_completion_record(
        seeded_engine, "r10competencyops5", "boss"
    )
    assert done["state"] == "completed"
