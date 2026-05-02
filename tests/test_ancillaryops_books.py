"""Ancillary service operations book, checks and CLI assert outcomes."""

from solarline import reports, services_ancillaryops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_ancillary_revenue_settlement,
    make_ancillary_service_offer,
    make_black_start_drill,
    make_fast_frequency_reserve,
    make_frequency_response_delivery,
    make_grid_support_dispatch,
    make_inertia_emulation_setting,
    make_power_factor_correction,
    make_reactive_power_support,
    make_voltage_control_service,
)


def _seed_ancillaryops(engine: Engine) -> None:
    make_frequency_response_delivery(engine, "r9ancillaryops1")
    services_ancillaryops.deliver_frequency_response_delivery(engine, "r9ancillaryops1", "boss")
    make_reactive_power_support(engine, "r9ancillaryops2")
    services_ancillaryops.supply_reactive_power_support(engine, "r9ancillaryops2", "boss")
    make_voltage_control_service(engine, "r9ancillaryops3")
    services_ancillaryops.verify_voltage_control_service(engine, "r9ancillaryops3", "boss")
    make_black_start_drill(engine, "r9ancillaryops4")
    services_ancillaryops.pass_black_start_drill(engine, "r9ancillaryops4", "boss")
    make_inertia_emulation_setting(engine, "r9ancillaryops5")
    services_ancillaryops.apply_inertia_emulation_setting(engine, "r9ancillaryops5", "boss")
    make_ancillary_service_offer(engine, "r9ancillaryops6")
    services_ancillaryops.submit_ancillary_service_offer(engine, "r9ancillaryops6", "boss")
    make_fast_frequency_reserve(engine, "r9ancillaryops7")
    services_ancillaryops.deploy_fast_frequency_reserve(engine, "r9ancillaryops7", "boss")
    make_power_factor_correction(engine, "r9ancillaryops8")
    services_ancillaryops.verify_power_factor_correction(engine, "r9ancillaryops8", "boss")
    make_ancillary_revenue_settlement(engine, "r9ancillaryops9")
    services_ancillaryops.accept_ancillary_revenue_settlement(engine, "r9ancillaryops9", "boss")
    make_grid_support_dispatch(engine, "r9ancillaryops10")
    services_ancillaryops.complete_grid_support_dispatch(engine, "r9ancillaryops10", "boss")


def test_ancillaryops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_ancillaryops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "ancillaryops", "2027-12-31")
    assert book["response_kw"] == 1500
    assert book["kvar_supplied"] == 820
    assert book["voltage_services"] == 1
    assert book["black_start_drills"] == 1
    assert book["inertia_settings"] == 1
    assert book["ancillary_offer_cents"] == 940000
    assert book["deployed_kw"] == 900
    assert book["power_factor_corrections"] == 1
    assert book["ancillary_settled_cents"] == 4275000
    assert book["grid_support_cents"] == 780000


def test_ancillaryops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_ancillaryops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "delivered_frequency_response_short",
            "supplied_reactive_support_short",
            "verified_voltage_deviation_over",
            "passed_black_start_too_slow",
            "applied_inertia_emulation_short",
            "submitted_ancillary_offer_over",
            "deployed_fast_reserve_short",
            "verified_power_factor_low",
            "accepted_ancillary_settlement_short",
            "completed_grid_support_short",
        ),
    )
    store.execute(
        "UPDATE frequency_response_delivery SET response_kw = 1050 WHERE id = 'r9ancillaryops1'"
    )
    assert "delivered_frequency_response_short" in failing_checks(store)


def test_ancillaryops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_frequency_response_delivery,
        "r9ancillaryops1",
        "frequency_response_delivery",
    )
    assert_duplicate(
        seeded_engine, make_reactive_power_support, "r9ancillaryops2", "reactive_power_support"
    )
    assert_duplicate(
        seeded_engine, make_voltage_control_service, "r9ancillaryops3", "voltage_control_service"
    )
    assert_duplicate(seeded_engine, make_black_start_drill, "r9ancillaryops4", "black_start_drill")
    assert_duplicate(
        seeded_engine,
        make_inertia_emulation_setting,
        "r9ancillaryops5",
        "inertia_emulation_setting",
    )
    assert_duplicate(
        seeded_engine, make_ancillary_service_offer, "r9ancillaryops6", "ancillary_service_offer"
    )
    assert_duplicate(
        seeded_engine, make_fast_frequency_reserve, "r9ancillaryops7", "fast_frequency_reserve"
    )
    assert_duplicate(
        seeded_engine, make_power_factor_correction, "r9ancillaryops8", "power_factor_correction"
    )
    assert_duplicate(
        seeded_engine,
        make_ancillary_revenue_settlement,
        "r9ancillaryops9",
        "ancillary_revenue_settlement",
    )
    assert_duplicate(
        seeded_engine, make_grid_support_dispatch, "r9ancillaryops10", "grid_support_dispatch"
    )


def test_ancillaryops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "ancillaryops",
        (
            "frequency_response_delivery",
            "reactive_power_support",
            "voltage_control_service",
            "black_start_drill",
            "inertia_emulation_setting",
            "ancillary_service_offer",
            "fast_frequency_reserve",
            "power_factor_correction",
            "ancillary_revenue_settlement",
            "grid_support_dispatch",
        ),
        (
            "response_kw",
            "kvar_supplied",
            "voltage_services",
            "black_start_drills",
            "inertia_settings",
            "ancillary_offer_cents",
            "deployed_kw",
            "power_factor_corrections",
            "ancillary_settled_cents",
            "grid_support_cents",
        ),
    )
