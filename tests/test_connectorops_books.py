"""Connector operations book, checks and CLI assert outcomes."""

from solarline import reports, services_connectorops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_connector_replacement_batch,
    make_connector_torque_check,
    make_contact_resistance_survey,
    make_crimp_quality_check,
    make_mating_audit_record,
)


def _seed_connectorops(engine: Engine) -> None:
    make_connector_torque_check(engine, "r10connectorops1")
    services_connectorops.pass_connector_torque_check(engine, "r10connectorops1", "boss")
    make_mating_audit_record(engine, "r10connectorops2")
    services_connectorops.review_mating_audit_record(engine, "r10connectorops2", "boss")
    make_connector_replacement_batch(engine, "r10connectorops3")
    services_connectorops.complete_connector_replacement_batch(engine, "r10connectorops3", "boss")
    make_contact_resistance_survey(engine, "r10connectorops4")
    services_connectorops.review_contact_resistance_survey(engine, "r10connectorops4", "boss")
    make_crimp_quality_check(engine, "r10connectorops5")
    services_connectorops.pass_crimp_quality_check(engine, "r10connectorops5", "boss")


def test_connectorops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_connectorops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "connectorops", "2027-12-31")
    assert book["connectors_checked"] == 640
    assert book["pairs_audited"] == 320
    assert book["connector_cost_cents"] == 460000
    assert book["contact_resistance_uohm"] == 240
    assert book["crimps_tested"] == 96


def test_connectorops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_connectorops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_loose_connectors_over",
            "reviewed_mismatched_over",
            "completed_connector_short",
            "reviewed_contact_resistance_over",
            "passed_crimp_failures_over",
        ),
    )
    store.execute(
        "UPDATE connector_torque_check SET connectors_loose = 800 WHERE id = 'r10connectorops1'"
    )
    assert "passed_loose_connectors_over" in failing_checks(store)


def test_connectorops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_connector_torque_check, "r10connectorops1", "connector_torque_check"
    )
    assert_duplicate(
        seeded_engine, make_mating_audit_record, "r10connectorops2", "mating_audit_record"
    )
    assert_duplicate(
        seeded_engine,
        make_connector_replacement_batch,
        "r10connectorops3",
        "connector_replacement_batch",
    )
    assert_duplicate(
        seeded_engine,
        make_contact_resistance_survey,
        "r10connectorops4",
        "contact_resistance_survey",
    )
    assert_duplicate(
        seeded_engine, make_crimp_quality_check, "r10connectorops5", "crimp_quality_check"
    )


def test_connectorops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "connectorops",
        (
            "connector_torque_check",
            "mating_audit_record",
            "connector_replacement_batch",
            "contact_resistance_survey",
            "crimp_quality_check",
        ),
        (
            "connectors_checked",
            "pairs_audited",
            "connector_cost_cents",
            "contact_resistance_uohm",
            "crimps_tested",
        ),
    )
