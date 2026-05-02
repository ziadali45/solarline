"""Thermal operations workflow gates assert outcomes."""

from solarline import services_thermalops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_cooling_check,
    make_heat_derating_review,
    make_junction_box_inspection,
    make_thermal_remediation,
    make_thermal_scan,
)


def test_review_thermal_scan_gate(seeded_engine: Engine) -> None:
    make_thermal_scan(seeded_engine, "r9thermalops1bad", hotspots="9")
    with assert_refusal("hotspots_over_limit"):
        services_thermalops.review_thermal_scan(seeded_engine, "r9thermalops1bad", "boss")
    make_thermal_scan(seeded_engine, "r9thermalops1", scanned_on="2027-08-15")
    done = services_thermalops.review_thermal_scan(seeded_engine, "r9thermalops1", "boss")
    assert done["state"] == "reviewed"


def test_verify_cooling_check_gate(seeded_engine: Engine) -> None:
    make_cooling_check(seeded_engine, "r9thermalops2bad", airflow_bp="7000")
    with assert_refusal("airflow_below_minimum"):
        services_thermalops.verify_cooling_check(seeded_engine, "r9thermalops2bad", "boss")
    make_cooling_check(seeded_engine, "r9thermalops2", checked_on="2027-08-16")
    done = services_thermalops.verify_cooling_check(seeded_engine, "r9thermalops2", "boss")
    assert done["state"] == "verified"


def test_accept_heat_derating_review_gate(seeded_engine: Engine) -> None:
    make_heat_derating_review(seeded_engine, "r9thermalops3bad", derating_bp="1200")
    with assert_refusal("derating_over_limit"):
        services_thermalops.accept_heat_derating_review(seeded_engine, "r9thermalops3bad", "boss")
    make_heat_derating_review(seeded_engine, "r9thermalops3", reviewed_on="2027-08-17")
    done = services_thermalops.accept_heat_derating_review(seeded_engine, "r9thermalops3", "boss")
    assert done["state"] == "accepted"


def test_pass_junction_box_inspection_gate(seeded_engine: Engine) -> None:
    make_junction_box_inspection(seeded_engine, "r9thermalops4bad", boxes_failed="300")
    with assert_refusal("failed_boxes_over_checked"):
        services_thermalops.pass_junction_box_inspection(seeded_engine, "r9thermalops4bad", "boss")
    make_junction_box_inspection(seeded_engine, "r9thermalops4", inspected_on="2027-08-18")
    done = services_thermalops.pass_junction_box_inspection(seeded_engine, "r9thermalops4", "boss")
    assert done["state"] == "passed"


def test_verify_thermal_remediation_gate(seeded_engine: Engine) -> None:
    make_thermal_remediation(seeded_engine, "r9thermalops5bad", actions_done="4")
    with assert_refusal("remediation_incomplete"):
        services_thermalops.verify_thermal_remediation(seeded_engine, "r9thermalops5bad", "boss")
    make_thermal_remediation(seeded_engine, "r9thermalops5", due_on="2027-09-20")
    done = services_thermalops.verify_thermal_remediation(seeded_engine, "r9thermalops5", "boss")
    assert done["state"] == "verified"
