"""Site security operations workflow gates assert outcomes."""

from solarline import services_securityops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_cctv_camera_check = _conftest.make_cctv_camera_check
make_intruder_alarm_test = _conftest.make_intruder_alarm_test
make_patrol_round_record = _conftest.make_patrol_round_record
make_gate_motor_service = _conftest.make_gate_motor_service
make_security_lighting_audit = _conftest.make_security_lighting_audit


def test_verify_cctv_camera_check_gate(seeded_engine: Engine) -> None:
    make_cctv_camera_check(seeded_engine, "r10securityops1bad", cameras_working="19")
    with assert_refusal("cameras_offline"):
        services_securityops.verify_cctv_camera_check(seeded_engine, "r10securityops1bad", "boss")
    make_cctv_camera_check(seeded_engine, "r10securityops1", checked_on="2027-12-27")
    done = services_securityops.verify_cctv_camera_check(seeded_engine, "r10securityops1", "boss")
    assert done["state"] == "verified"


def test_pass_intruder_alarm_test_gate(seeded_engine: Engine) -> None:
    make_intruder_alarm_test(seeded_engine, "r10securityops2bad", zones_failed="24")
    with assert_refusal("alarm_zones_failed_over"):
        services_securityops.pass_intruder_alarm_test(seeded_engine, "r10securityops2bad", "boss")
    make_intruder_alarm_test(seeded_engine, "r10securityops2", tested_on="2027-12-29")
    done = services_securityops.pass_intruder_alarm_test(seeded_engine, "r10securityops2", "boss")
    assert done["state"] == "passed"


def test_complete_patrol_round_record_gate(seeded_engine: Engine) -> None:
    make_patrol_round_record(seeded_engine, "r10securityops3bad", checkpoints_visited="9")
    with assert_refusal("patrol_round_short"):
        services_securityops.complete_patrol_round_record(
            seeded_engine, "r10securityops3bad", "boss"
        )
    make_patrol_round_record(seeded_engine, "r10securityops3", due_on="2028-01-11")
    done = services_securityops.complete_patrol_round_record(
        seeded_engine, "r10securityops3", "boss"
    )
    assert done["state"] == "completed"


def test_complete_gate_motor_service_gate(seeded_engine: Engine) -> None:
    make_gate_motor_service(seeded_engine, "r10securityops4bad", gates_serviced="2")
    with assert_refusal("gate_service_short"):
        services_securityops.complete_gate_motor_service(
            seeded_engine, "r10securityops4bad", "boss"
        )
    make_gate_motor_service(seeded_engine, "r10securityops4", due_on="2028-01-12")
    done = services_securityops.complete_gate_motor_service(
        seeded_engine, "r10securityops4", "boss"
    )
    assert done["state"] == "completed"


def test_review_security_lighting_audit_gate(seeded_engine: Engine) -> None:
    make_security_lighting_audit(seeded_engine, "r10securityops5bad", lights_working="25")
    with assert_refusal("security_lights_out"):
        services_securityops.review_security_lighting_audit(
            seeded_engine, "r10securityops5bad", "boss"
        )
    make_security_lighting_audit(seeded_engine, "r10securityops5", audited_on="2027-12-31")
    done = services_securityops.review_security_lighting_audit(
        seeded_engine, "r10securityops5", "boss"
    )
    assert done["state"] == "reviewed"
