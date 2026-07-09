"""Erosion operations book, checks and CLI assert outcomes."""

from solarline import reports, services_erosionops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_erosion_survey_record,
    make_ground_cover_assessment,
    make_gully_repair_batch,
    make_sediment_fence_check,
    make_topsoil_restoration_record,
)


def _seed_erosionops(engine: Engine) -> None:
    make_erosion_survey_record(engine, "r10erosionops1")
    services_erosionops.review_erosion_survey_record(engine, "r10erosionops1", "boss")
    make_gully_repair_batch(engine, "r10erosionops2")
    services_erosionops.complete_gully_repair_batch(engine, "r10erosionops2", "boss")
    make_ground_cover_assessment(engine, "r10erosionops3")
    services_erosionops.accept_ground_cover_assessment(engine, "r10erosionops3", "boss")
    make_sediment_fence_check(engine, "r10erosionops4")
    services_erosionops.pass_sediment_fence_check(engine, "r10erosionops4", "boss")
    make_topsoil_restoration_record(engine, "r10erosionops5")
    services_erosionops.complete_topsoil_restoration_record(engine, "r10erosionops5", "boss")


def test_erosionops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_erosionops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "erosionops", "2027-12-31")
    assert book["gullies_found"] == 3
    assert book["gully_cost_cents"] == 470000
    assert book["erosion_cover_bp"] == 7600
    assert book["sediment_metres_checked"] == 850
    assert book["topsoil_cost_cents"] == 620000


def test_erosionops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_erosionops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_gullies_over",
            "completed_gully_short",
            "accepted_ground_cover_low",
            "passed_sediment_failed_over",
            "completed_topsoil_short",
        ),
    )
    store.execute("UPDATE erosion_survey_record SET gullies_found = 11 WHERE id = 'r10erosionops1'")
    assert "reviewed_gullies_over" in failing_checks(store)


def test_erosionops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_erosion_survey_record, "r10erosionops1", "erosion_survey_record"
    )
    assert_duplicate(seeded_engine, make_gully_repair_batch, "r10erosionops2", "gully_repair_batch")
    assert_duplicate(
        seeded_engine, make_ground_cover_assessment, "r10erosionops3", "ground_cover_assessment"
    )
    assert_duplicate(
        seeded_engine, make_sediment_fence_check, "r10erosionops4", "sediment_fence_check"
    )
    assert_duplicate(
        seeded_engine,
        make_topsoil_restoration_record,
        "r10erosionops5",
        "topsoil_restoration_record",
    )


def test_erosionops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "erosionops",
        (
            "erosion_survey_record",
            "gully_repair_batch",
            "ground_cover_assessment",
            "sediment_fence_check",
            "topsoil_restoration_record",
        ),
        (
            "gullies_found",
            "gully_cost_cents",
            "erosion_cover_bp",
            "sediment_metres_checked",
            "topsoil_cost_cents",
        ),
    )
