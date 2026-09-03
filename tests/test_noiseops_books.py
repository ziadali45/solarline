"""Noise operations book, checks and CLI assert outcomes."""

from solarline import reports, services_noiseops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_acoustic_barrier_check,
    make_acoustic_survey_record,
    make_inverter_hum_audit,
    make_night_noise_monitoring,
    make_noise_complaint_investigation,
)


def _seed_noiseops(engine: Engine) -> None:
    make_acoustic_survey_record(engine, "r10noiseops1")
    services_noiseops.review_acoustic_survey_record(engine, "r10noiseops1", "boss")
    make_noise_complaint_investigation(engine, "r10noiseops2")
    services_noiseops.complete_noise_complaint_investigation(engine, "r10noiseops2", "boss")
    make_acoustic_barrier_check(engine, "r10noiseops3")
    services_noiseops.verify_acoustic_barrier_check(engine, "r10noiseops3", "boss")
    make_inverter_hum_audit(engine, "r10noiseops4")
    services_noiseops.review_inverter_hum_audit(engine, "r10noiseops4", "boss")
    make_night_noise_monitoring(engine, "r10noiseops5")
    services_noiseops.complete_night_noise_monitoring(engine, "r10noiseops5", "boss")


def test_noiseops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_noiseops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "noiseops", "2027-12-31")
    assert book["noise_decibels_measured"] == 38
    assert book["noise_complaints_investigated"] == 9
    assert book["barrier_panels_checked"] == 84
    assert book["hum_units_checked"] == 36
    assert book["nights_monitored"] == 14


def test_noiseops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_noiseops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_noise_over",
            "completed_noise_complaint_short",
            "verified_barrier_over",
            "reviewed_hum_over",
            "completed_night_noise_short",
        ),
    )
    store.execute(
        "UPDATE acoustic_survey_record SET decibels_measured = 57 WHERE id = 'r10noiseops1'"
    )
    assert "reviewed_noise_over" in failing_checks(store)


def test_noiseops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_acoustic_survey_record, "r10noiseops1", "acoustic_survey_record"
    )
    assert_duplicate(
        seeded_engine,
        make_noise_complaint_investigation,
        "r10noiseops2",
        "noise_complaint_investigation",
    )
    assert_duplicate(
        seeded_engine, make_acoustic_barrier_check, "r10noiseops3", "acoustic_barrier_check"
    )
    assert_duplicate(seeded_engine, make_inverter_hum_audit, "r10noiseops4", "inverter_hum_audit")
    assert_duplicate(
        seeded_engine, make_night_noise_monitoring, "r10noiseops5", "night_noise_monitoring"
    )


def test_noiseops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "noiseops",
        (
            "acoustic_survey_record",
            "noise_complaint_investigation",
            "acoustic_barrier_check",
            "inverter_hum_audit",
            "night_noise_monitoring",
        ),
        (
            "noise_decibels_measured",
            "noise_complaints_investigated",
            "barrier_panels_checked",
            "hum_units_checked",
            "nights_monitored",
        ),
    )
