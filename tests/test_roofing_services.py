"""Roofing and mounting substrate workflow gates assert outcomes."""

from solarline import services_roofing
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_membrane_inspection,
    make_penetration_detail,
    make_roof_condition_survey,
    make_roof_load_assessment,
)


def test_issue_roof_survey_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_roof_condition_survey,
        services_roofing.issue_roof_survey,
        "roof_condition_survey",
        "r8roofing1bad",
        "r8roofing1",
        "roof_life_too_short",
        "issued",
        path=("surveyed",),
        bad={"remaining_life_years": "8"},
        good={"surveyed_on": "2027-08-15"},
    )


def test_approve_roof_load_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_roof_load_assessment,
        services_roofing.approve_roof_load,
        "roof_load_assessment",
        "r8roofing2bad",
        "r8roofing2",
        "roof_overloaded",
        "approved",
        path=("checked",),
        bad={"capacity_kg_m2": "40"},
        good={"engineer": "R. Iqbal-2"},
    )


def test_seal_penetrations_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_penetration_detail,
        services_roofing.seal_penetrations,
        "penetration_detail",
        "r8roofing3bad",
        "r8roofing3",
        "penetrations_unsealed",
        "sealed",
        path=("installed",),
        bad={"sealed_count": "20"},
        good={"detail_ref": "PD-01-2"},
    )


def test_close_membrane_inspection_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_membrane_inspection,
        services_roofing.close_membrane_inspection,
        "membrane_inspection",
        "r8roofing4bad",
        "r8roofing4",
        "membrane_seams_failed",
        "closed",
        path=("inspected",),
        bad={"seam_failures": "2"},
        good={"inspected_on": "2027-08-15"},
    )
