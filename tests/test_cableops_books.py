"""Cable operations book, checks and CLI assert outcomes."""

from solarline import reports, services_cableops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cable_joint_record,
    make_cable_replacement,
    make_cable_route_survey,
    make_insulation_test,
    make_trench_inspection,
)


def _seed_cableops(engine: Engine) -> None:
    make_insulation_test(engine, "r9cableops1")
    services_cableops.pass_insulation_test(engine, "r9cableops1", "boss")
    make_trench_inspection(engine, "r9cableops2")
    services_cableops.verify_trench_inspection(engine, "r9cableops2", "boss")
    make_cable_joint_record(engine, "r9cableops3")
    services_cableops.verify_cable_joint_record(engine, "r9cableops3", "boss")
    make_cable_route_survey(engine, "r9cableops4")
    services_cableops.accept_cable_route_survey(engine, "r9cableops4", "boss")
    make_cable_replacement(engine, "r9cableops5")
    services_cableops.complete_cable_replacement(engine, "r9cableops5", "boss")


def test_cableops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_cableops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "cableops", "2027-12-31")
    assert book["insulation_tests"] == 1
    assert book["trenches_verified"] == 1
    assert book["joints_made"] == 36
    assert book["route_length_m"] == 1240
    assert book["cable_replacement_cost_cents"] == 980000


def test_cableops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_cableops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_insulation_low",
            "verified_trench_shallow",
            "verified_joints_untested",
            "accepted_route_over",
            "completed_cable_replacement_short",
        ),
    )
    store.execute("UPDATE insulation_test SET resistance_mohm = 40 WHERE id = 'r9cableops1'")
    assert "passed_insulation_low" in failing_checks(store)


def test_cableops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_insulation_test, "r9cableops1", "insulation_test")
    assert_duplicate(seeded_engine, make_trench_inspection, "r9cableops2", "trench_inspection")
    assert_duplicate(seeded_engine, make_cable_joint_record, "r9cableops3", "cable_joint_record")
    assert_duplicate(seeded_engine, make_cable_route_survey, "r9cableops4", "cable_route_survey")
    assert_duplicate(seeded_engine, make_cable_replacement, "r9cableops5", "cable_replacement")


def test_cableops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "cableops",
        (
            "insulation_test",
            "trench_inspection",
            "cable_joint_record",
            "cable_route_survey",
            "cable_replacement",
        ),
        (
            "insulation_tests",
            "trenches_verified",
            "joints_made",
            "route_length_m",
            "cable_replacement_cost_cents",
        ),
    )
