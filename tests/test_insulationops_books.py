"""Insulation operations book, checks and CLI assert outcomes."""

from solarline import reports, services_insulationops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cable_ageing_review,
    make_insulation_resistance_test,
    make_joint_replacement_record,
    make_partial_discharge_survey,
    make_sheath_integrity_check,
)


def _seed_insulationops(engine: Engine) -> None:
    make_insulation_resistance_test(engine, "r10insulationops1")
    services_insulationops.pass_insulation_resistance_test(engine, "r10insulationops1", "boss")
    make_partial_discharge_survey(engine, "r10insulationops2")
    services_insulationops.review_partial_discharge_survey(engine, "r10insulationops2", "boss")
    make_cable_ageing_review(engine, "r10insulationops3")
    services_insulationops.accept_cable_ageing_review(engine, "r10insulationops3", "boss")
    make_joint_replacement_record(engine, "r10insulationops4")
    services_insulationops.complete_joint_replacement_record(engine, "r10insulationops4", "boss")
    make_sheath_integrity_check(engine, "r10insulationops5")
    services_insulationops.pass_sheath_integrity_check(engine, "r10insulationops5", "boss")


def test_insulationops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_insulationops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "insulationops", "2027-12-31")
    assert book["insulation_mohm"] == 420
    assert book["discharge_pc"] == 180
    assert book["cable_ageing_bp"] == 3800
    assert book["joint_cost_cents"] == 870000
    assert book["sheath_sections_checked"] == 54


def test_insulationops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_insulationops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_insulation_below_minimum",
            "reviewed_discharge_over",
            "accepted_cable_ageing_over",
            "completed_joint_short",
            "passed_sheath_failures_over",
        ),
    )
    store.execute(
        "UPDATE insulation_resistance_test SET resistance_mohm = 38 WHERE id = 'r10insulationops1'"
    )
    assert "passed_insulation_below_minimum" in failing_checks(store)


def test_insulationops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_insulation_resistance_test,
        "r10insulationops1",
        "insulation_resistance_test",
    )
    assert_duplicate(
        seeded_engine,
        make_partial_discharge_survey,
        "r10insulationops2",
        "partial_discharge_survey",
    )
    assert_duplicate(
        seeded_engine, make_cable_ageing_review, "r10insulationops3", "cable_ageing_review"
    )
    assert_duplicate(
        seeded_engine,
        make_joint_replacement_record,
        "r10insulationops4",
        "joint_replacement_record",
    )
    assert_duplicate(
        seeded_engine, make_sheath_integrity_check, "r10insulationops5", "sheath_integrity_check"
    )


def test_insulationops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "insulationops",
        (
            "insulation_resistance_test",
            "partial_discharge_survey",
            "cable_ageing_review",
            "joint_replacement_record",
            "sheath_integrity_check",
        ),
        (
            "insulation_mohm",
            "discharge_pc",
            "cable_ageing_bp",
            "joint_cost_cents",
            "sheath_sections_checked",
        ),
    )
