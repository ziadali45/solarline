"""SCADA operations workflow gates assert outcomes."""

from solarline import services_scadaops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_scada_alarm_triage = _conftest.make_scada_alarm_triage
make_historian_data_backfill = _conftest.make_historian_data_backfill
make_rtu_polling_audit = _conftest.make_rtu_polling_audit
make_scada_time_sync_check = _conftest.make_scada_time_sync_check
make_tag_mapping_review = _conftest.make_tag_mapping_review
make_network_latency_probe = _conftest.make_network_latency_probe
make_data_completeness_report = _conftest.make_data_completeness_report
make_inverter_control_command = _conftest.make_inverter_control_command
make_scada_access_review = _conftest.make_scada_access_review
make_alarm_threshold_tuning = _conftest.make_alarm_threshold_tuning


def test_complete_scada_alarm_triage_gate(seeded_engine: Engine) -> None:
    make_scada_alarm_triage(seeded_engine, "r9scadaops1bad", alarms_triaged="23")
    with assert_refusal("alarm_triage_short"):
        services_scadaops.complete_scada_alarm_triage(seeded_engine, "r9scadaops1bad", "boss")
    make_scada_alarm_triage(seeded_engine, "r9scadaops1", triaged_on="2027-11-03")
    done = services_scadaops.complete_scada_alarm_triage(seeded_engine, "r9scadaops1", "boss")
    assert done["state"] == "completed"


def test_verify_historian_data_backfill_gate(seeded_engine: Engine) -> None:
    make_historian_data_backfill(seeded_engine, "r9scadaops2bad", records_backfilled="9200")
    with assert_refusal("historian_backfill_short"):
        services_scadaops.verify_historian_data_backfill(seeded_engine, "r9scadaops2bad", "boss")
    make_historian_data_backfill(seeded_engine, "r9scadaops2", backfilled_on="2027-11-04")
    done = services_scadaops.verify_historian_data_backfill(seeded_engine, "r9scadaops2", "boss")
    assert done["state"] == "verified"


def test_pass_rtu_polling_audit_gate(seeded_engine: Engine) -> None:
    make_rtu_polling_audit(seeded_engine, "r9scadaops3bad", rtus_polled="31")
    with assert_refusal("rtu_polling_short"):
        services_scadaops.pass_rtu_polling_audit(seeded_engine, "r9scadaops3bad", "boss")
    make_rtu_polling_audit(seeded_engine, "r9scadaops3", polled_on="2027-11-05")
    done = services_scadaops.pass_rtu_polling_audit(seeded_engine, "r9scadaops3", "boss")
    assert done["state"] == "passed"


def test_validate_scada_time_sync_check_gate(seeded_engine: Engine) -> None:
    make_scada_time_sync_check(seeded_engine, "r9scadaops4bad", clock_drift_ms="1400")
    with assert_refusal("clock_drift_over"):
        services_scadaops.validate_scada_time_sync_check(seeded_engine, "r9scadaops4bad", "boss")
    make_scada_time_sync_check(seeded_engine, "r9scadaops4", synced_on="2027-11-06")
    done = services_scadaops.validate_scada_time_sync_check(seeded_engine, "r9scadaops4", "boss")
    assert done["state"] == "validated"


def test_review_tag_mapping_review_gate(seeded_engine: Engine) -> None:
    make_tag_mapping_review(seeded_engine, "r9scadaops5bad", mapping_errors="28")
    with assert_refusal("tag_mapping_errors_over"):
        services_scadaops.review_tag_mapping_review(seeded_engine, "r9scadaops5bad", "boss")
    make_tag_mapping_review(seeded_engine, "r9scadaops5", reviewed_on="2027-11-07")
    done = services_scadaops.review_tag_mapping_review(seeded_engine, "r9scadaops5", "boss")
    assert done["state"] == "reviewed"


def test_measure_network_latency_probe_gate(seeded_engine: Engine) -> None:
    make_network_latency_probe(seeded_engine, "r9scadaops6bad", latency_ms="610")
    with assert_refusal("network_latency_over"):
        services_scadaops.measure_network_latency_probe(seeded_engine, "r9scadaops6bad", "boss")
    make_network_latency_probe(seeded_engine, "r9scadaops6", probed_on="2027-11-08")
    done = services_scadaops.measure_network_latency_probe(seeded_engine, "r9scadaops6", "boss")
    assert done["state"] == "measured"


def test_publish_data_completeness_report_gate(seeded_engine: Engine) -> None:
    make_data_completeness_report(seeded_engine, "r9scadaops7bad", completeness_score_bp="8900")
    with assert_refusal("data_completeness_short"):
        services_scadaops.publish_data_completeness_report(seeded_engine, "r9scadaops7bad", "boss")
    make_data_completeness_report(seeded_engine, "r9scadaops7", reported_on="2027-11-09")
    done = services_scadaops.publish_data_completeness_report(seeded_engine, "r9scadaops7", "boss")
    assert done["state"] == "published"


def test_dispatch_inverter_control_command_gate(seeded_engine: Engine) -> None:
    make_inverter_control_command(seeded_engine, "r9scadaops8bad", commands_acknowledged="5")
    with assert_refusal("control_commands_unacked"):
        services_scadaops.dispatch_inverter_control_command(seeded_engine, "r9scadaops8bad", "boss")
    make_inverter_control_command(seeded_engine, "r9scadaops8", commanded_on="2027-11-10")
    done = services_scadaops.dispatch_inverter_control_command(seeded_engine, "r9scadaops8", "boss")
    assert done["state"] == "dispatched"


def test_approve_scada_access_review_gate(seeded_engine: Engine) -> None:
    make_scada_access_review(seeded_engine, "r9scadaops9bad", accounts_reviewed="17")
    with assert_refusal("access_review_short"):
        services_scadaops.approve_scada_access_review(seeded_engine, "r9scadaops9bad", "boss")
    make_scada_access_review(seeded_engine, "r9scadaops9", due_on="2027-11-15")
    done = services_scadaops.approve_scada_access_review(seeded_engine, "r9scadaops9", "boss")
    assert done["state"] == "approved"


def test_authorise_alarm_threshold_tuning_gate(seeded_engine: Engine) -> None:
    make_alarm_threshold_tuning(seeded_engine, "r9scadaops10bad", threshold_changes="20")
    with assert_refusal("threshold_changes_over"):
        services_scadaops.authorise_alarm_threshold_tuning(seeded_engine, "r9scadaops10bad", "boss")
    make_alarm_threshold_tuning(seeded_engine, "r9scadaops10", tuned_on="2027-11-12")
    done = services_scadaops.authorise_alarm_threshold_tuning(seeded_engine, "r9scadaops10", "boss")
    assert done["state"] == "authorised"
