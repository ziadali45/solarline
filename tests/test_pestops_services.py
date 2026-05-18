"""Pest operations workflow gates assert outcomes."""

from solarline import services_pestops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_bird_deterrent_install = _conftest.make_bird_deterrent_install
make_nesting_survey = _conftest.make_nesting_survey
make_rodent_control_visit = _conftest.make_rodent_control_visit
make_cable_gnaw_inspection = _conftest.make_cable_gnaw_inspection
make_pest_treatment_record = _conftest.make_pest_treatment_record


def test_complete_bird_deterrent_install_gate(seeded_engine: Engine) -> None:
    make_bird_deterrent_install(seeded_engine, "r10pestops1bad", units_installed="90")
    with assert_refusal("deterrent_install_short"):
        services_pestops.complete_bird_deterrent_install(seeded_engine, "r10pestops1bad", "boss")
    make_bird_deterrent_install(seeded_engine, "r10pestops1", due_on="2027-12-25")
    done = services_pestops.complete_bird_deterrent_install(seeded_engine, "r10pestops1", "boss")
    assert done["state"] == "completed"


def test_review_nesting_survey_gate(seeded_engine: Engine) -> None:
    make_nesting_survey(seeded_engine, "r10pestops2bad", nests_found="9")
    with assert_refusal("nests_over_allowance"):
        services_pestops.review_nesting_survey(seeded_engine, "r10pestops2bad", "boss")
    make_nesting_survey(seeded_engine, "r10pestops2", surveyed_on="2027-11-22")
    done = services_pestops.review_nesting_survey(seeded_engine, "r10pestops2", "boss")
    assert done["state"] == "reviewed"


def test_complete_rodent_control_visit_gate(seeded_engine: Engine) -> None:
    make_rodent_control_visit(seeded_engine, "r10pestops3bad", stations_checked="20")
    with assert_refusal("rodent_visit_short"):
        services_pestops.complete_rodent_control_visit(seeded_engine, "r10pestops3bad", "boss")
    make_rodent_control_visit(seeded_engine, "r10pestops3", visited_on="2027-11-24")
    done = services_pestops.complete_rodent_control_visit(seeded_engine, "r10pestops3", "boss")
    assert done["state"] == "completed"


def test_pass_cable_gnaw_inspection_gate(seeded_engine: Engine) -> None:
    make_cable_gnaw_inspection(seeded_engine, "r10pestops4bad", cables_damaged="240")
    with assert_refusal("gnaw_damage_over_checked"):
        services_pestops.pass_cable_gnaw_inspection(seeded_engine, "r10pestops4bad", "boss")
    make_cable_gnaw_inspection(seeded_engine, "r10pestops4", inspected_on="2027-11-26")
    done = services_pestops.pass_cable_gnaw_inspection(seeded_engine, "r10pestops4", "boss")
    assert done["state"] == "passed"


def test_verify_pest_treatment_record_gate(seeded_engine: Engine) -> None:
    make_pest_treatment_record(seeded_engine, "r10pestops5bad", areas_treated="6")
    with assert_refusal("pest_treatment_short"):
        services_pestops.verify_pest_treatment_record(seeded_engine, "r10pestops5bad", "boss")
    make_pest_treatment_record(seeded_engine, "r10pestops5", due_on="2027-12-27")
    done = services_pestops.verify_pest_treatment_record(seeded_engine, "r10pestops5", "boss")
    assert done["state"] == "verified"
