"""Seismic operations book, checks and CLI assert outcomes."""

from solarline import reports, services_seismicops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_anchor_retorque,
    make_anchorage_check,
    make_foundation_movement_survey,
    make_post_event_inspection,
    make_racking_seismic_review,
)


def _seed_seismicops(engine: Engine) -> None:
    make_anchorage_check(engine, "r9seismicops1")
    services_seismicops.verify_anchorage_check(engine, "r9seismicops1", "boss")
    make_racking_seismic_review(engine, "r9seismicops2")
    services_seismicops.accept_racking_seismic_review(engine, "r9seismicops2", "boss")
    make_post_event_inspection(engine, "r9seismicops3")
    services_seismicops.pass_post_event_inspection(engine, "r9seismicops3", "boss")
    make_anchor_retorque(engine, "r9seismicops4")
    services_seismicops.complete_anchor_retorque(engine, "r9seismicops4", "boss")
    make_foundation_movement_survey(engine, "r9seismicops5")
    services_seismicops.review_foundation_movement_survey(engine, "r9seismicops5", "boss")


def test_seismicops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_seismicops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "seismicops", "2027-12-31")
    assert book["anchors_checked"] == 640
    assert book["seismic_reviews"] == 1
    assert book["rows_inspected"] == 48
    assert book["retorque_cost_cents"] == 410000
    assert book["movement_surveys"] == 1


def test_seismicops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_seismicops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_anchor_looseness_over",
            "accepted_seismic_capacity_short",
            "passed_event_damage_over",
            "completed_retorque_short",
            "reviewed_movement_over",
        ),
    )
    store.execute("UPDATE anchorage_check SET anchors_loose = 900 WHERE id = 'r9seismicops1'")
    assert "verified_anchor_looseness_over" in failing_checks(store)


def test_seismicops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_anchorage_check, "r9seismicops1", "anchorage_check")
    assert_duplicate(
        seeded_engine, make_racking_seismic_review, "r9seismicops2", "racking_seismic_review"
    )
    assert_duplicate(
        seeded_engine, make_post_event_inspection, "r9seismicops3", "post_event_inspection"
    )
    assert_duplicate(seeded_engine, make_anchor_retorque, "r9seismicops4", "anchor_retorque")
    assert_duplicate(
        seeded_engine,
        make_foundation_movement_survey,
        "r9seismicops5",
        "foundation_movement_survey",
    )


def test_seismicops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "seismicops",
        (
            "anchorage_check",
            "racking_seismic_review",
            "post_event_inspection",
            "anchor_retorque",
            "foundation_movement_survey",
        ),
        (
            "anchors_checked",
            "seismic_reviews",
            "rows_inspected",
            "retorque_cost_cents",
            "movement_surveys",
        ),
    )
