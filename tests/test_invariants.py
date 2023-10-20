"""Cross-record invariants refuse impossible operational states."""

import pytest

from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import create, make_invoice, make_project, make_spare_part, make_stock_movement


def test_safety_permit_needs_risk_assessment(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "safety_permit",
        "sp1",
        project_id="pr1",
        kind="electrical_isolation",
        issued_by_id="boss",
        valid_from="2027-02-01",
        valid_until="2027-02-12",
        risk_assessment_done="false",
    )
    with pytest.raises(RefusalError) as caught:
        seeded_engine.transition("safety_permit", "sp1", "active", "boss")
    assert caught.value.code == "risk_assessment_missing"


def test_stock_cannot_go_negative(seeded_engine: Engine) -> None:
    make_spare_part(seeded_engine, "mc4")
    with pytest.raises(RefusalError) as caught:
        make_stock_movement(seeded_engine, "sm1", kind="issue", quantity_delta="-1")
    assert caught.value.code == "stock_negative"


def test_crew_double_booking_refused(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine, "crew", "crew-a", name="Alpha", lead_id="boss", size="4", specialism="roof"
    )
    payload = {
        "project_id": "pr1",
        "crew_id": "crew-a",
        "starts_on": "2027-02-01",
        "ends_on": "2027-02-05",
        "role": "install",
    }
    seeded_engine.create("assignment", "as1", payload, "boss")
    with pytest.raises(RefusalError) as caught:
        seeded_engine.create("assignment", "as2", payload, "boss")
    assert caught.value.code == "crew_double_booked"


def test_milestone_shares_capped(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    base = {
        "project_id": "pr1",
        "label": "Stage",
        "amount_cents": "100.00",
        "due_on": "2027-02-12",
        "trigger": "signing",
    }
    seeded_engine.create("milestone", "ms1", {**base, "share_bp": "7000"}, "boss")
    with pytest.raises(RefusalError) as caught:
        seeded_engine.create("milestone", "ms2", {**base, "share_bp": "4000"}, "boss")
    assert caught.value.code == "milestone_shares_exceed"


def test_invoice_paid_needs_cleared_cover(seeded_engine: Engine) -> None:
    make_invoice(seeded_engine, "inv1", tax_bp="0", total_cents="100.00")
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    with pytest.raises(RefusalError) as caught:
        seeded_engine.transition("invoice", "inv1", "paid", "boss")
    assert caught.value.code == "invoice_unpaid"


def test_handover_needs_passed_tests(seeded_engine: Engine) -> None:
    make_project(seeded_engine)
    for target in ("scheduled", "installing", "commissioning"):
        seeded_engine.transition("project", "pr1", target, "boss")
    with pytest.raises(RefusalError) as caught:
        seeded_engine.transition("project", "pr1", "handover", "boss")
    assert caught.value.code == "commissioning_incomplete"


def test_contract_dates_must_be_ordered(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "service_contract",
            "scx",
            customer_id="acme",
            site_id="site1",
            tier="standard",
            annual_fee_cents="100.00",
            starts_on="2028-03-01",
            ends_on="2027-03-01",
            response_hours="48",
            availability_target_bp="9800",
            included_visits="1",
            auto_renew="false",
        )


def test_purchase_total_must_match_parts(seeded_engine: Engine) -> None:
    from tests.test_procurement import make_supplier

    make_supplier(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "purchase_order",
            "pox",
            supplier_id="sup1",
            number="PO-X",
            ordered_on="2027-02-01",
            expected_on="2027-02-22",
            subtotal_cents="100.00",
            freight_cents="10.00",
            total_cents="999.00",
            terms="net_30",
        )


def test_training_dates_must_be_ordered(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "training_record",
            "trx",
            staff_id="boss",
            course="first_aid",
            completed_on="2027-01-10",
            expires_on="2026-01-10",
            provider="MedSafe",
            passed="true",
        )


def test_renewal_must_extend_contract(seeded_engine: Engine) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "contract_renewal",
            "crx",
            contract_id="sc1",
            offered_on="2027-06-01",
            new_ends_on="2027-12-31",
            new_annual_fee_cents="2400.00",
            uplift_bp="0",
        )


def test_minor_incident_records_no_lost_days(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "incident_report",
            "irx",
            reported_by_id="boss",
            occurred_on="2027-02-03",
            kind="injury",
            severity="minor",
            summary="Sprain",
            lost_days="2",
        )


def test_toolbox_talk_needs_attendees(seeded_engine: Engine) -> None:
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "toolbox_talk",
            "ttx",
            led_by_id="boss",
            held_on="2027-02-03",
            topic="Working at height",
            attendees="0",
            signoff_complete="false",
        )


def test_empty_goods_receipt_refused(seeded_engine: Engine) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "goods_receipt",
            "grx",
            order_id="po1",
            received_on="2027-02-20",
            received_by_id="boss",
            units_received="0",
            units_rejected="0",
        )


def test_sla_credit_period_ordered(seeded_engine: Engine) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "sla_credit",
            "slax",
            contract_id="sc1",
            period_start="2027-03-31",
            period_end="2027-03-01",
            measured_availability_bp="9750",
            target_availability_bp="9900",
            credit_cents="60.00",
            reason="Outage",
        )


def test_purchase_line_total_must_match(seeded_engine: Engine) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "purchase_line",
            "plx",
            order_id="po1",
            description="Panels",
            quantity="19",
            unit_price_cents="120.00",
            line_total_cents="999.00",
        )


def test_quote_line_total_must_match(seeded_engine: Engine) -> None:
    from tests.conftest import make_quote

    make_quote(seeded_engine)
    with pytest.raises(RefusalError):
        create(
            seeded_engine,
            "quote_line",
            "qlx",
            quote_id="q1",
            kind="panel",
            description="Panels",
            quantity="19",
            unit_price_cents="120.00",
            line_total_cents="999.00",
        )
