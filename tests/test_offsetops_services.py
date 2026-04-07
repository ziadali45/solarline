"""Offset operations workflow gates assert outcomes."""

from solarline import services_offsetops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_carbon_offset_purchase = _conftest.make_carbon_offset_purchase
make_offset_retirement_certificate = _conftest.make_offset_retirement_certificate
make_renewable_certificate_sale = _conftest.make_renewable_certificate_sale
make_emissions_offset_audit = _conftest.make_emissions_offset_audit
make_guarantee_origin_transfer = _conftest.make_guarantee_origin_transfer
make_offset_project_diligence = _conftest.make_offset_project_diligence
make_biodiversity_offset_plan = _conftest.make_biodiversity_offset_plan
make_carbon_credit_issuance = _conftest.make_carbon_credit_issuance
make_offset_shortfall_notice = _conftest.make_offset_shortfall_notice
make_net_zero_ledger_entry = _conftest.make_net_zero_ledger_entry


def test_confirm_carbon_offset_purchase_gate(seeded_engine: Engine) -> None:
    make_carbon_offset_purchase(seeded_engine, "r9offsetops1bad", tonnes_bought="1600")
    with assert_refusal("offset_purchase_short"):
        services_offsetops.confirm_carbon_offset_purchase(seeded_engine, "r9offsetops1bad", "boss")
    make_carbon_offset_purchase(seeded_engine, "r9offsetops1", bought_on="2027-11-01")
    done = services_offsetops.confirm_carbon_offset_purchase(seeded_engine, "r9offsetops1", "boss")
    assert done["state"] == "confirmed"


def test_retire_offset_retirement_certificate_gate(seeded_engine: Engine) -> None:
    make_offset_retirement_certificate(
        seeded_engine, "r9offsetops2bad", certificates_retired="1200"
    )
    with assert_refusal("offset_retirement_short"):
        services_offsetops.retire_offset_retirement_certificate(
            seeded_engine, "r9offsetops2bad", "boss"
        )
    make_offset_retirement_certificate(seeded_engine, "r9offsetops2", retired_on="2027-11-02")
    done = services_offsetops.retire_offset_retirement_certificate(
        seeded_engine, "r9offsetops2", "boss"
    )
    assert done["state"] == "retired"


def test_confirm_renewable_certificate_sale_gate(seeded_engine: Engine) -> None:
    make_renewable_certificate_sale(seeded_engine, "r9offsetops3bad", certificates_sold="4100")
    with assert_refusal("certificate_sale_over_held"):
        services_offsetops.confirm_renewable_certificate_sale(
            seeded_engine, "r9offsetops3bad", "boss"
        )
    make_renewable_certificate_sale(seeded_engine, "r9offsetops3", sold_on="2027-11-03")
    done = services_offsetops.confirm_renewable_certificate_sale(
        seeded_engine, "r9offsetops3", "boss"
    )
    assert done["state"] == "confirmed"


def test_verify_emissions_offset_audit_gate(seeded_engine: Engine) -> None:
    make_emissions_offset_audit(seeded_engine, "r9offsetops4bad", emissions_tonnes="2600")
    with assert_refusal("emissions_over_offsets"):
        services_offsetops.verify_emissions_offset_audit(seeded_engine, "r9offsetops4bad", "boss")
    make_emissions_offset_audit(seeded_engine, "r9offsetops4", verified_on="2027-11-04")
    done = services_offsetops.verify_emissions_offset_audit(seeded_engine, "r9offsetops4", "boss")
    assert done["state"] == "verified"


def test_confirm_guarantee_origin_transfer_gate(seeded_engine: Engine) -> None:
    make_guarantee_origin_transfer(seeded_engine, "r9offsetops5bad", mwh_transferred="9800")
    with assert_refusal("origin_transfer_over_generated"):
        services_offsetops.confirm_guarantee_origin_transfer(
            seeded_engine, "r9offsetops5bad", "boss"
        )
    make_guarantee_origin_transfer(seeded_engine, "r9offsetops5", transferred_on="2027-11-05")
    done = services_offsetops.confirm_guarantee_origin_transfer(
        seeded_engine, "r9offsetops5", "boss"
    )
    assert done["state"] == "confirmed"


def test_accept_offset_project_diligence_gate(seeded_engine: Engine) -> None:
    make_offset_project_diligence(seeded_engine, "r9offsetops6bad", quality_bp="6100")
    with assert_refusal("offset_quality_low"):
        services_offsetops.accept_offset_project_diligence(seeded_engine, "r9offsetops6bad", "boss")
    make_offset_project_diligence(seeded_engine, "r9offsetops6", assessed_on="2027-11-06")
    done = services_offsetops.accept_offset_project_diligence(seeded_engine, "r9offsetops6", "boss")
    assert done["state"] == "accepted"


def test_complete_biodiversity_offset_plan_gate(seeded_engine: Engine) -> None:
    make_biodiversity_offset_plan(seeded_engine, "r9offsetops7bad", hectares_restored="27")
    with assert_refusal("biodiversity_offset_short"):
        services_offsetops.complete_biodiversity_offset_plan(
            seeded_engine, "r9offsetops7bad", "boss"
        )
    make_biodiversity_offset_plan(seeded_engine, "r9offsetops7", due_on="2027-11-23")
    done = services_offsetops.complete_biodiversity_offset_plan(
        seeded_engine, "r9offsetops7", "boss"
    )
    assert done["state"] == "completed"


def test_issue_carbon_credit_issuance_gate(seeded_engine: Engine) -> None:
    make_carbon_credit_issuance(seeded_engine, "r9offsetops8bad", credits_issued="1900")
    with assert_refusal("credits_over_verified"):
        services_offsetops.issue_carbon_credit_issuance(seeded_engine, "r9offsetops8bad", "boss")
    make_carbon_credit_issuance(seeded_engine, "r9offsetops8", issued_on="2027-11-07")
    done = services_offsetops.issue_carbon_credit_issuance(seeded_engine, "r9offsetops8", "boss")
    assert done["state"] == "issued"


def test_review_offset_shortfall_notice_gate(seeded_engine: Engine) -> None:
    make_offset_shortfall_notice(seeded_engine, "r9offsetops9bad", shortfall_tonnes="220")
    with assert_refusal("offset_shortfall_over_grace"):
        services_offsetops.review_offset_shortfall_notice(seeded_engine, "r9offsetops9bad", "boss")
    make_offset_shortfall_notice(seeded_engine, "r9offsetops9", served_on="2027-11-08")
    done = services_offsetops.review_offset_shortfall_notice(seeded_engine, "r9offsetops9", "boss")
    assert done["state"] == "reviewed"


def test_accept_net_zero_ledger_entry_gate(seeded_engine: Engine) -> None:
    make_net_zero_ledger_entry(seeded_engine, "r9offsetops10bad", net_tonnes="760")
    with assert_refusal("net_tonnes_over_cap"):
        services_offsetops.accept_net_zero_ledger_entry(seeded_engine, "r9offsetops10bad", "boss")
    make_net_zero_ledger_entry(seeded_engine, "r9offsetops10", booked_on="2027-11-09")
    done = services_offsetops.accept_net_zero_ledger_entry(seeded_engine, "r9offsetops10", "boss")
    assert done["state"] == "accepted"
