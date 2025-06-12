"""Water workflows: attenuation proof and verdict bands."""

import pytest

from solarline import drainage_math, errors, services_water
from solarline.engine import Engine
from tests.conftest import (
    make_drainage_plan,
    make_flood_risk_assessment,
    make_silt_control,
    make_water_quality_sample,
    make_watercourse_consent,
)


def test_drainage_arithmetic_exact() -> None:
    assert drainage_math.runoff_volume_m3(42000, 65) == 2730
    assert drainage_math.discharge_volume_m3(85, 360) == 1836
    assert drainage_math.required_attenuation_m3(42000, 65, 85, 360) == 894
    assert drainage_math.attenuation_shortfall_m3(800, 894) == 94
    assert drainage_math.attenuation_shortfall_m3(2900, 894) == 0


def test_approve_drainage_plan_attenuation_gate(seeded_engine: Engine) -> None:
    make_drainage_plan(seeded_engine, attenuation_m3="800")
    with pytest.raises(errors.RefusalError) as caught:
        services_water.approve_drainage_plan(seeded_engine, "drain1", "boss")
    assert caught.value.code == "attenuation_shortfall"
    seeded_engine.update("drainage_plan", "drain1", {"attenuation_m3": "2900"}, "boss")
    approved = services_water.approve_drainage_plan(seeded_engine, "drain1", "boss")
    assert approved["state"] == "approved"


def test_issue_flood_assessment_design_event(seeded_engine: Engine) -> None:
    make_flood_risk_assessment(seeded_engine, design_event_years="10")
    seeded_engine.transition("flood_risk_assessment", "flood1", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_water.issue_flood_assessment(seeded_engine, "flood1", "boss")
    assert caught.value.code == "design_event_too_small"
    make_flood_risk_assessment(seeded_engine, "flood2", assessed_on="2027-10-06")
    seeded_engine.transition("flood_risk_assessment", "flood2", "in_progress", "boss")
    assert services_water.issue_flood_assessment(seeded_engine, "flood2", "boss")["state"] == (
        "issued"
    )


def test_grant_consent_and_inspect_silt(seeded_engine: Engine) -> None:
    make_watercourse_consent(seeded_engine)
    assert services_water.grant_watercourse_consent(seeded_engine, "wc1", "boss")["state"] == (
        "granted"
    )
    make_silt_control(seeded_engine)
    inspected = services_water.inspect_silt_control(
        seeded_engine, "silt1", "2027-10-18", 30, "boss"
    )
    assert inspected["state"] == "inspected"
    assert inspected["inspection_due_on"] == "2027-11-17"
    again = services_water.inspect_silt_control(seeded_engine, "silt1", "2027-11-15", 30, "boss")
    assert again["inspection_due_on"] == "2027-12-15"


def test_water_quality_verdict_bands(seeded_engine: Engine) -> None:
    assert services_water.water_quality_verdict(142, 730) == "pass"
    assert services_water.water_quality_verdict(220, 730) == "marginal"
    assert services_water.water_quality_verdict(260, 730) == "fail"
    assert services_water.water_quality_verdict(100, 550) == "fail"
    make_water_quality_sample(seeded_engine, turbidity_ntu_x10="260")
    seeded_engine.transition("water_quality_sample", "wq1", "analysed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_water.report_water_quality(seeded_engine, "wq1", "boss")
    assert caught.value.code == "water_verdict_mismatch"
    make_water_quality_sample(seeded_engine, "wq2", sampled_on="2027-10-11")
    seeded_engine.transition("water_quality_sample", "wq2", "analysed", "boss")
    assert services_water.report_water_quality(seeded_engine, "wq2", "boss")["state"] == "reported"
