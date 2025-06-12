"""Quality workflows: calibration gates and structural sign-off."""

import pytest

from solarline import errors, services_quality
from solarline.engine import Engine
from tests.conftest import (
    make_lab_test,
    make_structural_assessment,
    make_tool_asset,
)


def test_checkout_tool_needs_calibration_in_date(seeded_engine: Engine) -> None:
    make_tool_asset(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_quality.checkout_tool(seeded_engine, "tool1", "site1", "2028-03-01", "boss")
    assert caught.value.code == "tool_calibration_lapsed"
    out = services_quality.checkout_tool(seeded_engine, "tool1", "site1", "2027-06-01", "boss")
    assert out["state"] == "checked_out"
    assert out["location"] == "site1"
    back = services_quality.return_tool(seeded_engine, "tool1", "boss")
    assert back["state"] == "available"
    assert back["location"] == "store"


def test_renew_calibration_moves_due_day(seeded_engine: Engine) -> None:
    make_tool_asset(seeded_engine)
    seeded_engine.transition("tool_asset", "tool1", "in_calibration", "boss")
    cert = services_quality.renew_calibration(
        seeded_engine, "tool1", "cert9", "2028-01-15", "2029-01-15", "Metrology Ltd", "boss"
    )
    assert cert["state"] == "issued"
    tool = seeded_engine.show("tool_asset", "tool1", "boss")
    assert tool["calibration_due_on"] == "2029-01-15"
    assert tool["state"] == "available"
    with pytest.raises(errors.RefusalError) as caught:
        services_quality.renew_calibration(
            seeded_engine, "tool1", "cert10", "2029-02-01", "2029-01-01", "Lab", "boss"
        )
    assert caught.value.code == "calibration_period_inverted"


def test_report_lab_test_from_received(seeded_engine: Engine) -> None:
    make_lab_test(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_quality.report_lab_test(seeded_engine, "lab1", "boss")
    assert caught.value.code == "lab_test_not_received"
    seeded_engine.transition("lab_test", "lab1", "received", "boss")
    reported = services_quality.report_lab_test(seeded_engine, "lab1", "boss")
    assert reported["state"] == "reported"
    assert reported["measured_value"] == 84


def test_issue_structural_refuses_fail_verdict(seeded_engine: Engine) -> None:
    make_structural_assessment(seeded_engine, verdict="fail", reserve_bp="0")
    seeded_engine.transition("structural_assessment", "struct1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_quality.issue_structural(seeded_engine, "struct1", "boss")
    assert caught.value.code == "structural_verdict_fail"
    make_structural_assessment(seeded_engine, "struct2")
    seeded_engine.transition("structural_assessment", "struct2", "in_progress", "boss")
    issued = services_quality.issue_structural(seeded_engine, "struct2", "boss")
    assert issued["state"] == "issued"


def test_expire_certificates_sweep_is_idempotent(seeded_engine: Engine) -> None:
    from tests.conftest import make_calibration_certificate

    make_calibration_certificate(seeded_engine)
    result = services_quality.expire_certificates(seeded_engine, "2028-03-01", "boss")
    assert result["expired"] == ["cert1"]
    again = services_quality.expire_certificates(seeded_engine, "2028-03-01", "boss")
    assert again["count"] == 0
