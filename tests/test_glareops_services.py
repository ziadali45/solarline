"""Glare operations workflow gates assert outcomes."""

from solarline import services_glareops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_glint_assessment_record = _conftest.make_glint_assessment_record
make_screening_planting_round = _conftest.make_screening_planting_round
make_receptor_complaint_review = _conftest.make_receptor_complaint_review
make_screening_fence_check = _conftest.make_screening_fence_check
make_aviation_glare_notice = _conftest.make_aviation_glare_notice


def test_review_glint_assessment_record_gate(seeded_engine: Engine) -> None:
    make_glint_assessment_record(seeded_engine, "r10glareops1bad", receptors_affected="40")
    with assert_refusal("glare_receptors_over"):
        services_glareops.review_glint_assessment_record(seeded_engine, "r10glareops1bad", "boss")
    make_glint_assessment_record(seeded_engine, "r10glareops1", assessed_on="2028-01-11")
    done = services_glareops.review_glint_assessment_record(seeded_engine, "r10glareops1", "boss")
    assert done["state"] == "reviewed"


def test_complete_screening_planting_round_gate(seeded_engine: Engine) -> None:
    make_screening_planting_round(seeded_engine, "r10glareops2bad", plants_set="210")
    with assert_refusal("screening_planting_short"):
        services_glareops.complete_screening_planting_round(
            seeded_engine, "r10glareops2bad", "boss"
        )
    make_screening_planting_round(seeded_engine, "r10glareops2", due_on="2028-01-29")
    done = services_glareops.complete_screening_planting_round(
        seeded_engine, "r10glareops2", "boss"
    )
    assert done["state"] == "completed"


def test_complete_receptor_complaint_review_gate(seeded_engine: Engine) -> None:
    make_receptor_complaint_review(seeded_engine, "r10glareops3bad", complaints_reviewed="3")
    with assert_refusal("glare_complaint_short"):
        services_glareops.complete_receptor_complaint_review(
            seeded_engine, "r10glareops3bad", "boss"
        )
    make_receptor_complaint_review(seeded_engine, "r10glareops3", due_on="2028-01-30")
    done = services_glareops.complete_receptor_complaint_review(
        seeded_engine, "r10glareops3", "boss"
    )
    assert done["state"] == "completed"


def test_verify_screening_fence_check_gate(seeded_engine: Engine) -> None:
    make_screening_fence_check(seeded_engine, "r10glareops4bad", panels_damaged="130")
    with assert_refusal("screening_panels_over"):
        services_glareops.verify_screening_fence_check(seeded_engine, "r10glareops4bad", "boss")
    make_screening_fence_check(seeded_engine, "r10glareops4", checked_on="2028-01-14")
    done = services_glareops.verify_screening_fence_check(seeded_engine, "r10glareops4", "boss")
    assert done["state"] == "verified"


def test_complete_aviation_glare_notice_gate(seeded_engine: Engine) -> None:
    make_aviation_glare_notice(seeded_engine, "r10glareops5bad", notices_sent="5")
    with assert_refusal("aviation_notice_short"):
        services_glareops.complete_aviation_glare_notice(seeded_engine, "r10glareops5bad", "boss")
    make_aviation_glare_notice(seeded_engine, "r10glareops5", due_on="2028-02-12")
    done = services_glareops.complete_aviation_glare_notice(seeded_engine, "r10glareops5", "boss")
    assert done["state"] == "completed"
