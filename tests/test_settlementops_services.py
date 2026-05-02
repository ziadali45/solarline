"""Settlement operations workflow gates assert outcomes."""

from solarline import services_settlementops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_metered_generation_settlement = _conftest.make_metered_generation_settlement
make_imbalance_charge_review = _conftest.make_imbalance_charge_review
make_ppa_invoice_run = _conftest.make_ppa_invoice_run
make_curtailment_compensation_claim = _conftest.make_curtailment_compensation_claim
make_availability_payment_calculation = _conftest.make_availability_payment_calculation
make_deemed_generation_estimate = _conftest.make_deemed_generation_estimate
make_tariff_rate_application = _conftest.make_tariff_rate_application
make_settlement_reconciliation = _conftest.make_settlement_reconciliation
make_credit_note_issuance = _conftest.make_credit_note_issuance
make_payment_run_authorisation = _conftest.make_payment_run_authorisation


def test_settle_metered_generation_settlement_gate(seeded_engine: Engine) -> None:
    make_metered_generation_settlement(
        seeded_engine, "r9settlementops1bad", megawatt_hours_settled="1200"
    )
    with assert_refusal("generation_settlement_short"):
        services_settlementops.settle_metered_generation_settlement(
            seeded_engine, "r9settlementops1bad", "boss"
        )
    make_metered_generation_settlement(seeded_engine, "r9settlementops1", settled_on="2027-11-07")
    done = services_settlementops.settle_metered_generation_settlement(
        seeded_engine, "r9settlementops1", "boss"
    )
    assert done["state"] == "settled"


def test_review_imbalance_charge_review_gate(seeded_engine: Engine) -> None:
    make_imbalance_charge_review(seeded_engine, "r9settlementops2bad", imbalance_kwh="9800")
    with assert_refusal("imbalance_over_allowance"):
        services_settlementops.review_imbalance_charge_review(
            seeded_engine, "r9settlementops2bad", "boss"
        )
    make_imbalance_charge_review(seeded_engine, "r9settlementops2", reviewed_on="2027-11-08")
    done = services_settlementops.review_imbalance_charge_review(
        seeded_engine, "r9settlementops2", "boss"
    )
    assert done["state"] == "reviewed"


def test_issue_ppa_invoice_run_gate(seeded_engine: Engine) -> None:
    make_ppa_invoice_run(seeded_engine, "r9settlementops3bad", invoices_issued="11")
    with assert_refusal("ppa_invoices_short"):
        services_settlementops.issue_ppa_invoice_run(seeded_engine, "r9settlementops3bad", "boss")
    make_ppa_invoice_run(seeded_engine, "r9settlementops3", due_on="2027-11-16")
    done = services_settlementops.issue_ppa_invoice_run(seeded_engine, "r9settlementops3", "boss")
    assert done["state"] == "issued"


def test_approve_curtailment_compensation_claim_gate(seeded_engine: Engine) -> None:
    make_curtailment_compensation_claim(seeded_engine, "r9settlementops4bad", curtailed_mwh="560")
    with assert_refusal("curtailment_claim_over"):
        services_settlementops.approve_curtailment_compensation_claim(
            seeded_engine, "r9settlementops4bad", "boss"
        )
    make_curtailment_compensation_claim(seeded_engine, "r9settlementops4", claimed_on="2027-11-10")
    done = services_settlementops.approve_curtailment_compensation_claim(
        seeded_engine, "r9settlementops4", "boss"
    )
    assert done["state"] == "approved"


def test_certify_availability_payment_calculation_gate(seeded_engine: Engine) -> None:
    make_availability_payment_calculation(
        seeded_engine, "r9settlementops5bad", availability_score_bp="9100"
    )
    with assert_refusal("availability_below_threshold"):
        services_settlementops.certify_availability_payment_calculation(
            seeded_engine, "r9settlementops5bad", "boss"
        )
    make_availability_payment_calculation(
        seeded_engine, "r9settlementops5", calculated_on="2027-11-11"
    )
    done = services_settlementops.certify_availability_payment_calculation(
        seeded_engine, "r9settlementops5", "boss"
    )
    assert done["state"] == "certified"


def test_accept_deemed_generation_estimate_gate(seeded_engine: Engine) -> None:
    make_deemed_generation_estimate(seeded_engine, "r9settlementops6bad", deemed_mwh="280")
    with assert_refusal("deemed_generation_over_cap"):
        services_settlementops.accept_deemed_generation_estimate(
            seeded_engine, "r9settlementops6bad", "boss"
        )
    make_deemed_generation_estimate(seeded_engine, "r9settlementops6", estimated_on="2027-11-12")
    done = services_settlementops.accept_deemed_generation_estimate(
        seeded_engine, "r9settlementops6", "boss"
    )
    assert done["state"] == "accepted"


def test_apply_tariff_rate_application_gate(seeded_engine: Engine) -> None:
    make_tariff_rate_application(seeded_engine, "r9settlementops7bad", tariff_uplift_bp="820")
    with assert_refusal("tariff_uplift_over_cap"):
        services_settlementops.apply_tariff_rate_application(
            seeded_engine, "r9settlementops7bad", "boss"
        )
    make_tariff_rate_application(seeded_engine, "r9settlementops7", applied_on="2027-11-13")
    done = services_settlementops.apply_tariff_rate_application(
        seeded_engine, "r9settlementops7", "boss"
    )
    assert done["state"] == "applied"


def test_reconcile_settlement_reconciliation_gate(seeded_engine: Engine) -> None:
    make_settlement_reconciliation(seeded_engine, "r9settlementops8bad", entries_reconciled="402")
    with assert_refusal("settlement_reconciliation_short"):
        services_settlementops.reconcile_settlement_reconciliation(
            seeded_engine, "r9settlementops8bad", "boss"
        )
    make_settlement_reconciliation(seeded_engine, "r9settlementops8", reconciled_on="2027-11-14")
    done = services_settlementops.reconcile_settlement_reconciliation(
        seeded_engine, "r9settlementops8", "boss"
    )
    assert done["state"] == "reconciled"


def test_release_credit_note_issuance_gate(seeded_engine: Engine) -> None:
    make_credit_note_issuance(seeded_engine, "r9settlementops9bad", credit_notes_issued="16")
    with assert_refusal("credit_notes_over_approved"):
        services_settlementops.release_credit_note_issuance(
            seeded_engine, "r9settlementops9bad", "boss"
        )
    make_credit_note_issuance(seeded_engine, "r9settlementops9", issued_on="2027-11-15")
    done = services_settlementops.release_credit_note_issuance(
        seeded_engine, "r9settlementops9", "boss"
    )
    assert done["state"] == "released"


def test_confirm_payment_run_authorisation_gate(seeded_engine: Engine) -> None:
    make_payment_run_authorisation(seeded_engine, "r9settlementops10bad", payments_authorised="29")
    with assert_refusal("payment_run_short"):
        services_settlementops.confirm_payment_run_authorisation(
            seeded_engine, "r9settlementops10bad", "boss"
        )
    make_payment_run_authorisation(seeded_engine, "r9settlementops10", authorised_on="2027-11-17")
    done = services_settlementops.confirm_payment_run_authorisation(
        seeded_engine, "r9settlementops10", "boss"
    )
    assert done["state"] == "confirmed"
