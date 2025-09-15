"""Electrical design review workflow gates assert outcomes."""

import pytest

from solarline import errors, services_design
from solarline.engine import Engine
from tests.conftest import (
    make_cable_schedule,
    make_earthing_design,
    make_electrical_design_review,
    make_protection_coordination_study,
)


def test_approve_design_review_gate(seeded_engine: Engine) -> None:
    make_electrical_design_review(seeded_engine, "r8design1bad", open_comments="2")
    seeded_engine.transition("electrical_design_review", "r8design1bad", "in_review", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_design.approve_design_review(seeded_engine, "r8design1bad", "boss")
    assert caught.value.code == "design_comments_open"
    make_electrical_design_review(seeded_engine, "r8design1", drawing_ref="DWG-E-01-2")
    seeded_engine.transition("electrical_design_review", "r8design1", "in_review", "boss")
    done = services_design.approve_design_review(seeded_engine, "r8design1", "boss")
    assert done["state"] == "approved"


def test_issue_cable_schedule_gate(seeded_engine: Engine) -> None:
    make_cable_schedule(seeded_engine, "r8design2bad", voltage_drop_bp="350")
    seeded_engine.transition("cable_schedule", "r8design2bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_design.issue_cable_schedule(seeded_engine, "r8design2bad", "boss")
    assert caught.value.code == "voltage_drop_over_limit"
    make_cable_schedule(seeded_engine, "r8design2", circuit_ref="DC-STR-01-2")
    seeded_engine.transition("cable_schedule", "r8design2", "checked", "boss")
    done = services_design.issue_cable_schedule(seeded_engine, "r8design2", "boss")
    assert done["state"] == "issued"


def test_issue_coordination_study_gate(seeded_engine: Engine) -> None:
    make_protection_coordination_study(seeded_engine, "r8design3bad", breaker_rating_a="2000")
    with pytest.raises(errors.RefusalError) as caught:
        services_design.issue_coordination_study(seeded_engine, "r8design3bad", "boss")
    assert caught.value.code == "coordination_inadequate"
    make_protection_coordination_study(seeded_engine, "r8design3", studied_on="2027-08-15")
    done = services_design.issue_coordination_study(seeded_engine, "r8design3", "boss")
    assert done["state"] == "issued"


def test_approve_earthing_design_gate(seeded_engine: Engine) -> None:
    make_earthing_design(seeded_engine, "r8design4bad", calculated_milliohm="15000")
    with pytest.raises(errors.RefusalError) as caught:
        services_design.approve_earthing_design(seeded_engine, "r8design4bad", "boss")
    assert caught.value.code == "earthing_over_target"
    make_earthing_design(seeded_engine, "r8design4", soil_ref="SOIL-1-2")
    done = services_design.approve_earthing_design(seeded_engine, "r8design4", "boss")
    assert done["state"] == "approved"
