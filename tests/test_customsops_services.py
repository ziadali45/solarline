"""Customs operations workflow gates assert outcomes."""

from solarline import services_customsops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_import_declaration_record = _conftest.make_import_declaration_record
make_duty_payment_record = _conftest.make_duty_payment_record
make_origin_certificate_check = _conftest.make_origin_certificate_check
make_bonded_warehouse_record = _conftest.make_bonded_warehouse_record
make_tariff_classification_review = _conftest.make_tariff_classification_review


def test_accept_import_declaration_record_gate(seeded_engine: Engine) -> None:
    make_import_declaration_record(seeded_engine, "r10customsops1bad", lines_declared="20")
    with assert_refusal("declaration_lines_short"):
        services_customsops.accept_import_declaration_record(
            seeded_engine, "r10customsops1bad", "boss"
        )
    make_import_declaration_record(seeded_engine, "r10customsops1", declared_on="2028-01-08")
    done = services_customsops.accept_import_declaration_record(
        seeded_engine, "r10customsops1", "boss"
    )
    assert done["state"] == "accepted"


def test_settle_duty_payment_record_gate(seeded_engine: Engine) -> None:
    make_duty_payment_record(seeded_engine, "r10customsops2bad", duty_paid_cents="9200.00")
    with assert_refusal("duty_payment_short"):
        services_customsops.settle_duty_payment_record(seeded_engine, "r10customsops2bad", "boss")
    make_duty_payment_record(seeded_engine, "r10customsops2", due_on="2028-01-25")
    done = services_customsops.settle_duty_payment_record(seeded_engine, "r10customsops2", "boss")
    assert done["state"] == "settled"


def test_verify_origin_certificate_check_gate(seeded_engine: Engine) -> None:
    make_origin_certificate_check(seeded_engine, "r10customsops3bad", certificates_missing="49")
    with assert_refusal("missing_certificates_over"):
        services_customsops.verify_origin_certificate_check(
            seeded_engine, "r10customsops3bad", "boss"
        )
    make_origin_certificate_check(seeded_engine, "r10customsops3", checked_on="2028-01-10")
    done = services_customsops.verify_origin_certificate_check(
        seeded_engine, "r10customsops3", "boss"
    )
    assert done["state"] == "verified"


def test_complete_bonded_warehouse_record_gate(seeded_engine: Engine) -> None:
    make_bonded_warehouse_record(seeded_engine, "r10customsops4bad", pallets_stored="290")
    with assert_refusal("pallets_over_capacity"):
        services_customsops.complete_bonded_warehouse_record(
            seeded_engine, "r10customsops4bad", "boss"
        )
    make_bonded_warehouse_record(seeded_engine, "r10customsops4", due_on="2028-01-26")
    done = services_customsops.complete_bonded_warehouse_record(
        seeded_engine, "r10customsops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_tariff_classification_review_gate(seeded_engine: Engine) -> None:
    make_tariff_classification_review(seeded_engine, "r10customsops5bad", lines_reviewed="28")
    with assert_refusal("classification_review_short"):
        services_customsops.accept_tariff_classification_review(
            seeded_engine, "r10customsops5bad", "boss"
        )
    make_tariff_classification_review(seeded_engine, "r10customsops5", reviewed_on="2028-01-12")
    done = services_customsops.accept_tariff_classification_review(
        seeded_engine, "r10customsops5", "boss"
    )
    assert done["state"] == "accepted"
