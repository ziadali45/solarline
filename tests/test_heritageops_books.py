"""Heritage operations book, checks and CLI assert outcomes."""

from solarline import reports, services_heritageops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_exclusion_zone_audit,
    make_finds_processing_record,
    make_heritage_condition_survey,
    make_listed_structure_check,
    make_watching_brief_record,
)


def _seed_heritageops(engine: Engine) -> None:
    make_watching_brief_record(engine, "r10heritageops1")
    services_heritageops.complete_watching_brief_record(engine, "r10heritageops1", "boss")
    make_listed_structure_check(engine, "r10heritageops2")
    services_heritageops.verify_listed_structure_check(engine, "r10heritageops2", "boss")
    make_finds_processing_record(engine, "r10heritageops3")
    services_heritageops.complete_finds_processing_record(engine, "r10heritageops3", "boss")
    make_heritage_condition_survey(engine, "r10heritageops4")
    services_heritageops.review_heritage_condition_survey(engine, "r10heritageops4", "boss")
    make_exclusion_zone_audit(engine, "r10heritageops5")
    services_heritageops.review_exclusion_zone_audit(engine, "r10heritageops5", "boss")


def test_heritageops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_heritageops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "heritageops", "2027-12-31")
    assert book["watching_brief_days"] == 18
    assert book["listed_structures_checked"] == 9
    assert book["finds_processed"] == 146
    assert book["heritage_features_surveyed"] == 34
    assert book["exclusion_zones_checked"] == 13


def test_heritageops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_heritageops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_watching_brief_short",
            "verified_structures_over",
            "completed_finds_short",
            "reviewed_heritage_over",
            "reviewed_zones_over",
        ),
    )
    store.execute("UPDATE watching_brief_record SET days_covered = 7 WHERE id = 'r10heritageops1'")
    assert "completed_watching_brief_short" in failing_checks(store)


def test_heritageops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_watching_brief_record, "r10heritageops1", "watching_brief_record"
    )
    assert_duplicate(
        seeded_engine, make_listed_structure_check, "r10heritageops2", "listed_structure_check"
    )
    assert_duplicate(
        seeded_engine, make_finds_processing_record, "r10heritageops3", "finds_processing_record"
    )
    assert_duplicate(
        seeded_engine,
        make_heritage_condition_survey,
        "r10heritageops4",
        "heritage_condition_survey",
    )
    assert_duplicate(
        seeded_engine, make_exclusion_zone_audit, "r10heritageops5", "exclusion_zone_audit"
    )


def test_heritageops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "heritageops",
        (
            "watching_brief_record",
            "listed_structure_check",
            "finds_processing_record",
            "heritage_condition_survey",
            "exclusion_zone_audit",
        ),
        (
            "watching_brief_days",
            "listed_structures_checked",
            "finds_processed",
            "heritage_features_surveyed",
            "exclusion_zones_checked",
        ),
    )
