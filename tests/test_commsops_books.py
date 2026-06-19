"""Communications operations book, checks and CLI assert outcomes."""

from solarline import reports, services_commsops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_antenna_alignment_check,
    make_comms_cabinet_service,
    make_fibre_loss_test,
    make_network_latency_review,
    make_radio_survey_record,
)


def _seed_commsops(engine: Engine) -> None:
    make_fibre_loss_test(engine, "r10commsops1")
    services_commsops.pass_fibre_loss_test(engine, "r10commsops1", "boss")
    make_radio_survey_record(engine, "r10commsops2")
    services_commsops.review_radio_survey_record(engine, "r10commsops2", "boss")
    make_network_latency_review(engine, "r10commsops3")
    services_commsops.accept_network_latency_review(engine, "r10commsops3", "boss")
    make_antenna_alignment_check(engine, "r10commsops4")
    services_commsops.pass_antenna_alignment_check(engine, "r10commsops4", "boss")
    make_comms_cabinet_service(engine, "r10commsops5")
    services_commsops.complete_comms_cabinet_service(engine, "r10commsops5", "boss")


def test_commsops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_commsops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "commsops", "2027-12-31")
    assert book["fibre_loss_mdb"] == 1800
    assert book["radio_signal_loss_db"] == 68
    assert book["latency_ms"] == 46
    assert book["antennas_checked"] == 16
    assert book["cabinet_cost_cents"] == 270000


def test_commsops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_commsops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_fibre_loss_over",
            "reviewed_radio_signal_low",
            "accepted_latency_over",
            "passed_misaligned_over",
            "completed_cabinet_short",
        ),
    )
    store.execute("UPDATE fibre_loss_test SET loss_mdb = 4700 WHERE id = 'r10commsops1'")
    assert "passed_fibre_loss_over" in failing_checks(store)


def test_commsops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_fibre_loss_test, "r10commsops1", "fibre_loss_test")
    assert_duplicate(seeded_engine, make_radio_survey_record, "r10commsops2", "radio_survey_record")
    assert_duplicate(
        seeded_engine, make_network_latency_review, "r10commsops3", "network_latency_review"
    )
    assert_duplicate(
        seeded_engine, make_antenna_alignment_check, "r10commsops4", "antenna_alignment_check"
    )
    assert_duplicate(
        seeded_engine, make_comms_cabinet_service, "r10commsops5", "comms_cabinet_service"
    )


def test_commsops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "commsops",
        (
            "fibre_loss_test",
            "radio_survey_record",
            "network_latency_review",
            "antenna_alignment_check",
            "comms_cabinet_service",
        ),
        (
            "fibre_loss_mdb",
            "radio_signal_loss_db",
            "latency_ms",
            "antennas_checked",
            "cabinet_cost_cents",
        ),
    )
