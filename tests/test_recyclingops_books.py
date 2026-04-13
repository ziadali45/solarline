"""Recycling operations book, checks and CLI assert outcomes."""

from solarline import reports, services_recyclingops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_aluminium_frame_recovery,
    make_battery_recycling_shipment,
    make_decommissioning_waste_plan,
    make_end_of_life_provision,
    make_glass_recovery_yield,
    make_hazardous_waste_manifest,
    make_module_recycling_batch,
    make_panel_reuse_grading,
    make_recycling_contractor_audit,
    make_silicon_recovery_trial,
)


def _seed_recyclingops(engine: Engine) -> None:
    make_module_recycling_batch(engine, "r9recyclingops1")
    services_recyclingops.process_module_recycling_batch(engine, "r9recyclingops1", "boss")
    make_glass_recovery_yield(engine, "r9recyclingops2")
    services_recyclingops.verify_glass_recovery_yield(engine, "r9recyclingops2", "boss")
    make_aluminium_frame_recovery(engine, "r9recyclingops3")
    services_recyclingops.complete_aluminium_frame_recovery(engine, "r9recyclingops3", "boss")
    make_hazardous_waste_manifest(engine, "r9recyclingops4")
    services_recyclingops.verify_hazardous_waste_manifest(engine, "r9recyclingops4", "boss")
    make_panel_reuse_grading(engine, "r9recyclingops5")
    services_recyclingops.grade_panel_reuse_grading(engine, "r9recyclingops5", "boss")
    make_recycling_contractor_audit(engine, "r9recyclingops6")
    services_recyclingops.accept_recycling_contractor_audit(engine, "r9recyclingops6", "boss")
    make_battery_recycling_shipment(engine, "r9recyclingops7")
    services_recyclingops.consign_battery_recycling_shipment(engine, "r9recyclingops7", "boss")
    make_silicon_recovery_trial(engine, "r9recyclingops8")
    services_recyclingops.review_silicon_recovery_trial(engine, "r9recyclingops8", "boss")
    make_end_of_life_provision(engine, "r9recyclingops9")
    services_recyclingops.accept_end_of_life_provision(engine, "r9recyclingops9", "boss")
    make_decommissioning_waste_plan(engine, "r9recyclingops10")
    services_recyclingops.complete_decommissioning_waste_plan(engine, "r9recyclingops10", "boss")


def test_recyclingops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_recyclingops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "recyclingops", "2027-12-31")
    assert book["modules_recycled"] == 640
    assert book["glass_tonnes"] == 54
    assert book["frames_recovered"] == 598
    assert book["drums_shipped"] == 36
    assert book["panels_graded"] == 420
    assert book["contractor_audits"] == 1
    assert book["cells_shipped"] == 2400
    assert book["silicon_trials"] == 1
    assert book["eol_provision_cents"] == 21000000
    assert book["waste_removal_cents"] == 7340000


def test_recyclingops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_recyclingops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "processed_recycled_over_received",
            "verified_glass_yield_low",
            "completed_frames_over_stripped",
            "verified_drums_over_manifest",
            "graded_passed_panels_over",
            "accepted_diversion_below_target",
            "consigned_cells_over_stored",
            "reviewed_silicon_purity_low",
            "accepted_eol_provision_short",
            "completed_waste_removal_short",
        ),
    )
    store.execute(
        "UPDATE module_recycling_batch SET modules_recycled = 760 WHERE id = 'r9recyclingops1'"
    )
    assert "processed_recycled_over_received" in failing_checks(store)


def test_recyclingops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_module_recycling_batch, "r9recyclingops1", "module_recycling_batch"
    )
    assert_duplicate(
        seeded_engine, make_glass_recovery_yield, "r9recyclingops2", "glass_recovery_yield"
    )
    assert_duplicate(
        seeded_engine, make_aluminium_frame_recovery, "r9recyclingops3", "aluminium_frame_recovery"
    )
    assert_duplicate(
        seeded_engine, make_hazardous_waste_manifest, "r9recyclingops4", "hazardous_waste_manifest"
    )
    assert_duplicate(
        seeded_engine, make_panel_reuse_grading, "r9recyclingops5", "panel_reuse_grading"
    )
    assert_duplicate(
        seeded_engine,
        make_recycling_contractor_audit,
        "r9recyclingops6",
        "recycling_contractor_audit",
    )
    assert_duplicate(
        seeded_engine,
        make_battery_recycling_shipment,
        "r9recyclingops7",
        "battery_recycling_shipment",
    )
    assert_duplicate(
        seeded_engine, make_silicon_recovery_trial, "r9recyclingops8", "silicon_recovery_trial"
    )
    assert_duplicate(
        seeded_engine, make_end_of_life_provision, "r9recyclingops9", "end_of_life_provision"
    )
    assert_duplicate(
        seeded_engine,
        make_decommissioning_waste_plan,
        "r9recyclingops10",
        "decommissioning_waste_plan",
    )


def test_recyclingops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "recyclingops",
        (
            "module_recycling_batch",
            "glass_recovery_yield",
            "aluminium_frame_recovery",
            "hazardous_waste_manifest",
            "panel_reuse_grading",
            "recycling_contractor_audit",
            "battery_recycling_shipment",
            "silicon_recovery_trial",
            "end_of_life_provision",
            "decommissioning_waste_plan",
        ),
        (
            "modules_recycled",
            "glass_tonnes",
            "frames_recovered",
            "drums_shipped",
            "panels_graded",
            "contractor_audits",
            "cells_shipped",
            "silicon_trials",
            "eol_provision_cents",
            "waste_removal_cents",
        ),
    )
