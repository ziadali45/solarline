"""Roofing and mounting substrate workflow gates assert outcomes."""

import pytest

from solarline import errors, services_roofing
from solarline.engine import Engine
from tests.conftest import (
    make_membrane_inspection,
    make_penetration_detail,
    make_roof_condition_survey,
    make_roof_load_assessment,
)


def test_issue_roof_survey_gate(seeded_engine: Engine) -> None:
    make_roof_condition_survey(seeded_engine, "r8roofing1bad", remaining_life_years="8")
    seeded_engine.transition("roof_condition_survey", "r8roofing1bad", "surveyed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_roofing.issue_roof_survey(seeded_engine, "r8roofing1bad", "boss")
    assert caught.value.code == "roof_life_too_short"
    make_roof_condition_survey(seeded_engine, "r8roofing1", surveyed_on="2027-08-15")
    seeded_engine.transition("roof_condition_survey", "r8roofing1", "surveyed", "boss")
    done = services_roofing.issue_roof_survey(seeded_engine, "r8roofing1", "boss")
    assert done["state"] == "issued"


def test_approve_roof_load_gate(seeded_engine: Engine) -> None:
    make_roof_load_assessment(seeded_engine, "r8roofing2bad", capacity_kg_m2="40")
    seeded_engine.transition("roof_load_assessment", "r8roofing2bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_roofing.approve_roof_load(seeded_engine, "r8roofing2bad", "boss")
    assert caught.value.code == "roof_overloaded"
    make_roof_load_assessment(seeded_engine, "r8roofing2", engineer="R. Iqbal-2")
    seeded_engine.transition("roof_load_assessment", "r8roofing2", "checked", "boss")
    done = services_roofing.approve_roof_load(seeded_engine, "r8roofing2", "boss")
    assert done["state"] == "approved"


def test_seal_penetrations_gate(seeded_engine: Engine) -> None:
    make_penetration_detail(seeded_engine, "r8roofing3bad", sealed_count="20")
    seeded_engine.transition("penetration_detail", "r8roofing3bad", "installed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_roofing.seal_penetrations(seeded_engine, "r8roofing3bad", "boss")
    assert caught.value.code == "penetrations_unsealed"
    make_penetration_detail(seeded_engine, "r8roofing3", detail_ref="PD-01-2")
    seeded_engine.transition("penetration_detail", "r8roofing3", "installed", "boss")
    done = services_roofing.seal_penetrations(seeded_engine, "r8roofing3", "boss")
    assert done["state"] == "sealed"


def test_close_membrane_inspection_gate(seeded_engine: Engine) -> None:
    make_membrane_inspection(seeded_engine, "r8roofing4bad", seam_failures="2")
    seeded_engine.transition("membrane_inspection", "r8roofing4bad", "inspected", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_roofing.close_membrane_inspection(seeded_engine, "r8roofing4bad", "boss")
    assert caught.value.code == "membrane_seams_failed"
    make_membrane_inspection(seeded_engine, "r8roofing4", inspected_on="2027-08-15")
    seeded_engine.transition("membrane_inspection", "r8roofing4", "inspected", "boss")
    done = services_roofing.close_membrane_inspection(seeded_engine, "r8roofing4", "boss")
    assert done["state"] == "closed"
