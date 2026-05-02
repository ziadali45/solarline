"""SCADA operations book, checks and CLI assert outcomes."""

from solarline import reports, services_scadaops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_alarm_threshold_tuning,
    make_data_completeness_report,
    make_historian_data_backfill,
    make_inverter_control_command,
    make_network_latency_probe,
    make_rtu_polling_audit,
    make_scada_access_review,
    make_scada_alarm_triage,
    make_scada_time_sync_check,
    make_tag_mapping_review,
)


def _seed_scadaops(engine: Engine) -> None:
    make_scada_alarm_triage(engine, "r9scadaops1")
    services_scadaops.complete_scada_alarm_triage(engine, "r9scadaops1", "boss")
    make_historian_data_backfill(engine, "r9scadaops2")
    services_scadaops.verify_historian_data_backfill(engine, "r9scadaops2", "boss")
    make_rtu_polling_audit(engine, "r9scadaops3")
    services_scadaops.pass_rtu_polling_audit(engine, "r9scadaops3", "boss")
    make_scada_time_sync_check(engine, "r9scadaops4")
    services_scadaops.validate_scada_time_sync_check(engine, "r9scadaops4", "boss")
    make_tag_mapping_review(engine, "r9scadaops5")
    services_scadaops.review_tag_mapping_review(engine, "r9scadaops5", "boss")
    make_network_latency_probe(engine, "r9scadaops6")
    services_scadaops.measure_network_latency_probe(engine, "r9scadaops6", "boss")
    make_data_completeness_report(engine, "r9scadaops7")
    services_scadaops.publish_data_completeness_report(engine, "r9scadaops7", "boss")
    make_inverter_control_command(engine, "r9scadaops8")
    services_scadaops.dispatch_inverter_control_command(engine, "r9scadaops8", "boss")
    make_scada_access_review(engine, "r9scadaops9")
    services_scadaops.approve_scada_access_review(engine, "r9scadaops9", "boss")
    make_alarm_threshold_tuning(engine, "r9scadaops10")
    services_scadaops.authorise_alarm_threshold_tuning(engine, "r9scadaops10", "boss")


def test_scadaops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_scadaops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "scadaops", "2027-12-31")
    assert book["alarms_triaged_total"] == 57
    assert book["historian_records_backfilled"] == 18400
    assert book["rtus_polled_total"] == 44
    assert book["time_sync_checks"] == 1
    assert book["tag_mapping_reviews"] == 1
    assert book["latency_probes"] == 1
    assert book["completeness_score_total"] == 9850
    assert book["commands_acknowledged_total"] == 12
    assert book["scada_accounts_reviewed"] == 38
    assert book["threshold_changes_total"] == 9


def test_scadaops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_scadaops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_alarm_triage_short",
            "verified_historian_backfill_short",
            "passed_rtu_polling_short",
            "validated_clock_drift_over",
            "reviewed_tag_mapping_errors_over",
            "measured_network_latency_over",
            "published_data_completeness_short",
            "dispatched_control_commands_unacked",
            "approved_access_review_short",
            "authorised_threshold_changes_over",
        ),
    )
    store.execute("UPDATE scada_alarm_triage SET alarms_triaged = 23 WHERE id = 'r9scadaops1'")
    assert "completed_alarm_triage_short" in failing_checks(store)


def test_scadaops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_scada_alarm_triage, "r9scadaops1", "scada_alarm_triage")
    assert_duplicate(
        seeded_engine, make_historian_data_backfill, "r9scadaops2", "historian_data_backfill"
    )
    assert_duplicate(seeded_engine, make_rtu_polling_audit, "r9scadaops3", "rtu_polling_audit")
    assert_duplicate(
        seeded_engine, make_scada_time_sync_check, "r9scadaops4", "scada_time_sync_check"
    )
    assert_duplicate(seeded_engine, make_tag_mapping_review, "r9scadaops5", "tag_mapping_review")
    assert_duplicate(
        seeded_engine, make_network_latency_probe, "r9scadaops6", "network_latency_probe"
    )
    assert_duplicate(
        seeded_engine, make_data_completeness_report, "r9scadaops7", "data_completeness_report"
    )
    assert_duplicate(
        seeded_engine, make_inverter_control_command, "r9scadaops8", "inverter_control_command"
    )
    assert_duplicate(seeded_engine, make_scada_access_review, "r9scadaops9", "scada_access_review")
    assert_duplicate(
        seeded_engine, make_alarm_threshold_tuning, "r9scadaops10", "alarm_threshold_tuning"
    )


def test_scadaops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "scadaops",
        (
            "scada_alarm_triage",
            "historian_data_backfill",
            "rtu_polling_audit",
            "scada_time_sync_check",
            "tag_mapping_review",
            "network_latency_probe",
            "data_completeness_report",
            "inverter_control_command",
            "scada_access_review",
            "alarm_threshold_tuning",
        ),
        (
            "alarms_triaged_total",
            "historian_records_backfilled",
            "rtus_polled_total",
            "time_sync_checks",
            "tag_mapping_reviews",
            "latency_probes",
            "completeness_score_total",
            "commands_acknowledged_total",
            "scada_accounts_reviewed",
            "threshold_changes_total",
        ),
    )
