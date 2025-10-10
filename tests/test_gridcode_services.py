"""Grid code compliance workflow gates assert outcomes."""

from solarline import services_gridcode
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_frequency_response_test,
    make_harmonic_assessment,
    make_power_quality_measurement,
    make_voltage_dip_test,
)


def test_accept_frequency_response_gate(seeded_engine: Engine) -> None:
    make_frequency_response_test(seeded_engine, "r8gridcode1bad", response_ms="400")
    seeded_engine.transition("frequency_response_test", "r8gridcode1bad", "performed", "boss")
    with assert_refusal("frequency_response_short"):
        services_gridcode.accept_frequency_response(seeded_engine, "r8gridcode1bad", "boss")
    make_frequency_response_test(seeded_engine, "r8gridcode1", tested_on="2027-08-15")
    seeded_engine.transition("frequency_response_test", "r8gridcode1", "performed", "boss")
    done = services_gridcode.accept_frequency_response(seeded_engine, "r8gridcode1", "boss")
    assert done["state"] == "accepted"


def test_accept_voltage_dip_gate(seeded_engine: Engine) -> None:
    make_voltage_dip_test(seeded_engine, "r8gridcode2bad", outcome="tripped")
    seeded_engine.transition("voltage_dip_test", "r8gridcode2bad", "performed", "boss")
    with assert_refusal("voltage_dip_failed"):
        services_gridcode.accept_voltage_dip(seeded_engine, "r8gridcode2bad", "boss")
    make_voltage_dip_test(seeded_engine, "r8gridcode2", tested_on="2027-08-15")
    seeded_engine.transition("voltage_dip_test", "r8gridcode2", "performed", "boss")
    done = services_gridcode.accept_voltage_dip(seeded_engine, "r8gridcode2", "boss")
    assert done["state"] == "accepted"


def test_report_power_quality_gate(seeded_engine: Engine) -> None:
    make_power_quality_measurement(seeded_engine, "r8gridcode3bad", voltage_deviation_bp="900")
    seeded_engine.transition("power_quality_measurement", "r8gridcode3bad", "analysed", "boss")
    with assert_refusal("power_quality_verdict_mismatch"):
        services_gridcode.report_power_quality(seeded_engine, "r8gridcode3bad", "boss")
    make_power_quality_measurement(seeded_engine, "r8gridcode3", measured_on="2027-08-15")
    seeded_engine.transition("power_quality_measurement", "r8gridcode3", "analysed", "boss")
    done = services_gridcode.report_power_quality(seeded_engine, "r8gridcode3", "boss")
    assert done["state"] == "reported"


def test_issue_harmonic_assessment_gate(seeded_engine: Engine) -> None:
    make_harmonic_assessment(seeded_engine, "r8gridcode4bad", thd_bp="900", mitigation="none")
    with assert_refusal("harmonic_mitigation_missing"):
        services_gridcode.issue_harmonic_assessment(seeded_engine, "r8gridcode4bad", "boss")
    make_harmonic_assessment(seeded_engine, "r8gridcode4", assessed_on="2027-08-15")
    done = services_gridcode.issue_harmonic_assessment(seeded_engine, "r8gridcode4", "boss")
    assert done["state"] == "issued"
