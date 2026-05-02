"""Offset operations book, checks and CLI assert outcomes."""

from solarline import reports, services_offsetops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_biodiversity_offset_plan,
    make_carbon_credit_issuance,
    make_carbon_offset_purchase,
    make_emissions_offset_audit,
    make_guarantee_origin_transfer,
    make_net_zero_ledger_entry,
    make_offset_project_diligence,
    make_offset_retirement_certificate,
    make_offset_shortfall_notice,
    make_renewable_certificate_sale,
)


def _seed_offsetops(engine: Engine) -> None:
    make_carbon_offset_purchase(engine, "r9offsetops1")
    services_offsetops.confirm_carbon_offset_purchase(engine, "r9offsetops1", "boss")
    make_offset_retirement_certificate(engine, "r9offsetops2")
    services_offsetops.retire_offset_retirement_certificate(engine, "r9offsetops2", "boss")
    make_renewable_certificate_sale(engine, "r9offsetops3")
    services_offsetops.confirm_renewable_certificate_sale(engine, "r9offsetops3", "boss")
    make_emissions_offset_audit(engine, "r9offsetops4")
    services_offsetops.verify_emissions_offset_audit(engine, "r9offsetops4", "boss")
    make_guarantee_origin_transfer(engine, "r9offsetops5")
    services_offsetops.confirm_guarantee_origin_transfer(engine, "r9offsetops5", "boss")
    make_offset_project_diligence(engine, "r9offsetops6")
    services_offsetops.accept_offset_project_diligence(engine, "r9offsetops6", "boss")
    make_biodiversity_offset_plan(engine, "r9offsetops7")
    services_offsetops.complete_biodiversity_offset_plan(engine, "r9offsetops7", "boss")
    make_carbon_credit_issuance(engine, "r9offsetops8")
    services_offsetops.issue_carbon_credit_issuance(engine, "r9offsetops8", "boss")
    make_offset_shortfall_notice(engine, "r9offsetops9")
    services_offsetops.review_offset_shortfall_notice(engine, "r9offsetops9", "boss")
    make_net_zero_ledger_entry(engine, "r9offsetops10")
    services_offsetops.accept_net_zero_ledger_entry(engine, "r9offsetops10", "boss")


def test_offsetops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_offsetops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "offsetops", "2027-12-31")
    assert book["offset_tonnes_bought"] == 2400
    assert book["certificates_retired"] == 1800
    assert book["certificate_sale_cents"] == 5760000
    assert book["emissions_tonnes"] == 1950
    assert book["origin_mwh_transferred"] == 8400
    assert book["offset_diligence_reviews"] == 1
    assert book["biodiversity_restoration_cents"] == 5175000
    assert book["credits_issued"] == 1500
    assert book["offset_shortfall_tonnes"] == 60
    assert book["net_tonnes"] == 120


def test_offsetops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_offsetops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "confirmed_offset_purchase_short",
            "retired_offset_certificates_short",
            "confirmed_certificate_sale_over",
            "verified_emissions_over_offsets",
            "confirmed_origin_transfer_over",
            "accepted_offset_quality_low",
            "completed_biodiversity_offset_short",
            "issued_credits_over_verified",
            "reviewed_offset_shortfall_over",
            "accepted_net_tonnes_over",
        ),
    )
    store.execute(
        "UPDATE carbon_offset_purchase SET tonnes_bought = 1600 WHERE id = 'r9offsetops1'"
    )
    assert "confirmed_offset_purchase_short" in failing_checks(store)


def test_offsetops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_carbon_offset_purchase, "r9offsetops1", "carbon_offset_purchase"
    )
    assert_duplicate(
        seeded_engine,
        make_offset_retirement_certificate,
        "r9offsetops2",
        "offset_retirement_certificate",
    )
    assert_duplicate(
        seeded_engine, make_renewable_certificate_sale, "r9offsetops3", "renewable_certificate_sale"
    )
    assert_duplicate(
        seeded_engine, make_emissions_offset_audit, "r9offsetops4", "emissions_offset_audit"
    )
    assert_duplicate(
        seeded_engine, make_guarantee_origin_transfer, "r9offsetops5", "guarantee_origin_transfer"
    )
    assert_duplicate(
        seeded_engine, make_offset_project_diligence, "r9offsetops6", "offset_project_diligence"
    )
    assert_duplicate(
        seeded_engine, make_biodiversity_offset_plan, "r9offsetops7", "biodiversity_offset_plan"
    )
    assert_duplicate(
        seeded_engine, make_carbon_credit_issuance, "r9offsetops8", "carbon_credit_issuance"
    )
    assert_duplicate(
        seeded_engine, make_offset_shortfall_notice, "r9offsetops9", "offset_shortfall_notice"
    )
    assert_duplicate(
        seeded_engine, make_net_zero_ledger_entry, "r9offsetops10", "net_zero_ledger_entry"
    )


def test_offsetops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "offsetops",
        (
            "carbon_offset_purchase",
            "offset_retirement_certificate",
            "renewable_certificate_sale",
            "emissions_offset_audit",
            "guarantee_origin_transfer",
            "offset_project_diligence",
            "biodiversity_offset_plan",
            "carbon_credit_issuance",
            "offset_shortfall_notice",
            "net_zero_ledger_entry",
        ),
        (
            "offset_tonnes_bought",
            "certificates_retired",
            "certificate_sale_cents",
            "emissions_tonnes",
            "origin_mwh_transferred",
            "offset_diligence_reviews",
            "biodiversity_restoration_cents",
            "credits_issued",
            "offset_shortfall_tonnes",
            "net_tonnes",
        ),
    )
