"""Wind operations book, checks and CLI assert outcomes."""

from solarline import reports, services_windops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_anemometer_check,
    make_clamp_replacement,
    make_storm_securing,
    make_uplift_review,
    make_wind_damage_survey,
)


def _seed_windops(engine: Engine) -> None:
    make_anemometer_check(engine, "r9windops1")
    services_windops.verify_anemometer_check(engine, "r9windops1", "boss")
    make_uplift_review(engine, "r9windops2")
    services_windops.accept_uplift_review(engine, "r9windops2", "boss")
    make_storm_securing(engine, "r9windops3")
    services_windops.verify_storm_securing(engine, "r9windops3", "boss")
    make_wind_damage_survey(engine, "r9windops4")
    services_windops.review_wind_damage_survey(engine, "r9windops4", "boss")
    make_clamp_replacement(engine, "r9windops5")
    services_windops.complete_clamp_replacement(engine, "r9windops5", "boss")


def test_windops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_windops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "windops", "2027-12-31")
    assert book["anemometer_checks"] == 1
    assert book["uplift_reviews"] == 1
    assert book["items_secured"] == 86
    assert book["panels_checked"] == 1200
    assert book["clamp_cost_cents"] == 530000


def test_windops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_windops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_anemometer_error_over",
            "accepted_uplift_short",
            "verified_storm_securing_short",
            "reviewed_wind_damage_over",
            "completed_clamp_replacement_short",
        ),
    )
    store.execute("UPDATE anemometer_check SET reading_error_bp = 900 WHERE id = 'r9windops1'")
    assert "verified_anemometer_error_over" in failing_checks(store)


def test_windops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_anemometer_check, "r9windops1", "anemometer_check")
    assert_duplicate(seeded_engine, make_uplift_review, "r9windops2", "uplift_review")
    assert_duplicate(seeded_engine, make_storm_securing, "r9windops3", "storm_securing")
    assert_duplicate(seeded_engine, make_wind_damage_survey, "r9windops4", "wind_damage_survey")
    assert_duplicate(seeded_engine, make_clamp_replacement, "r9windops5", "clamp_replacement")


def test_windops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "windops",
        (
            "anemometer_check",
            "uplift_review",
            "storm_securing",
            "wind_damage_survey",
            "clamp_replacement",
        ),
        (
            "anemometer_checks",
            "uplift_reviews",
            "items_secured",
            "panels_checked",
            "clamp_cost_cents",
        ),
    )
