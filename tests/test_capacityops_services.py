"""Capacity operations workflow gates assert outcomes."""

from solarline import services_capacityops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_nameplate_capacity_audit = _conftest.make_nameplate_capacity_audit
make_export_capacity_test = _conftest.make_export_capacity_test
make_availability_capacity_claim = _conftest.make_availability_capacity_claim
make_curtailment_capacity_notice = _conftest.make_curtailment_capacity_notice
make_capacity_upgrade_plan = _conftest.make_capacity_upgrade_plan
make_inverter_loading_balance = _conftest.make_inverter_loading_balance
make_capacity_factor_review = _conftest.make_capacity_factor_review
make_grid_capacity_reservation = _conftest.make_grid_capacity_reservation
make_peak_capacity_dispatch = _conftest.make_peak_capacity_dispatch
make_capacity_shortfall_notice = _conftest.make_capacity_shortfall_notice


def test_verify_nameplate_capacity_audit_gate(seeded_engine: Engine) -> None:
    make_nameplate_capacity_audit(seeded_engine, "r9capacityops1bad", declared_kw="5400")
    with assert_refusal("declared_over_nameplate"):
        services_capacityops.verify_nameplate_capacity_audit(
            seeded_engine, "r9capacityops1bad", "boss"
        )
    make_nameplate_capacity_audit(seeded_engine, "r9capacityops1", audited_on="2027-11-01")
    done = services_capacityops.verify_nameplate_capacity_audit(
        seeded_engine, "r9capacityops1", "boss"
    )
    assert done["state"] == "verified"


def test_pass_export_capacity_test_gate(seeded_engine: Engine) -> None:
    make_export_capacity_test(seeded_engine, "r9capacityops2bad", export_kw="5600")
    with assert_refusal("export_over_connection"):
        services_capacityops.pass_export_capacity_test(seeded_engine, "r9capacityops2bad", "boss")
    make_export_capacity_test(seeded_engine, "r9capacityops2", tested_on="2027-11-02")
    done = services_capacityops.pass_export_capacity_test(seeded_engine, "r9capacityops2", "boss")
    assert done["state"] == "passed"


def test_accept_availability_capacity_claim_gate(seeded_engine: Engine) -> None:
    make_availability_capacity_claim(seeded_engine, "r9capacityops3bad", available_bp="9100")
    with assert_refusal("availability_below_contract"):
        services_capacityops.accept_availability_capacity_claim(
            seeded_engine, "r9capacityops3bad", "boss"
        )
    make_availability_capacity_claim(seeded_engine, "r9capacityops3", claimed_on="2027-11-03")
    done = services_capacityops.accept_availability_capacity_claim(
        seeded_engine, "r9capacityops3", "boss"
    )
    assert done["state"] == "accepted"


def test_acknowledge_curtailment_capacity_notice_gate(seeded_engine: Engine) -> None:
    make_curtailment_capacity_notice(seeded_engine, "r9capacityops4bad", curtailed_kw="700")
    with assert_refusal("curtailment_below_instruction"):
        services_capacityops.acknowledge_curtailment_capacity_notice(
            seeded_engine, "r9capacityops4bad", "boss"
        )
    make_curtailment_capacity_notice(seeded_engine, "r9capacityops4", noticed_on="2027-11-04")
    done = services_capacityops.acknowledge_curtailment_capacity_notice(
        seeded_engine, "r9capacityops4", "boss"
    )
    assert done["state"] == "acknowledged"


def test_complete_capacity_upgrade_plan_gate(seeded_engine: Engine) -> None:
    make_capacity_upgrade_plan(seeded_engine, "r9capacityops5bad", added_kw="450")
    with assert_refusal("capacity_upgrade_short"):
        services_capacityops.complete_capacity_upgrade_plan(
            seeded_engine, "r9capacityops5bad", "boss"
        )
    make_capacity_upgrade_plan(seeded_engine, "r9capacityops5", due_on="2027-11-20")
    done = services_capacityops.complete_capacity_upgrade_plan(
        seeded_engine, "r9capacityops5", "boss"
    )
    assert done["state"] == "completed"


def test_accept_inverter_loading_balance_gate(seeded_engine: Engine) -> None:
    make_inverter_loading_balance(seeded_engine, "r9capacityops6bad", dc_kw="1700")
    with assert_refusal("dc_loading_over_limit"):
        services_capacityops.accept_inverter_loading_balance(
            seeded_engine, "r9capacityops6bad", "boss"
        )
    make_inverter_loading_balance(seeded_engine, "r9capacityops6", balanced_on="2027-11-05")
    done = services_capacityops.accept_inverter_loading_balance(
        seeded_engine, "r9capacityops6", "boss"
    )
    assert done["state"] == "accepted"


def test_accept_capacity_factor_review_gate(seeded_engine: Engine) -> None:
    make_capacity_factor_review(seeded_engine, "r9capacityops7bad", factor_bp="1980")
    with assert_refusal("capacity_factor_below_forecast"):
        services_capacityops.accept_capacity_factor_review(
            seeded_engine, "r9capacityops7bad", "boss"
        )
    make_capacity_factor_review(seeded_engine, "r9capacityops7", reviewed_on="2027-11-06")
    done = services_capacityops.accept_capacity_factor_review(
        seeded_engine, "r9capacityops7", "boss"
    )
    assert done["state"] == "accepted"


def test_confirm_grid_capacity_reservation_gate(seeded_engine: Engine) -> None:
    make_grid_capacity_reservation(seeded_engine, "r9capacityops8bad", reserved_kw="5200")
    with assert_refusal("reservation_over_offer"):
        services_capacityops.confirm_grid_capacity_reservation(
            seeded_engine, "r9capacityops8bad", "boss"
        )
    make_grid_capacity_reservation(seeded_engine, "r9capacityops8", reserved_on="2027-11-07")
    done = services_capacityops.confirm_grid_capacity_reservation(
        seeded_engine, "r9capacityops8", "boss"
    )
    assert done["state"] == "confirmed"


def test_deliver_peak_capacity_dispatch_gate(seeded_engine: Engine) -> None:
    make_peak_capacity_dispatch(seeded_engine, "r9capacityops9bad", dispatched_kw="2900")
    with assert_refusal("peak_dispatch_short"):
        services_capacityops.deliver_peak_capacity_dispatch(
            seeded_engine, "r9capacityops9bad", "boss"
        )
    make_peak_capacity_dispatch(seeded_engine, "r9capacityops9", dispatched_on="2027-11-08")
    done = services_capacityops.deliver_peak_capacity_dispatch(
        seeded_engine, "r9capacityops9", "boss"
    )
    assert done["state"] == "delivered"


def test_review_capacity_shortfall_notice_gate(seeded_engine: Engine) -> None:
    make_capacity_shortfall_notice(seeded_engine, "r9capacityops10bad", shortfall_kw="480")
    with assert_refusal("shortfall_over_tolerance"):
        services_capacityops.review_capacity_shortfall_notice(
            seeded_engine, "r9capacityops10bad", "boss"
        )
    make_capacity_shortfall_notice(seeded_engine, "r9capacityops10", notified_on="2027-11-09")
    done = services_capacityops.review_capacity_shortfall_notice(
        seeded_engine, "r9capacityops10", "boss"
    )
    assert done["state"] == "reviewed"
