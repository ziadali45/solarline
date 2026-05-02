"""Capacity operations book, checks and CLI assert outcomes."""

from solarline import reports, services_capacityops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_availability_capacity_claim,
    make_capacity_factor_review,
    make_capacity_shortfall_notice,
    make_capacity_upgrade_plan,
    make_curtailment_capacity_notice,
    make_export_capacity_test,
    make_grid_capacity_reservation,
    make_inverter_loading_balance,
    make_nameplate_capacity_audit,
    make_peak_capacity_dispatch,
)


def _seed_capacityops(engine: Engine) -> None:
    make_nameplate_capacity_audit(engine, "r9capacityops1")
    services_capacityops.verify_nameplate_capacity_audit(engine, "r9capacityops1", "boss")
    make_export_capacity_test(engine, "r9capacityops2")
    services_capacityops.pass_export_capacity_test(engine, "r9capacityops2", "boss")
    make_availability_capacity_claim(engine, "r9capacityops3")
    services_capacityops.accept_availability_capacity_claim(engine, "r9capacityops3", "boss")
    make_curtailment_capacity_notice(engine, "r9capacityops4")
    services_capacityops.acknowledge_curtailment_capacity_notice(engine, "r9capacityops4", "boss")
    make_capacity_upgrade_plan(engine, "r9capacityops5")
    services_capacityops.complete_capacity_upgrade_plan(engine, "r9capacityops5", "boss")
    make_inverter_loading_balance(engine, "r9capacityops6")
    services_capacityops.accept_inverter_loading_balance(engine, "r9capacityops6", "boss")
    make_capacity_factor_review(engine, "r9capacityops7")
    services_capacityops.accept_capacity_factor_review(engine, "r9capacityops7", "boss")
    make_grid_capacity_reservation(engine, "r9capacityops8")
    services_capacityops.confirm_grid_capacity_reservation(engine, "r9capacityops8", "boss")
    make_peak_capacity_dispatch(engine, "r9capacityops9")
    services_capacityops.deliver_peak_capacity_dispatch(engine, "r9capacityops9", "boss")
    make_capacity_shortfall_notice(engine, "r9capacityops10")
    services_capacityops.review_capacity_shortfall_notice(engine, "r9capacityops10", "boss")


def test_capacityops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_capacityops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "capacityops", "2027-12-31")
    assert book["declared_kw"] == 4950
    assert book["export_kw"] == 4800
    assert book["capacity_claim_cents"] == 1840000
    assert book["curtailed_kw"] == 1200
    assert book["capacity_upgrade_cents"] == 9625000
    assert book["dc_loading_kw"] == 1320
    assert book["capacity_revenue_cents"] == 51230000
    assert book["reserved_kw"] == 4000
    assert book["dispatched_kw"] == 3600
    assert book["shortfall_kw"] == 140


def test_capacityops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_capacityops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_declared_over_nameplate",
            "passed_export_over_connection",
            "accepted_availability_below_contract",
            "acknowledged_curtailment_short",
            "completed_capacity_upgrade_short",
            "accepted_dc_loading_over",
            "accepted_capacity_factor_below",
            "confirmed_reservation_over_offer",
            "delivered_peak_dispatch_short",
            "reviewed_shortfall_over_tolerance",
        ),
    )
    store.execute(
        "UPDATE nameplate_capacity_audit SET declared_kw = 5400 WHERE id = 'r9capacityops1'"
    )
    assert "verified_declared_over_nameplate" in failing_checks(store)


def test_capacityops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_nameplate_capacity_audit, "r9capacityops1", "nameplate_capacity_audit"
    )
    assert_duplicate(
        seeded_engine, make_export_capacity_test, "r9capacityops2", "export_capacity_test"
    )
    assert_duplicate(
        seeded_engine,
        make_availability_capacity_claim,
        "r9capacityops3",
        "availability_capacity_claim",
    )
    assert_duplicate(
        seeded_engine,
        make_curtailment_capacity_notice,
        "r9capacityops4",
        "curtailment_capacity_notice",
    )
    assert_duplicate(
        seeded_engine, make_capacity_upgrade_plan, "r9capacityops5", "capacity_upgrade_plan"
    )
    assert_duplicate(
        seeded_engine, make_inverter_loading_balance, "r9capacityops6", "inverter_loading_balance"
    )
    assert_duplicate(
        seeded_engine, make_capacity_factor_review, "r9capacityops7", "capacity_factor_review"
    )
    assert_duplicate(
        seeded_engine, make_grid_capacity_reservation, "r9capacityops8", "grid_capacity_reservation"
    )
    assert_duplicate(
        seeded_engine, make_peak_capacity_dispatch, "r9capacityops9", "peak_capacity_dispatch"
    )
    assert_duplicate(
        seeded_engine,
        make_capacity_shortfall_notice,
        "r9capacityops10",
        "capacity_shortfall_notice",
    )


def test_capacityops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "capacityops",
        (
            "nameplate_capacity_audit",
            "export_capacity_test",
            "availability_capacity_claim",
            "curtailment_capacity_notice",
            "capacity_upgrade_plan",
            "inverter_loading_balance",
            "capacity_factor_review",
            "grid_capacity_reservation",
            "peak_capacity_dispatch",
            "capacity_shortfall_notice",
        ),
        (
            "declared_kw",
            "export_kw",
            "capacity_claim_cents",
            "curtailed_kw",
            "capacity_upgrade_cents",
            "dc_loading_kw",
            "capacity_revenue_cents",
            "reserved_kw",
            "dispatched_kw",
            "shortfall_kw",
        ),
    )
