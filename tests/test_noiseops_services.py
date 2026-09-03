"""Noise operations workflow gates assert outcomes."""

from solarline import services_noiseops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_acoustic_survey_record = _conftest.make_acoustic_survey_record
make_noise_complaint_investigation = _conftest.make_noise_complaint_investigation
make_acoustic_barrier_check = _conftest.make_acoustic_barrier_check
make_inverter_hum_audit = _conftest.make_inverter_hum_audit
make_night_noise_monitoring = _conftest.make_night_noise_monitoring


def test_review_acoustic_survey_record_gate(seeded_engine: Engine) -> None:
    make_acoustic_survey_record(seeded_engine, "r10noiseops1bad", decibels_measured="57")
    with assert_refusal("noise_over_limit"):
        services_noiseops.review_acoustic_survey_record(seeded_engine, "r10noiseops1bad", "boss")
    make_acoustic_survey_record(seeded_engine, "r10noiseops1", surveyed_on="2028-01-11")
    done = services_noiseops.review_acoustic_survey_record(seeded_engine, "r10noiseops1", "boss")
    assert done["state"] == "reviewed"


def test_complete_noise_complaint_investigation_gate(seeded_engine: Engine) -> None:
    make_noise_complaint_investigation(
        seeded_engine, "r10noiseops2bad", complaints_investigated="4"
    )
    with assert_refusal("noise_complaint_short"):
        services_noiseops.complete_noise_complaint_investigation(
            seeded_engine, "r10noiseops2bad", "boss"
        )
    make_noise_complaint_investigation(seeded_engine, "r10noiseops2", due_on="2028-01-29")
    done = services_noiseops.complete_noise_complaint_investigation(
        seeded_engine, "r10noiseops2", "boss"
    )
    assert done["state"] == "completed"


def test_verify_acoustic_barrier_check_gate(seeded_engine: Engine) -> None:
    make_acoustic_barrier_check(seeded_engine, "r10noiseops3bad", panels_damaged="110")
    with assert_refusal("barrier_panels_over"):
        services_noiseops.verify_acoustic_barrier_check(seeded_engine, "r10noiseops3bad", "boss")
    make_acoustic_barrier_check(seeded_engine, "r10noiseops3", checked_on="2028-01-13")
    done = services_noiseops.verify_acoustic_barrier_check(seeded_engine, "r10noiseops3", "boss")
    assert done["state"] == "verified"


def test_review_inverter_hum_audit_gate(seeded_engine: Engine) -> None:
    make_inverter_hum_audit(seeded_engine, "r10noiseops4bad", units_noisy="48")
    with assert_refusal("noisy_units_over"):
        services_noiseops.review_inverter_hum_audit(seeded_engine, "r10noiseops4bad", "boss")
    make_inverter_hum_audit(seeded_engine, "r10noiseops4", audited_on="2028-01-25")
    done = services_noiseops.review_inverter_hum_audit(seeded_engine, "r10noiseops4", "boss")
    assert done["state"] == "reviewed"


def test_complete_night_noise_monitoring_gate(seeded_engine: Engine) -> None:
    make_night_noise_monitoring(seeded_engine, "r10noiseops5bad", nights_monitored="6")
    with assert_refusal("night_noise_short"):
        services_noiseops.complete_night_noise_monitoring(seeded_engine, "r10noiseops5bad", "boss")
    make_night_noise_monitoring(seeded_engine, "r10noiseops5", due_on="2028-01-31")
    done = services_noiseops.complete_night_noise_monitoring(seeded_engine, "r10noiseops5", "boss")
    assert done["state"] == "completed"
