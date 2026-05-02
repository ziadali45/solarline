"""Seismic operations workflow gates assert outcomes."""

from solarline import services_seismicops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_anchor_retorque,
    make_anchorage_check,
    make_foundation_movement_survey,
    make_post_event_inspection,
    make_racking_seismic_review,
)


def test_verify_anchorage_check_gate(seeded_engine: Engine) -> None:
    make_anchorage_check(seeded_engine, "r9seismicops1bad", anchors_loose="900")
    with assert_refusal("loose_anchors_over"):
        services_seismicops.verify_anchorage_check(seeded_engine, "r9seismicops1bad", "boss")
    make_anchorage_check(seeded_engine, "r9seismicops1", checked_on="2027-09-23")
    done = services_seismicops.verify_anchorage_check(seeded_engine, "r9seismicops1", "boss")
    assert done["state"] == "verified"


def test_accept_racking_seismic_review_gate(seeded_engine: Engine) -> None:
    make_racking_seismic_review(seeded_engine, "r9seismicops2bad", capacity_bp="8000")
    with assert_refusal("seismic_capacity_short"):
        services_seismicops.accept_racking_seismic_review(seeded_engine, "r9seismicops2bad", "boss")
    make_racking_seismic_review(seeded_engine, "r9seismicops2", reviewed_on="2027-09-24")
    done = services_seismicops.accept_racking_seismic_review(seeded_engine, "r9seismicops2", "boss")
    assert done["state"] == "accepted"


def test_pass_post_event_inspection_gate(seeded_engine: Engine) -> None:
    make_post_event_inspection(seeded_engine, "r9seismicops3bad", rows_damaged="60")
    with assert_refusal("damaged_rows_over"):
        services_seismicops.pass_post_event_inspection(seeded_engine, "r9seismicops3bad", "boss")
    make_post_event_inspection(seeded_engine, "r9seismicops3", inspected_on="2027-09-25")
    done = services_seismicops.pass_post_event_inspection(seeded_engine, "r9seismicops3", "boss")
    assert done["state"] == "passed"


def test_complete_anchor_retorque_gate(seeded_engine: Engine) -> None:
    make_anchor_retorque(seeded_engine, "r9seismicops4bad", anchors_torqued="140")
    with assert_refusal("retorque_short"):
        services_seismicops.complete_anchor_retorque(seeded_engine, "r9seismicops4bad", "boss")
    make_anchor_retorque(seeded_engine, "r9seismicops4", due_on="2027-10-28")
    done = services_seismicops.complete_anchor_retorque(seeded_engine, "r9seismicops4", "boss")
    assert done["state"] == "completed"


def test_review_foundation_movement_survey_gate(seeded_engine: Engine) -> None:
    make_foundation_movement_survey(seeded_engine, "r9seismicops5bad", movement_mm="28")
    with assert_refusal("movement_over_limit"):
        services_seismicops.review_foundation_movement_survey(
            seeded_engine, "r9seismicops5bad", "boss"
        )
    make_foundation_movement_survey(seeded_engine, "r9seismicops5", surveyed_on="2027-09-26")
    done = services_seismicops.review_foundation_movement_survey(
        seeded_engine, "r9seismicops5", "boss"
    )
    assert done["state"] == "reviewed"
