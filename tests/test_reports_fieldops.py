"""Field operations book and drift checks."""

from solarline import checks, reports, services_fieldops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_cleaning_visit, make_vegetation_survey


def test_fieldops_book(seeded_engine: Engine, store: Store) -> None:
    make_cleaning_visit(seeded_engine)
    services_fieldops.complete_cleaning(seeded_engine, "cv1", "2027-05-01", 100, "boss")
    make_cleaning_visit(seeded_engine, "cv2", scheduled_on="2027-04-01")
    make_vegetation_survey(seeded_engine)
    seeded_engine.transition("vegetation_survey", "vs1", "issued", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "fieldops", "2027-05-10")
    assert book["completed_visits"] == 1
    assert book["cleaning_cost_cents"] == 18000
    assert book["avg_soiling_recovery_bp"] == 500
    assert [row["id"] for row in book["overdue_cleaning"]] == ["cv2"]
    assert book["open_vegetation"][0]["action"] == "trim"
    assert book["vegetation_surveys_due"] == 0


def test_fieldops_checks(seeded_engine: Engine, store: Store) -> None:
    make_cleaning_visit(seeded_engine)
    seeded_engine.transition("cleaning_visit", "cv1", "in_progress", "boss")
    seeded_engine.transition("cleaning_visit", "cv1", "completed", "boss")
    make_vegetation_survey(seeded_engine, next_survey_on="2027-06-01")
    seeded_engine.transition("vegetation_survey", "vs1", "issued", "boss")
    result = checks.run_checks(store, "2027-07-01")
    by_name = {row["check"]: row for row in result["checks"]}
    assert by_name["cleaning_completed_without_measure"]["status"] == "fail"
    assert by_name["vegetation_survey_overdue"]["status"] == "fail"
    clean = checks.run_checks(store, "2027-05-10")
    by_name = {row["check"]: row for row in clean["checks"]}
    assert by_name["vegetation_survey_overdue"]["status"] == "pass"
