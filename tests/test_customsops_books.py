"""Customs operations book, checks and CLI assert outcomes."""

from solarline import reports, services_customsops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bonded_warehouse_record,
    make_duty_payment_record,
    make_import_declaration_record,
    make_origin_certificate_check,
    make_tariff_classification_review,
)


def _seed_customsops(engine: Engine) -> None:
    make_import_declaration_record(engine, "r10customsops1")
    services_customsops.accept_import_declaration_record(engine, "r10customsops1", "boss")
    make_duty_payment_record(engine, "r10customsops2")
    services_customsops.settle_duty_payment_record(engine, "r10customsops2", "boss")
    make_origin_certificate_check(engine, "r10customsops3")
    services_customsops.verify_origin_certificate_check(engine, "r10customsops3", "boss")
    make_bonded_warehouse_record(engine, "r10customsops4")
    services_customsops.complete_bonded_warehouse_record(engine, "r10customsops4", "boss")
    make_tariff_classification_review(engine, "r10customsops5")
    services_customsops.accept_tariff_classification_review(engine, "r10customsops5", "boss")


def test_customsops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_customsops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "customsops", "2027-12-31")
    assert book["declaration_lines"] == 48
    assert book["duty_paid_total_cents"] == 1840000
    assert book["certificates_checked"] == 36
    assert book["bonded_cost_cents"] == 610000
    assert book["classification_lines"] == 64


def test_customsops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_customsops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_declaration_short",
            "settled_duty_short",
            "verified_missing_certificates_over",
            "completed_pallets_over_capacity",
            "accepted_classification_short",
        ),
    )
    store.execute(
        "UPDATE import_declaration_record SET lines_declared = 20 WHERE id = 'r10customsops1'"
    )
    assert "accepted_declaration_short" in failing_checks(store)


def test_customsops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_import_declaration_record, "r10customsops1", "import_declaration_record"
    )
    assert_duplicate(
        seeded_engine, make_duty_payment_record, "r10customsops2", "duty_payment_record"
    )
    assert_duplicate(
        seeded_engine, make_origin_certificate_check, "r10customsops3", "origin_certificate_check"
    )
    assert_duplicate(
        seeded_engine, make_bonded_warehouse_record, "r10customsops4", "bonded_warehouse_record"
    )
    assert_duplicate(
        seeded_engine,
        make_tariff_classification_review,
        "r10customsops5",
        "tariff_classification_review",
    )


def test_customsops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "customsops",
        (
            "import_declaration_record",
            "duty_payment_record",
            "origin_certificate_check",
            "bonded_warehouse_record",
            "tariff_classification_review",
        ),
        (
            "declaration_lines",
            "duty_paid_total_cents",
            "certificates_checked",
            "bonded_cost_cents",
            "classification_lines",
        ),
    )
