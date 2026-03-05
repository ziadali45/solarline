"""Settlement operations book, checks and CLI assert outcomes."""

from solarline import reports, services_settlementops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_availability_payment_calculation,
    make_credit_note_issuance,
    make_curtailment_compensation_claim,
    make_deemed_generation_estimate,
    make_imbalance_charge_review,
    make_metered_generation_settlement,
    make_payment_run_authorisation,
    make_ppa_invoice_run,
    make_settlement_reconciliation,
    make_tariff_rate_application,
)


def _seed_settlementops(engine: Engine) -> None:
    make_metered_generation_settlement(engine, "r9settlementops1")
    services_settlementops.settle_metered_generation_settlement(engine, "r9settlementops1", "boss")
    make_imbalance_charge_review(engine, "r9settlementops2")
    services_settlementops.review_imbalance_charge_review(engine, "r9settlementops2", "boss")
    make_ppa_invoice_run(engine, "r9settlementops3")
    services_settlementops.issue_ppa_invoice_run(engine, "r9settlementops3", "boss")
    make_curtailment_compensation_claim(engine, "r9settlementops4")
    services_settlementops.approve_curtailment_compensation_claim(
        engine, "r9settlementops4", "boss"
    )
    make_availability_payment_calculation(engine, "r9settlementops5")
    services_settlementops.certify_availability_payment_calculation(
        engine, "r9settlementops5", "boss"
    )
    make_deemed_generation_estimate(engine, "r9settlementops6")
    services_settlementops.accept_deemed_generation_estimate(engine, "r9settlementops6", "boss")
    make_tariff_rate_application(engine, "r9settlementops7")
    services_settlementops.apply_tariff_rate_application(engine, "r9settlementops7", "boss")
    make_settlement_reconciliation(engine, "r9settlementops8")
    services_settlementops.reconcile_settlement_reconciliation(engine, "r9settlementops8", "boss")
    make_credit_note_issuance(engine, "r9settlementops9")
    services_settlementops.release_credit_note_issuance(engine, "r9settlementops9", "boss")
    make_payment_run_authorisation(engine, "r9settlementops10")
    services_settlementops.confirm_payment_run_authorisation(engine, "r9settlementops10", "boss")


def test_settlementops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_settlementops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "settlementops", "2027-12-31")
    assert book["settled_megawatt_hours"] == 1840
    assert book["imbalance_kwh_total"] == 4200
    assert book["ppa_invoices_issued"] == 24
    assert book["curtailed_mwh_claimed"] == 310
    assert book["availability_payment_total"] == 2740000
    assert book["deemed_mwh_total"] == 145
    assert book["tariff_revenue_total"] == 6630000
    assert book["entries_reconciled_total"] == 640
    assert book["credit_notes_issued_total"] == 7
    assert book["payments_authorised_total"] == 58


def test_settlementops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_settlementops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "settled_generation_settlement_short",
            "reviewed_imbalance_over_allowance",
            "issued_ppa_invoices_short",
            "approved_curtailment_claim_over",
            "certified_availability_below_threshold",
            "accepted_deemed_generation_over_cap",
            "applied_tariff_uplift_over_cap",
            "reconciled_settlement_reconciliation_short",
            "released_credit_notes_over_approved",
            "confirmed_payment_run_short",
        ),
    )
    store.execute(
        "UPDATE metered_generation_settlement SET megawatt_hours_settled = 1200 "
        "WHERE id = 'r9settlementops1'"
    )
    assert "settled_generation_settlement_short" in failing_checks(store)


def test_settlementops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_metered_generation_settlement,
        "r9settlementops1",
        "metered_generation_settlement",
    )
    assert_duplicate(
        seeded_engine, make_imbalance_charge_review, "r9settlementops2", "imbalance_charge_review"
    )
    assert_duplicate(seeded_engine, make_ppa_invoice_run, "r9settlementops3", "ppa_invoice_run")
    assert_duplicate(
        seeded_engine,
        make_curtailment_compensation_claim,
        "r9settlementops4",
        "curtailment_compensation_claim",
    )
    assert_duplicate(
        seeded_engine,
        make_availability_payment_calculation,
        "r9settlementops5",
        "availability_payment_calculation",
    )
    assert_duplicate(
        seeded_engine,
        make_deemed_generation_estimate,
        "r9settlementops6",
        "deemed_generation_estimate",
    )
    assert_duplicate(
        seeded_engine, make_tariff_rate_application, "r9settlementops7", "tariff_rate_application"
    )
    assert_duplicate(
        seeded_engine,
        make_settlement_reconciliation,
        "r9settlementops8",
        "settlement_reconciliation",
    )
    assert_duplicate(
        seeded_engine, make_credit_note_issuance, "r9settlementops9", "credit_note_issuance"
    )
    assert_duplicate(
        seeded_engine,
        make_payment_run_authorisation,
        "r9settlementops10",
        "payment_run_authorisation",
    )


def test_settlementops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "settlementops",
        (
            "metered_generation_settlement",
            "imbalance_charge_review",
            "ppa_invoice_run",
            "curtailment_compensation_claim",
            "availability_payment_calculation",
            "deemed_generation_estimate",
            "tariff_rate_application",
            "settlement_reconciliation",
            "credit_note_issuance",
            "payment_run_authorisation",
        ),
        (
            "settled_megawatt_hours",
            "imbalance_kwh_total",
            "ppa_invoices_issued",
            "curtailed_mwh_claimed",
            "availability_payment_total",
            "deemed_mwh_total",
            "tariff_revenue_total",
            "entries_reconciled_total",
            "credit_notes_issued_total",
            "payments_authorised_total",
        ),
    )
