"""Connector operations workflow gates assert outcomes."""

from solarline import services_connectorops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_connector_torque_check = _conftest.make_connector_torque_check
make_mating_audit_record = _conftest.make_mating_audit_record
make_connector_replacement_batch = _conftest.make_connector_replacement_batch
make_contact_resistance_survey = _conftest.make_contact_resistance_survey
make_crimp_quality_check = _conftest.make_crimp_quality_check


def test_pass_connector_torque_check_gate(seeded_engine: Engine) -> None:
    make_connector_torque_check(seeded_engine, "r10connectorops1bad", connectors_loose="800")
    with assert_refusal("loose_connectors_over"):
        services_connectorops.pass_connector_torque_check(
            seeded_engine, "r10connectorops1bad", "boss"
        )
    make_connector_torque_check(seeded_engine, "r10connectorops1", checked_on="2027-12-01")
    done = services_connectorops.pass_connector_torque_check(
        seeded_engine, "r10connectorops1", "boss"
    )
    assert done["state"] == "passed"


def test_review_mating_audit_record_gate(seeded_engine: Engine) -> None:
    make_mating_audit_record(seeded_engine, "r10connectorops2bad", pairs_mismatched="410")
    with assert_refusal("mismatched_pairs_over"):
        services_connectorops.review_mating_audit_record(
            seeded_engine, "r10connectorops2bad", "boss"
        )
    make_mating_audit_record(seeded_engine, "r10connectorops2", audited_on="2027-12-03")
    done = services_connectorops.review_mating_audit_record(
        seeded_engine, "r10connectorops2", "boss"
    )
    assert done["state"] == "reviewed"


def test_complete_connector_replacement_batch_gate(seeded_engine: Engine) -> None:
    make_connector_replacement_batch(seeded_engine, "r10connectorops3bad", connectors_replaced="70")
    with assert_refusal("connector_replacement_short"):
        services_connectorops.complete_connector_replacement_batch(
            seeded_engine, "r10connectorops3bad", "boss"
        )
    make_connector_replacement_batch(seeded_engine, "r10connectorops3", due_on="2027-12-30")
    done = services_connectorops.complete_connector_replacement_batch(
        seeded_engine, "r10connectorops3", "boss"
    )
    assert done["state"] == "completed"


def test_review_contact_resistance_survey_gate(seeded_engine: Engine) -> None:
    make_contact_resistance_survey(seeded_engine, "r10connectorops4bad", resistance_uohm="860")
    with assert_refusal("contact_resistance_over"):
        services_connectorops.review_contact_resistance_survey(
            seeded_engine, "r10connectorops4bad", "boss"
        )
    make_contact_resistance_survey(seeded_engine, "r10connectorops4", surveyed_on="2027-12-05")
    done = services_connectorops.review_contact_resistance_survey(
        seeded_engine, "r10connectorops4", "boss"
    )
    assert done["state"] == "reviewed"


def test_pass_crimp_quality_check_gate(seeded_engine: Engine) -> None:
    make_crimp_quality_check(seeded_engine, "r10connectorops5bad", crimps_failed="130")
    with assert_refusal("crimp_failures_over"):
        services_connectorops.pass_crimp_quality_check(seeded_engine, "r10connectorops5bad", "boss")
    make_crimp_quality_check(seeded_engine, "r10connectorops5", checked_on="2027-12-07")
    done = services_connectorops.pass_crimp_quality_check(seeded_engine, "r10connectorops5", "boss")
    assert done["state"] == "passed"
