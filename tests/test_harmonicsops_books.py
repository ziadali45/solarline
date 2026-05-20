"""Harmonics operations book, checks and CLI assert outcomes."""

from solarline import reports, services_harmonicsops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_capacitor_bank_check,
    make_filter_tuning_record,
    make_flicker_assessment,
    make_harmonic_survey,
    make_power_quality_report,
)


def _seed_harmonicsops(engine: Engine) -> None:
    make_harmonic_survey(engine, "r10harmonicsops1")
    services_harmonicsops.review_harmonic_survey(engine, "r10harmonicsops1", "boss")
    make_filter_tuning_record(engine, "r10harmonicsops2")
    services_harmonicsops.complete_filter_tuning_record(engine, "r10harmonicsops2", "boss")
    make_flicker_assessment(engine, "r10harmonicsops3")
    services_harmonicsops.accept_flicker_assessment(engine, "r10harmonicsops3", "boss")
    make_capacitor_bank_check(engine, "r10harmonicsops4")
    services_harmonicsops.pass_capacitor_bank_check(engine, "r10harmonicsops4", "boss")
    make_power_quality_report(engine, "r10harmonicsops5")
    services_harmonicsops.accept_power_quality_report(engine, "r10harmonicsops5", "boss")


def test_harmonicsops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_harmonicsops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "harmonicsops", "2027-12-31")
    assert book["thd_bp"] == 320
    assert book["filter_tuning_cost_cents"] == 640000
    assert book["flicker_milli"] == 640
    assert book["capacitor_cans_checked"] == 36
    assert book["pq_events"] == 4


def test_harmonicsops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_harmonicsops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_thd_over",
            "completed_filter_tuning_short",
            "accepted_flicker_over",
            "passed_capacitor_failures_over",
            "accepted_pq_events_over",
        ),
    )
    store.execute("UPDATE harmonic_survey SET thd_bp = 760 WHERE id = 'r10harmonicsops1'")
    assert "reviewed_thd_over" in failing_checks(store)


def test_harmonicsops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_harmonic_survey, "r10harmonicsops1", "harmonic_survey")
    assert_duplicate(
        seeded_engine, make_filter_tuning_record, "r10harmonicsops2", "filter_tuning_record"
    )
    assert_duplicate(
        seeded_engine, make_flicker_assessment, "r10harmonicsops3", "flicker_assessment"
    )
    assert_duplicate(
        seeded_engine, make_capacitor_bank_check, "r10harmonicsops4", "capacitor_bank_check"
    )
    assert_duplicate(
        seeded_engine, make_power_quality_report, "r10harmonicsops5", "power_quality_report"
    )


def test_harmonicsops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "harmonicsops",
        (
            "harmonic_survey",
            "filter_tuning_record",
            "flicker_assessment",
            "capacitor_bank_check",
            "power_quality_report",
        ),
        (
            "thd_bp",
            "filter_tuning_cost_cents",
            "flicker_milli",
            "capacitor_cans_checked",
            "pq_events",
        ),
    )
