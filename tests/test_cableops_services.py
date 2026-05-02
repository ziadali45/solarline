"""Cable operations workflow gates assert outcomes."""

from solarline import services_cableops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_cable_joint_record,
    make_cable_replacement,
    make_cable_route_survey,
    make_insulation_test,
    make_trench_inspection,
)


def test_pass_insulation_test_gate(seeded_engine: Engine) -> None:
    make_insulation_test(seeded_engine, "r9cableops1bad", resistance_mohm="40")
    with assert_refusal("insulation_below_minimum"):
        services_cableops.pass_insulation_test(seeded_engine, "r9cableops1bad", "boss")
    make_insulation_test(seeded_engine, "r9cableops1", tested_on="2027-08-23")
    done = services_cableops.pass_insulation_test(seeded_engine, "r9cableops1", "boss")
    assert done["state"] == "passed"


def test_verify_trench_inspection_gate(seeded_engine: Engine) -> None:
    make_trench_inspection(seeded_engine, "r9cableops2bad", depth_mm="420")
    with assert_refusal("trench_too_shallow"):
        services_cableops.verify_trench_inspection(seeded_engine, "r9cableops2bad", "boss")
    make_trench_inspection(seeded_engine, "r9cableops2", inspected_on="2027-08-24")
    done = services_cableops.verify_trench_inspection(seeded_engine, "r9cableops2", "boss")
    assert done["state"] == "verified"


def test_verify_cable_joint_record_gate(seeded_engine: Engine) -> None:
    make_cable_joint_record(seeded_engine, "r9cableops3bad", joints_tested="20")
    with assert_refusal("joints_untested"):
        services_cableops.verify_cable_joint_record(seeded_engine, "r9cableops3bad", "boss")
    make_cable_joint_record(seeded_engine, "r9cableops3", jointed_on="2027-08-25")
    done = services_cableops.verify_cable_joint_record(seeded_engine, "r9cableops3", "boss")
    assert done["state"] == "verified"


def test_accept_cable_route_survey_gate(seeded_engine: Engine) -> None:
    make_cable_route_survey(seeded_engine, "r9cableops4bad", length_m="1500")
    with assert_refusal("route_over_planned"):
        services_cableops.accept_cable_route_survey(seeded_engine, "r9cableops4bad", "boss")
    make_cable_route_survey(seeded_engine, "r9cableops4", surveyed_on="2027-08-26")
    done = services_cableops.accept_cable_route_survey(seeded_engine, "r9cableops4", "boss")
    assert done["state"] == "accepted"


def test_complete_cable_replacement_gate(seeded_engine: Engine) -> None:
    make_cable_replacement(seeded_engine, "r9cableops5bad", metres_replaced="120")
    with assert_refusal("cable_replacement_short"):
        services_cableops.complete_cable_replacement(seeded_engine, "r9cableops5bad", "boss")
    make_cable_replacement(seeded_engine, "r9cableops5", due_on="2027-09-28")
    done = services_cableops.complete_cable_replacement(seeded_engine, "r9cableops5", "boss")
    assert done["state"] == "completed"
