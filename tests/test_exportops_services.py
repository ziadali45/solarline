"""Export operations workflow gates assert outcomes."""

from solarline import services_exportops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_export_meter_reading = _conftest.make_export_meter_reading
make_curtailment_instruction_log = _conftest.make_curtailment_instruction_log
make_grid_compliance_certificate = _conftest.make_grid_compliance_certificate
make_reactive_power_dispatch = _conftest.make_reactive_power_dispatch
make_frequency_response_event = _conftest.make_frequency_response_event
make_export_limit_breach_review = _conftest.make_export_limit_breach_review
make_connection_agreement_renewal = _conftest.make_connection_agreement_renewal
make_outage_notification_dispatch = _conftest.make_outage_notification_dispatch
make_ramp_rate_assessment = _conftest.make_ramp_rate_assessment
make_power_quality_survey = _conftest.make_power_quality_survey


def test_record_export_meter_reading_gate(seeded_engine: Engine) -> None:
    make_export_meter_reading(seeded_engine, "r9exportops1bad", export_kwh="73500")
    with assert_refusal("export_over_capacity"):
        services_exportops.record_export_meter_reading(seeded_engine, "r9exportops1bad", "boss")
    make_export_meter_reading(seeded_engine, "r9exportops1", read_on="2027-11-03")
    done = services_exportops.record_export_meter_reading(seeded_engine, "r9exportops1", "boss")
    assert done["state"] == "recorded"


def test_acknowledge_curtailment_instruction_log_gate(seeded_engine: Engine) -> None:
    make_curtailment_instruction_log(seeded_engine, "r9exportops2bad", instructions_followed="4")
    with assert_refusal("curtailment_instructions_missed"):
        services_exportops.acknowledge_curtailment_instruction_log(
            seeded_engine, "r9exportops2bad", "boss"
        )
    make_curtailment_instruction_log(seeded_engine, "r9exportops2", instructed_on="2027-11-04")
    done = services_exportops.acknowledge_curtailment_instruction_log(
        seeded_engine, "r9exportops2", "boss"
    )
    assert done["state"] == "acknowledged"


def test_certify_grid_compliance_certificate_gate(seeded_engine: Engine) -> None:
    make_grid_compliance_certificate(seeded_engine, "r9exportops3bad", compliance_score_bp="8800")
    with assert_refusal("grid_compliance_short"):
        services_exportops.certify_grid_compliance_certificate(
            seeded_engine, "r9exportops3bad", "boss"
        )
    make_grid_compliance_certificate(seeded_engine, "r9exportops3", certified_on="2027-11-05")
    done = services_exportops.certify_grid_compliance_certificate(
        seeded_engine, "r9exportops3", "boss"
    )
    assert done["state"] == "certified"


def test_dispatch_reactive_power_dispatch_gate(seeded_engine: Engine) -> None:
    make_reactive_power_dispatch(seeded_engine, "r9exportops4bad", reactive_kvar="2600")
    with assert_refusal("reactive_power_over"):
        services_exportops.dispatch_reactive_power_dispatch(
            seeded_engine, "r9exportops4bad", "boss"
        )
    make_reactive_power_dispatch(seeded_engine, "r9exportops4", dispatched_on="2027-11-06")
    done = services_exportops.dispatch_reactive_power_dispatch(
        seeded_engine, "r9exportops4", "boss"
    )
    assert done["state"] == "dispatched"


def test_review_frequency_response_event_gate(seeded_engine: Engine) -> None:
    make_frequency_response_event(seeded_engine, "r9exportops5bad", response_seconds="18")
    with assert_refusal("frequency_response_late"):
        services_exportops.review_frequency_response_event(seeded_engine, "r9exportops5bad", "boss")
    make_frequency_response_event(seeded_engine, "r9exportops5", responded_on="2027-11-07")
    done = services_exportops.review_frequency_response_event(seeded_engine, "r9exportops5", "boss")
    assert done["state"] == "reviewed"


def test_investigate_export_limit_breach_review_gate(seeded_engine: Engine) -> None:
    make_export_limit_breach_review(seeded_engine, "r9exportops6bad", peak_export_kw="5900")
    with assert_refusal("peak_export_over_limit"):
        services_exportops.investigate_export_limit_breach_review(
            seeded_engine, "r9exportops6bad", "boss"
        )
    make_export_limit_breach_review(seeded_engine, "r9exportops6", reviewed_on="2027-11-08")
    done = services_exportops.investigate_export_limit_breach_review(
        seeded_engine, "r9exportops6", "boss"
    )
    assert done["state"] == "investigated"


def test_approve_connection_agreement_renewal_gate(seeded_engine: Engine) -> None:
    make_connection_agreement_renewal(seeded_engine, "r9exportops7bad", clauses_agreed="19")
    with assert_refusal("connection_clauses_short"):
        services_exportops.approve_connection_agreement_renewal(
            seeded_engine, "r9exportops7bad", "boss"
        )
    make_connection_agreement_renewal(seeded_engine, "r9exportops7", due_on="2027-11-18")
    done = services_exportops.approve_connection_agreement_renewal(
        seeded_engine, "r9exportops7", "boss"
    )
    assert done["state"] == "approved"


def test_send_outage_notification_dispatch_gate(seeded_engine: Engine) -> None:
    make_outage_notification_dispatch(seeded_engine, "r9exportops8bad", notices_sent="64")
    with assert_refusal("outage_notices_short"):
        services_exportops.send_outage_notification_dispatch(
            seeded_engine, "r9exportops8bad", "boss"
        )
    make_outage_notification_dispatch(seeded_engine, "r9exportops8", notified_on="2027-11-10")
    done = services_exportops.send_outage_notification_dispatch(
        seeded_engine, "r9exportops8", "boss"
    )
    assert done["state"] == "sent"


def test_pass_ramp_rate_assessment_gate(seeded_engine: Engine) -> None:
    make_ramp_rate_assessment(seeded_engine, "r9exportops9bad", ramp_kw_per_minute="470")
    with assert_refusal("ramp_rate_over"):
        services_exportops.pass_ramp_rate_assessment(seeded_engine, "r9exportops9bad", "boss")
    make_ramp_rate_assessment(seeded_engine, "r9exportops9", assessed_on="2027-11-11")
    done = services_exportops.pass_ramp_rate_assessment(seeded_engine, "r9exportops9", "boss")
    assert done["state"] == "passed"


def test_verify_power_quality_survey_gate(seeded_engine: Engine) -> None:
    make_power_quality_survey(seeded_engine, "r9exportops10bad", harmonic_distortion_bp="910")
    with assert_refusal("harmonic_distortion_over"):
        services_exportops.verify_power_quality_survey(seeded_engine, "r9exportops10bad", "boss")
    make_power_quality_survey(seeded_engine, "r9exportops10", measured_on="2027-11-12")
    done = services_exportops.verify_power_quality_survey(seeded_engine, "r9exportops10", "boss")
    assert done["state"] == "verified"
