"""Insulation operations workflow gates assert outcomes."""

from solarline import services_insulationops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_insulation_resistance_test = _conftest.make_insulation_resistance_test
make_partial_discharge_survey = _conftest.make_partial_discharge_survey
make_cable_ageing_review = _conftest.make_cable_ageing_review
make_joint_replacement_record = _conftest.make_joint_replacement_record
make_sheath_integrity_check = _conftest.make_sheath_integrity_check


def test_pass_insulation_resistance_test_gate(seeded_engine: Engine) -> None:
    make_insulation_resistance_test(seeded_engine, "r10insulationops1bad", resistance_mohm="38")
    with assert_refusal("insulation_below_minimum"):
        services_insulationops.pass_insulation_resistance_test(
            seeded_engine, "r10insulationops1bad", "boss"
        )
    make_insulation_resistance_test(seeded_engine, "r10insulationops1", tested_on="2027-11-28")
    done = services_insulationops.pass_insulation_resistance_test(
        seeded_engine, "r10insulationops1", "boss"
    )
    assert done["state"] == "passed"


def test_review_partial_discharge_survey_gate(seeded_engine: Engine) -> None:
    make_partial_discharge_survey(seeded_engine, "r10insulationops2bad", discharge_pc="920")
    with assert_refusal("discharge_over_limit"):
        services_insulationops.review_partial_discharge_survey(
            seeded_engine, "r10insulationops2bad", "boss"
        )
    make_partial_discharge_survey(seeded_engine, "r10insulationops2", surveyed_on="2027-11-30")
    done = services_insulationops.review_partial_discharge_survey(
        seeded_engine, "r10insulationops2", "boss"
    )
    assert done["state"] == "reviewed"


def test_accept_cable_ageing_review_gate(seeded_engine: Engine) -> None:
    make_cable_ageing_review(seeded_engine, "r10insulationops3bad", ageing_bp="7400")
    with assert_refusal("cable_ageing_over"):
        services_insulationops.accept_cable_ageing_review(
            seeded_engine, "r10insulationops3bad", "boss"
        )
    make_cable_ageing_review(seeded_engine, "r10insulationops3", reviewed_on="2027-12-02")
    done = services_insulationops.accept_cable_ageing_review(
        seeded_engine, "r10insulationops3", "boss"
    )
    assert done["state"] == "accepted"


def test_complete_joint_replacement_record_gate(seeded_engine: Engine) -> None:
    make_joint_replacement_record(seeded_engine, "r10insulationops4bad", joints_replaced="8")
    with assert_refusal("joint_replacement_short"):
        services_insulationops.complete_joint_replacement_record(
            seeded_engine, "r10insulationops4bad", "boss"
        )
    make_joint_replacement_record(seeded_engine, "r10insulationops4", due_on="2027-12-29")
    done = services_insulationops.complete_joint_replacement_record(
        seeded_engine, "r10insulationops4", "boss"
    )
    assert done["state"] == "completed"


def test_pass_sheath_integrity_check_gate(seeded_engine: Engine) -> None:
    make_sheath_integrity_check(seeded_engine, "r10insulationops5bad", sections_failed="70")
    with assert_refusal("sheath_failures_over"):
        services_insulationops.pass_sheath_integrity_check(
            seeded_engine, "r10insulationops5bad", "boss"
        )
    make_sheath_integrity_check(seeded_engine, "r10insulationops5", checked_on="2027-12-04")
    done = services_insulationops.pass_sheath_integrity_check(
        seeded_engine, "r10insulationops5", "boss"
    )
    assert done["state"] == "passed"
