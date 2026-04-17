"""Decommissioning operations book, checks and CLI assert outcomes."""

from solarline import reports, services_decommissioningops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_array_disconnection_record,
    make_asbestos_sheet_clearance,
    make_buried_cable_recovery,
    make_decommissioning_bond_release,
    make_grid_disconnection_certificate,
    make_inverter_decommissioning_record,
    make_land_restoration_survey,
    make_module_dismantling_batch,
    make_mounting_post_extraction,
    make_site_handover_inspection,
)


def _seed_decommissioningops(engine: Engine) -> None:
    make_array_disconnection_record(engine, "r9decommissioningops1")
    services_decommissioningops.confirm_array_disconnection_record(
        engine, "r9decommissioningops1", "boss"
    )
    make_module_dismantling_batch(engine, "r9decommissioningops2")
    services_decommissioningops.complete_module_dismantling_batch(
        engine, "r9decommissioningops2", "boss"
    )
    make_inverter_decommissioning_record(engine, "r9decommissioningops3")
    services_decommissioningops.verify_inverter_decommissioning_record(
        engine, "r9decommissioningops3", "boss"
    )
    make_mounting_post_extraction(engine, "r9decommissioningops4")
    services_decommissioningops.extract_mounting_post_extraction(
        engine, "r9decommissioningops4", "boss"
    )
    make_buried_cable_recovery(engine, "r9decommissioningops5")
    services_decommissioningops.recover_buried_cable_recovery(
        engine, "r9decommissioningops5", "boss"
    )
    make_land_restoration_survey(engine, "r9decommissioningops6")
    services_decommissioningops.accept_land_restoration_survey(
        engine, "r9decommissioningops6", "boss"
    )
    make_site_handover_inspection(engine, "r9decommissioningops7")
    services_decommissioningops.close_site_handover_inspection(
        engine, "r9decommissioningops7", "boss"
    )
    make_decommissioning_bond_release(engine, "r9decommissioningops8")
    services_decommissioningops.release_decommissioning_bond_release(
        engine, "r9decommissioningops8", "boss"
    )
    make_asbestos_sheet_clearance(engine, "r9decommissioningops9")
    services_decommissioningops.certify_asbestos_sheet_clearance(
        engine, "r9decommissioningops9", "boss"
    )
    make_grid_disconnection_certificate(engine, "r9decommissioningops10")
    services_decommissioningops.approve_grid_disconnection_certificate(
        engine, "r9decommissioningops10", "boss"
    )


def test_decommissioningops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_decommissioningops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "decommissioningops", "2027-12-31")
    assert book["strings_isolated_total"] == 96
    assert book["modules_dismantled_total"] == 1840
    assert book["inverters_deenergised_total"] == 24
    assert book["posts_extracted_total"] == 1260
    assert book["cable_metres_recovered_total"] == 9400
    assert book["hectares_restored_total"] == 42
    assert book["handover_holdback_cents"] == 1500000
    assert book["bond_released_total_cents"] == 4500000
    assert book["asbestos_sheets_removed"] == 148
    assert book["disconnection_certificates"] == 1


def test_decommissioningops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_decommissioningops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "confirmed_strings_left_connected",
            "completed_dismantling_batch_short",
            "verified_inverters_still_energised",
            "extracted_posts_left_in_ground",
            "recovered_buried_cable_left",
            "accepted_topsoil_cover_short",
            "closed_handover_defects_open",
            "released_bond_over_held",
            "certified_asbestos_sheets_remaining",
            "approved_feeders_still_supplied",
        ),
    )
    store.execute(
        "UPDATE array_disconnection_record SET strings_isolated = 61 "
        "WHERE id = 'r9decommissioningops1'"
    )
    assert "confirmed_strings_left_connected" in failing_checks(store)


def test_decommissioningops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_array_disconnection_record,
        "r9decommissioningops1",
        "array_disconnection_record",
    )
    assert_duplicate(
        seeded_engine,
        make_module_dismantling_batch,
        "r9decommissioningops2",
        "module_dismantling_batch",
    )
    assert_duplicate(
        seeded_engine,
        make_inverter_decommissioning_record,
        "r9decommissioningops3",
        "inverter_decommissioning_record",
    )
    assert_duplicate(
        seeded_engine,
        make_mounting_post_extraction,
        "r9decommissioningops4",
        "mounting_post_extraction",
    )
    assert_duplicate(
        seeded_engine, make_buried_cable_recovery, "r9decommissioningops5", "buried_cable_recovery"
    )
    assert_duplicate(
        seeded_engine,
        make_land_restoration_survey,
        "r9decommissioningops6",
        "land_restoration_survey",
    )
    assert_duplicate(
        seeded_engine,
        make_site_handover_inspection,
        "r9decommissioningops7",
        "site_handover_inspection",
    )
    assert_duplicate(
        seeded_engine,
        make_decommissioning_bond_release,
        "r9decommissioningops8",
        "decommissioning_bond_release",
    )
    assert_duplicate(
        seeded_engine,
        make_asbestos_sheet_clearance,
        "r9decommissioningops9",
        "asbestos_sheet_clearance",
    )
    assert_duplicate(
        seeded_engine,
        make_grid_disconnection_certificate,
        "r9decommissioningops10",
        "grid_disconnection_certificate",
    )


def test_decommissioningops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "decommissioningops",
        (
            "array_disconnection_record",
            "module_dismantling_batch",
            "inverter_decommissioning_record",
            "mounting_post_extraction",
            "buried_cable_recovery",
            "land_restoration_survey",
            "site_handover_inspection",
            "decommissioning_bond_release",
            "asbestos_sheet_clearance",
            "grid_disconnection_certificate",
        ),
        (
            "strings_isolated_total",
            "modules_dismantled_total",
            "inverters_deenergised_total",
            "posts_extracted_total",
            "cable_metres_recovered_total",
            "hectares_restored_total",
            "handover_holdback_cents",
            "bond_released_total_cents",
            "asbestos_sheets_removed",
            "disconnection_certificates",
        ),
    )
