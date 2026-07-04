"""Site security operations book, checks and CLI assert outcomes."""

from solarline import reports, services_securityops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cctv_camera_check,
    make_gate_motor_service,
    make_intruder_alarm_test,
    make_patrol_round_record,
    make_security_lighting_audit,
)


def _seed_securityops(engine: Engine) -> None:
    make_cctv_camera_check(engine, "r10securityops1")
    services_securityops.verify_cctv_camera_check(engine, "r10securityops1", "boss")
    make_intruder_alarm_test(engine, "r10securityops2")
    services_securityops.pass_intruder_alarm_test(engine, "r10securityops2", "boss")
    make_patrol_round_record(engine, "r10securityops3")
    services_securityops.complete_patrol_round_record(engine, "r10securityops3", "boss")
    make_gate_motor_service(engine, "r10securityops4")
    services_securityops.complete_gate_motor_service(engine, "r10securityops4", "boss")
    make_security_lighting_audit(engine, "r10securityops5")
    services_securityops.review_security_lighting_audit(engine, "r10securityops5", "boss")


def test_securityops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_securityops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "securityops", "2027-12-31")
    assert book["cameras_working"] == 28
    assert book["alarm_zones_tested"] == 16
    assert book["patrol_cost_cents"] == 120000
    assert book["gate_cost_cents"] == 210000
    assert book["security_lights_working"] == 34


def test_securityops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_securityops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_cameras_offline",
            "passed_alarm_failures_over",
            "completed_patrol_short",
            "completed_gate_short",
            "reviewed_security_lights_out",
        ),
    )
    store.execute("UPDATE cctv_camera_check SET cameras_working = 19 WHERE id = 'r10securityops1'")
    assert "verified_cameras_offline" in failing_checks(store)


def test_securityops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_cctv_camera_check, "r10securityops1", "cctv_camera_check")
    assert_duplicate(
        seeded_engine, make_intruder_alarm_test, "r10securityops2", "intruder_alarm_test"
    )
    assert_duplicate(
        seeded_engine, make_patrol_round_record, "r10securityops3", "patrol_round_record"
    )
    assert_duplicate(
        seeded_engine, make_gate_motor_service, "r10securityops4", "gate_motor_service"
    )
    assert_duplicate(
        seeded_engine, make_security_lighting_audit, "r10securityops5", "security_lighting_audit"
    )


def test_securityops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "securityops",
        (
            "cctv_camera_check",
            "intruder_alarm_test",
            "patrol_round_record",
            "gate_motor_service",
            "security_lighting_audit",
        ),
        (
            "cameras_working",
            "alarm_zones_tested",
            "patrol_cost_cents",
            "gate_cost_cents",
            "security_lights_working",
        ),
    )
