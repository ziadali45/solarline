"""Grid code compliance workflow gates assert outcomes."""

from solarline import services_gridcode
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_frequency_response_test,
    make_harmonic_assessment,
    make_power_quality_measurement,
    make_voltage_dip_test,
)


def test_accept_frequency_response_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_frequency_response_test,
        services_gridcode.accept_frequency_response,
        "frequency_response_test",
        "r8gridcode1bad",
        "r8gridcode1",
        "frequency_response_short",
        "accepted",
        path=("performed",),
        bad={"response_ms": "400"},
        good={"tested_on": "2027-08-15"},
    )


def test_accept_voltage_dip_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_voltage_dip_test,
        services_gridcode.accept_voltage_dip,
        "voltage_dip_test",
        "r8gridcode2bad",
        "r8gridcode2",
        "voltage_dip_failed",
        "accepted",
        path=("performed",),
        bad={"outcome": "tripped"},
        good={"tested_on": "2027-08-15"},
    )


def test_report_power_quality_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_power_quality_measurement,
        services_gridcode.report_power_quality,
        "power_quality_measurement",
        "r8gridcode3bad",
        "r8gridcode3",
        "power_quality_verdict_mismatch",
        "reported",
        path=("analysed",),
        bad={"voltage_deviation_bp": "900"},
        good={"measured_on": "2027-08-15"},
    )


def test_issue_harmonic_assessment_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_harmonic_assessment,
        services_gridcode.issue_harmonic_assessment,
        "harmonic_assessment",
        "r8gridcode4bad",
        "r8gridcode4",
        "harmonic_mitigation_missing",
        "issued",
        path=(),
        bad={"thd_bp": "900", "mitigation": "none"},
        good={"assessed_on": "2027-08-15"},
    )
