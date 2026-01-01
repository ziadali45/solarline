"""Asset operations book, checks and CLI assert outcomes."""

from solarline import reports, services_assetops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_insurance_valuation,
    make_spares_audit,
    make_tool_calibration,
    make_vehicle_replacement,
)


def _seed_assetops(engine: Engine) -> None:
    make_insurance_valuation(engine, "r8assetops1")
    services_assetops.agree_insurance_valuation(engine, "r8assetops1", "boss")
    make_spares_audit(engine, "r8assetops2")
    engine.transition("spares_audit", "r8assetops2", "counted", "boss")
    services_assetops.close_spares_audit(engine, "r8assetops2", "boss")
    make_tool_calibration(engine, "r8assetops3")
    services_assetops.complete_tool_calibration(engine, "r8assetops3", "boss")
    make_vehicle_replacement(engine, "r8assetops4")
    services_assetops.approve_vehicle_replacement(engine, "r8assetops4", "boss")


def test_assetops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_assetops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "assetops", "2027-12-31")
    assert book["insured_cents"] == 450000000
    assert book["spares_lines_counted"] == 212
    assert book["tools_calibrated"] == 1
    assert book["replacement_budget_cents"] == 3800000


def test_assetops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_assetops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "agreed_under_insured",
            "closed_spares_short",
            "calibrated_tool_over",
            "approved_replacement_early",
        ),
    )
    store.execute(
        "UPDATE insurance_valuation SET insured_cents = 380000000 WHERE id = 'r8assetops1'"
    )
    assert "agreed_under_insured" in failing_checks(store)


def test_assetops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_insurance_valuation, "r8assetops1", "insurance_valuation")
    assert_duplicate(seeded_engine, make_spares_audit, "r8assetops2", "spares_audit")
    assert_duplicate(seeded_engine, make_tool_calibration, "r8assetops3", "tool_calibration")
    assert_duplicate(seeded_engine, make_vehicle_replacement, "r8assetops4", "vehicle_replacement")


def test_assetops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "assetops",
        ("insurance_valuation", "spares_audit", "tool_calibration", "vehicle_replacement"),
        ("insured_cents", "spares_lines_counted", "tools_calibrated", "replacement_budget_cents"),
    )
