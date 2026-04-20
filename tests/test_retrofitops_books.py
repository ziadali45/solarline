"""Retrofit operations book, checks and CLI assert outcomes."""

from solarline import reports, services_retrofitops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_battery_storage_retrofit,
    make_bifacial_panel_retrofit,
    make_dc_combiner_rewiring,
    make_inverter_upgrade_record,
    make_monitoring_gateway_retrofit,
    make_optimizer_retrofit_batch,
    make_retrofit_commissioning_test,
    make_retrofit_yield_uplift_review,
    make_roof_rail_reinforcement,
    make_tracker_controller_retrofit,
)


def _seed_retrofitops(engine: Engine) -> None:
    make_optimizer_retrofit_batch(engine, "r9retrofitops1")
    services_retrofitops.install_optimizer_retrofit_batch(engine, "r9retrofitops1", "boss")
    make_inverter_upgrade_record(engine, "r9retrofitops2")
    services_retrofitops.verify_inverter_upgrade_record(engine, "r9retrofitops2", "boss")
    make_bifacial_panel_retrofit(engine, "r9retrofitops3")
    services_retrofitops.complete_bifacial_panel_retrofit(engine, "r9retrofitops3", "boss")
    make_tracker_controller_retrofit(engine, "r9retrofitops4")
    services_retrofitops.commission_tracker_controller_retrofit(engine, "r9retrofitops4", "boss")
    make_monitoring_gateway_retrofit(engine, "r9retrofitops5")
    services_retrofitops.validate_monitoring_gateway_retrofit(engine, "r9retrofitops5", "boss")
    make_battery_storage_retrofit(engine, "r9retrofitops6")
    services_retrofitops.energise_battery_storage_retrofit(engine, "r9retrofitops6", "boss")
    make_dc_combiner_rewiring(engine, "r9retrofitops7")
    services_retrofitops.rewire_dc_combiner_rewiring(engine, "r9retrofitops7", "boss")
    make_roof_rail_reinforcement(engine, "r9retrofitops8")
    services_retrofitops.reinforce_roof_rail_reinforcement(engine, "r9retrofitops8", "boss")
    make_retrofit_commissioning_test(engine, "r9retrofitops9")
    services_retrofitops.pass_retrofit_commissioning_test(engine, "r9retrofitops9", "boss")
    make_retrofit_yield_uplift_review(engine, "r9retrofitops10")
    services_retrofitops.accept_retrofit_yield_uplift_review(engine, "r9retrofitops10", "boss")


def test_retrofitops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_retrofitops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "retrofitops", "2027-12-31")
    assert book["optimizers_fitted_total"] == 720
    assert book["upgraded_capacity_kw_total"] == 1500
    assert book["bifacial_panels_fitted_total"] == 960
    assert book["tracker_controllers_replaced"] == 48
    assert book["gateways_online_total"] == 18
    assert book["storage_kwh_added_total"] == 2150
    assert book["combiners_rewired_total"] == 36
    assert book["rails_strengthened_total"] == 420
    assert book["commissioning_tests_passed_total"] == 64
    assert book["retrofit_extra_revenue_cents"] == 5850000


def test_retrofitops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_retrofitops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "installed_optimizers_fitted_short",
            "verified_upgrade_capacity_short",
            "completed_bifacial_panels_short",
            "commissioned_tracker_controllers_short",
            "validated_gateways_offline",
            "energised_storage_retrofit_short",
            "rewired_combiners_unrewired",
            "reinforced_rails_unstrengthened",
            "passed_commissioning_tests_short",
            "accepted_yield_uplift_short",
        ),
    )
    store.execute(
        "UPDATE optimizer_retrofit_batch SET optimizers_fitted = 455 WHERE id = 'r9retrofitops1'"
    )
    assert "installed_optimizers_fitted_short" in failing_checks(store)


def test_retrofitops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_optimizer_retrofit_batch, "r9retrofitops1", "optimizer_retrofit_batch"
    )
    assert_duplicate(
        seeded_engine, make_inverter_upgrade_record, "r9retrofitops2", "inverter_upgrade_record"
    )
    assert_duplicate(
        seeded_engine, make_bifacial_panel_retrofit, "r9retrofitops3", "bifacial_panel_retrofit"
    )
    assert_duplicate(
        seeded_engine,
        make_tracker_controller_retrofit,
        "r9retrofitops4",
        "tracker_controller_retrofit",
    )
    assert_duplicate(
        seeded_engine,
        make_monitoring_gateway_retrofit,
        "r9retrofitops5",
        "monitoring_gateway_retrofit",
    )
    assert_duplicate(
        seeded_engine, make_battery_storage_retrofit, "r9retrofitops6", "battery_storage_retrofit"
    )
    assert_duplicate(
        seeded_engine, make_dc_combiner_rewiring, "r9retrofitops7", "dc_combiner_rewiring"
    )
    assert_duplicate(
        seeded_engine, make_roof_rail_reinforcement, "r9retrofitops8", "roof_rail_reinforcement"
    )
    assert_duplicate(
        seeded_engine,
        make_retrofit_commissioning_test,
        "r9retrofitops9",
        "retrofit_commissioning_test",
    )
    assert_duplicate(
        seeded_engine,
        make_retrofit_yield_uplift_review,
        "r9retrofitops10",
        "retrofit_yield_uplift_review",
    )


def test_retrofitops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "retrofitops",
        (
            "optimizer_retrofit_batch",
            "inverter_upgrade_record",
            "bifacial_panel_retrofit",
            "tracker_controller_retrofit",
            "monitoring_gateway_retrofit",
            "battery_storage_retrofit",
            "dc_combiner_rewiring",
            "roof_rail_reinforcement",
            "retrofit_commissioning_test",
            "retrofit_yield_uplift_review",
        ),
        (
            "optimizers_fitted_total",
            "upgraded_capacity_kw_total",
            "bifacial_panels_fitted_total",
            "tracker_controllers_replaced",
            "gateways_online_total",
            "storage_kwh_added_total",
            "combiners_rewired_total",
            "rails_strengthened_total",
            "commissioning_tests_passed_total",
            "retrofit_extra_revenue_cents",
        ),
    )
