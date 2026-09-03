"""Waste operations book, checks and CLI assert outcomes."""

from solarline import reports, services_wasteops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_hazardous_consignment_record,
    make_packaging_waste_record,
    make_panel_recycling_batch,
    make_spill_response_drill,
    make_waste_transfer_audit,
)


def _seed_wasteops(engine: Engine) -> None:
    make_panel_recycling_batch(engine, "r10wasteops1")
    services_wasteops.complete_panel_recycling_batch(engine, "r10wasteops1", "boss")
    make_packaging_waste_record(engine, "r10wasteops2")
    services_wasteops.review_packaging_waste_record(engine, "r10wasteops2", "boss")
    make_hazardous_consignment_record(engine, "r10wasteops3")
    services_wasteops.complete_hazardous_consignment_record(engine, "r10wasteops3", "boss")
    make_spill_response_drill(engine, "r10wasteops4")
    services_wasteops.complete_spill_response_drill(engine, "r10wasteops4", "boss")
    make_waste_transfer_audit(engine, "r10wasteops5")
    services_wasteops.review_waste_transfer_audit(engine, "r10wasteops5", "boss")


def test_wasteops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_wasteops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "wasteops", "2027-12-31")
    assert book["panels_recycled"] == 340
    assert book["waste_kg_diverted"] == 820
    assert book["drums_shipped"] == 26
    assert book["spill_drill_actions"] == 14
    assert book["transfer_notes_checked"] == 96


def test_wasteops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_wasteops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_panel_recycling_short",
            "reviewed_diverted_over",
            "completed_consignment_short",
            "completed_spill_drill_short",
            "reviewed_transfer_notes_over",
        ),
    )
    store.execute(
        "UPDATE panel_recycling_batch SET panels_recycled = 120 WHERE id = 'r10wasteops1'"
    )
    assert "completed_panel_recycling_short" in failing_checks(store)


def test_wasteops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_panel_recycling_batch, "r10wasteops1", "panel_recycling_batch"
    )
    assert_duplicate(
        seeded_engine, make_packaging_waste_record, "r10wasteops2", "packaging_waste_record"
    )
    assert_duplicate(
        seeded_engine,
        make_hazardous_consignment_record,
        "r10wasteops3",
        "hazardous_consignment_record",
    )
    assert_duplicate(
        seeded_engine, make_spill_response_drill, "r10wasteops4", "spill_response_drill"
    )
    assert_duplicate(
        seeded_engine, make_waste_transfer_audit, "r10wasteops5", "waste_transfer_audit"
    )


def test_wasteops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "wasteops",
        (
            "panel_recycling_batch",
            "packaging_waste_record",
            "hazardous_consignment_record",
            "spill_response_drill",
            "waste_transfer_audit",
        ),
        (
            "panels_recycled",
            "waste_kg_diverted",
            "drums_shipped",
            "spill_drill_actions",
            "transfer_notes_checked",
        ),
    )
