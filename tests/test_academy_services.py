"""Training academy workflow gates assert outcomes."""

import pytest

from solarline import errors, services_academy
from solarline.engine import Engine
from tests.conftest import (
    make_apprenticeship_record,
    make_certification_renewal,
    make_competency_assessment,
    make_safety_drill,
)


def test_pass_competency_gate(seeded_engine: Engine) -> None:
    make_competency_assessment(seeded_engine, "r8academy1bad", score_bp="5000")
    seeded_engine.transition("competency_assessment", "r8academy1bad", "assessed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_academy.pass_competency(seeded_engine, "r8academy1bad", "boss")
    assert caught.value.code == "competency_below_pass"
    make_competency_assessment(seeded_engine, "r8academy1", skill="dc_isolation-2")
    seeded_engine.transition("competency_assessment", "r8academy1", "assessed", "boss")
    done = services_academy.pass_competency(seeded_engine, "r8academy1", "boss")
    assert done["state"] == "passed"


def test_complete_apprenticeship_gate(seeded_engine: Engine) -> None:
    make_apprenticeship_record(seeded_engine, "r8academy2bad", hours_logged="900")
    seeded_engine.transition("apprenticeship_record", "r8academy2bad", "in_progress", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_academy.complete_apprenticeship(seeded_engine, "r8academy2bad", "boss")
    assert caught.value.code == "apprenticeship_hours_short"
    make_apprenticeship_record(seeded_engine, "r8academy2", programme="electrical_l3-2")
    seeded_engine.transition("apprenticeship_record", "r8academy2", "in_progress", "boss")
    done = services_academy.complete_apprenticeship(seeded_engine, "r8academy2", "boss")
    assert done["state"] == "completed"


def test_renew_certification_gate(seeded_engine: Engine) -> None:
    make_certification_renewal(seeded_engine, "r8academy3bad", new_expires_on="2027-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_academy.renew_certification(seeded_engine, "r8academy3bad", "boss")
    assert caught.value.code == "certification_not_extended"
    make_certification_renewal(seeded_engine, "r8academy3", certification="working_at_height-2")
    done = services_academy.renew_certification(seeded_engine, "r8academy3", "boss")
    assert done["state"] == "renewed"


def test_close_safety_drill_gate(seeded_engine: Engine) -> None:
    make_safety_drill(seeded_engine, "r8academy4bad", evacuation_seconds="420")
    seeded_engine.transition("safety_drill", "r8academy4bad", "performed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_academy.close_safety_drill(seeded_engine, "r8academy4bad", "boss")
    assert caught.value.code == "drill_over_limit"
    make_safety_drill(seeded_engine, "r8academy4", kind="rescue")
    seeded_engine.transition("safety_drill", "r8academy4", "performed", "boss")
    done = services_academy.close_safety_drill(seeded_engine, "r8academy4", "boss")
    assert done["state"] == "closed"
