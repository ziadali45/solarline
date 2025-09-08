"""Electrical design review workflow gates assert outcomes."""

from solarline import services_design
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_cable_schedule,
    make_earthing_design,
    make_electrical_design_review,
    make_protection_coordination_study,
)


def test_approve_design_review_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_electrical_design_review,
        services_design.approve_design_review,
        "electrical_design_review",
        "r8design1bad",
        "r8design1",
        "design_comments_open",
        "approved",
        path=("in_review",),
        bad={"open_comments": "2"},
        good={"drawing_ref": "DWG-E-01-2"},
    )


def test_issue_cable_schedule_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_cable_schedule,
        services_design.issue_cable_schedule,
        "cable_schedule",
        "r8design2bad",
        "r8design2",
        "voltage_drop_over_limit",
        "issued",
        path=("checked",),
        bad={"voltage_drop_bp": "350"},
        good={"circuit_ref": "DC-STR-01-2"},
    )


def test_issue_coordination_study_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_protection_coordination_study,
        services_design.issue_coordination_study,
        "protection_coordination_study",
        "r8design3bad",
        "r8design3",
        "coordination_inadequate",
        "issued",
        path=(),
        bad={"breaker_rating_a": "2000"},
        good={"studied_on": "2027-08-15"},
    )


def test_approve_earthing_design_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_earthing_design,
        services_design.approve_earthing_design,
        "earthing_design",
        "r8design4bad",
        "r8design4",
        "earthing_over_target",
        "approved",
        path=(),
        bad={"calculated_milliohm": "15000"},
        good={"soil_ref": "SOIL-1-2"},
    )
