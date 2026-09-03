"""Pest operations book, checks and CLI assert outcomes."""

from solarline import reports, services_pestops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bird_deterrent_install,
    make_cable_gnaw_inspection,
    make_nesting_survey,
    make_pest_treatment_record,
    make_rodent_control_visit,
)


def _seed_pestops(engine: Engine) -> None:
    make_bird_deterrent_install(engine, "r10pestops1")
    services_pestops.complete_bird_deterrent_install(engine, "r10pestops1", "boss")
    make_nesting_survey(engine, "r10pestops2")
    services_pestops.review_nesting_survey(engine, "r10pestops2", "boss")
    make_rodent_control_visit(engine, "r10pestops3")
    services_pestops.complete_rodent_control_visit(engine, "r10pestops3", "boss")
    make_cable_gnaw_inspection(engine, "r10pestops4")
    services_pestops.pass_cable_gnaw_inspection(engine, "r10pestops4", "boss")
    make_pest_treatment_record(engine, "r10pestops5")
    services_pestops.verify_pest_treatment_record(engine, "r10pestops5", "boss")


def test_pestops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_pestops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "pestops", "2027-12-31")
    assert book["deterrent_cost_cents"] == 410000
    assert book["nests_found"] == 2
    assert book["rodent_stations_checked"] == 48
    assert book["gnaw_cables_checked"] == 180
    assert book["pest_treatment_cost_cents"] == 180000


def test_pestops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_pestops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_deterrent_short",
            "reviewed_nests_over",
            "completed_rodent_visit_short",
            "passed_gnaw_damage_over",
            "verified_pest_treatment_short",
        ),
    )
    store.execute("UPDATE bird_deterrent_install SET units_installed = 90 WHERE id = 'r10pestops1'")
    assert "completed_deterrent_short" in failing_checks(store)


def test_pestops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_bird_deterrent_install, "r10pestops1", "bird_deterrent_install"
    )
    assert_duplicate(seeded_engine, make_nesting_survey, "r10pestops2", "nesting_survey")
    assert_duplicate(
        seeded_engine, make_rodent_control_visit, "r10pestops3", "rodent_control_visit"
    )
    assert_duplicate(
        seeded_engine, make_cable_gnaw_inspection, "r10pestops4", "cable_gnaw_inspection"
    )
    assert_duplicate(
        seeded_engine, make_pest_treatment_record, "r10pestops5", "pest_treatment_record"
    )


def test_pestops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "pestops",
        (
            "bird_deterrent_install",
            "nesting_survey",
            "rodent_control_visit",
            "cable_gnaw_inspection",
            "pest_treatment_record",
        ),
        (
            "deterrent_cost_cents",
            "nests_found",
            "rodent_stations_checked",
            "gnaw_cables_checked",
            "pest_treatment_cost_cents",
        ),
    )
