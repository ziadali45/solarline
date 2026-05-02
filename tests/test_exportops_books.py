"""Export operations book, checks and CLI assert outcomes."""

from solarline import reports, services_exportops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_connection_agreement_renewal,
    make_curtailment_instruction_log,
    make_export_limit_breach_review,
    make_export_meter_reading,
    make_frequency_response_event,
    make_grid_compliance_certificate,
    make_outage_notification_dispatch,
    make_power_quality_survey,
    make_ramp_rate_assessment,
    make_reactive_power_dispatch,
)


def _seed_exportops(engine: Engine) -> None:
    make_export_meter_reading(engine, "r9exportops1")
    services_exportops.record_export_meter_reading(engine, "r9exportops1", "boss")
    make_curtailment_instruction_log(engine, "r9exportops2")
    services_exportops.acknowledge_curtailment_instruction_log(engine, "r9exportops2", "boss")
    make_grid_compliance_certificate(engine, "r9exportops3")
    services_exportops.certify_grid_compliance_certificate(engine, "r9exportops3", "boss")
    make_reactive_power_dispatch(engine, "r9exportops4")
    services_exportops.dispatch_reactive_power_dispatch(engine, "r9exportops4", "boss")
    make_frequency_response_event(engine, "r9exportops5")
    services_exportops.review_frequency_response_event(engine, "r9exportops5", "boss")
    make_export_limit_breach_review(engine, "r9exportops6")
    services_exportops.investigate_export_limit_breach_review(engine, "r9exportops6", "boss")
    make_connection_agreement_renewal(engine, "r9exportops7")
    services_exportops.approve_connection_agreement_renewal(engine, "r9exportops7", "boss")
    make_outage_notification_dispatch(engine, "r9exportops8")
    services_exportops.send_outage_notification_dispatch(engine, "r9exportops8", "boss")
    make_ramp_rate_assessment(engine, "r9exportops9")
    services_exportops.pass_ramp_rate_assessment(engine, "r9exportops9", "boss")
    make_power_quality_survey(engine, "r9exportops10")
    services_exportops.verify_power_quality_survey(engine, "r9exportops10", "boss")


def test_exportops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_exportops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "exportops", "2027-12-31")
    assert book["export_kwh_total"] == 48200
    assert book["instructions_followed_total"] == 9
    assert book["grid_compliance_certificates"] == 1
    assert book["reactive_kvar_dispatched"] == 1250
    assert book["frequency_response_events"] == 1
    assert book["peak_export_kw_total"] == 4200
    assert book["connection_clauses_agreed"] == 34
    assert book["outage_notices_sent"] == 120
    assert book["ramp_assessments"] == 1
    assert book["power_quality_surveys"] == 1


def test_exportops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_exportops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "recorded_export_over_capacity",
            "acknowledged_curtailment_instructions_missed",
            "certified_grid_compliance_short",
            "dispatched_reactive_power_over",
            "reviewed_frequency_response_late",
            "investigated_peak_export_over_limit",
            "approved_connection_clauses_short",
            "sent_outage_notices_short",
            "passed_ramp_rate_over",
            "verified_harmonic_distortion_over",
        ),
    )
    store.execute("UPDATE export_meter_reading SET export_kwh = 73500 WHERE id = 'r9exportops1'")
    assert "recorded_export_over_capacity" in failing_checks(store)


def test_exportops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_export_meter_reading, "r9exportops1", "export_meter_reading"
    )
    assert_duplicate(
        seeded_engine,
        make_curtailment_instruction_log,
        "r9exportops2",
        "curtailment_instruction_log",
    )
    assert_duplicate(
        seeded_engine,
        make_grid_compliance_certificate,
        "r9exportops3",
        "grid_compliance_certificate",
    )
    assert_duplicate(
        seeded_engine, make_reactive_power_dispatch, "r9exportops4", "reactive_power_dispatch"
    )
    assert_duplicate(
        seeded_engine, make_frequency_response_event, "r9exportops5", "frequency_response_event"
    )
    assert_duplicate(
        seeded_engine, make_export_limit_breach_review, "r9exportops6", "export_limit_breach_review"
    )
    assert_duplicate(
        seeded_engine,
        make_connection_agreement_renewal,
        "r9exportops7",
        "connection_agreement_renewal",
    )
    assert_duplicate(
        seeded_engine,
        make_outage_notification_dispatch,
        "r9exportops8",
        "outage_notification_dispatch",
    )
    assert_duplicate(
        seeded_engine, make_ramp_rate_assessment, "r9exportops9", "ramp_rate_assessment"
    )
    assert_duplicate(
        seeded_engine, make_power_quality_survey, "r9exportops10", "power_quality_survey"
    )


def test_exportops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "exportops",
        (
            "export_meter_reading",
            "curtailment_instruction_log",
            "grid_compliance_certificate",
            "reactive_power_dispatch",
            "frequency_response_event",
            "export_limit_breach_review",
            "connection_agreement_renewal",
            "outage_notification_dispatch",
            "ramp_rate_assessment",
            "power_quality_survey",
        ),
        (
            "export_kwh_total",
            "instructions_followed_total",
            "grid_compliance_certificates",
            "reactive_kvar_dispatched",
            "frequency_response_events",
            "peak_export_kw_total",
            "connection_clauses_agreed",
            "outage_notices_sent",
            "ramp_assessments",
            "power_quality_surveys",
        ),
    )
