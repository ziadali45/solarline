"""Ancillary service operations workflow gates assert outcomes."""

from solarline import services_ancillaryops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_frequency_response_delivery = _conftest.make_frequency_response_delivery
make_reactive_power_support = _conftest.make_reactive_power_support
make_voltage_control_service = _conftest.make_voltage_control_service
make_black_start_drill = _conftest.make_black_start_drill
make_inertia_emulation_setting = _conftest.make_inertia_emulation_setting
make_ancillary_service_offer = _conftest.make_ancillary_service_offer
make_fast_frequency_reserve = _conftest.make_fast_frequency_reserve
make_power_factor_correction = _conftest.make_power_factor_correction
make_ancillary_revenue_settlement = _conftest.make_ancillary_revenue_settlement
make_grid_support_dispatch = _conftest.make_grid_support_dispatch


def test_deliver_frequency_response_delivery_gate(seeded_engine: Engine) -> None:
    make_frequency_response_delivery(seeded_engine, "r9ancillaryops1bad", response_kw="1050")
    with assert_refusal("frequency_response_short"):
        services_ancillaryops.deliver_frequency_response_delivery(
            seeded_engine, "r9ancillaryops1bad", "boss"
        )
    make_frequency_response_delivery(seeded_engine, "r9ancillaryops1", delivered_on="2027-11-01")
    done = services_ancillaryops.deliver_frequency_response_delivery(
        seeded_engine, "r9ancillaryops1", "boss"
    )
    assert done["state"] == "delivered"


def test_supply_reactive_power_support_gate(seeded_engine: Engine) -> None:
    make_reactive_power_support(seeded_engine, "r9ancillaryops2bad", kvar_supplied="540")
    with assert_refusal("reactive_support_short"):
        services_ancillaryops.supply_reactive_power_support(
            seeded_engine, "r9ancillaryops2bad", "boss"
        )
    make_reactive_power_support(seeded_engine, "r9ancillaryops2", supplied_on="2027-11-02")
    done = services_ancillaryops.supply_reactive_power_support(
        seeded_engine, "r9ancillaryops2", "boss"
    )
    assert done["state"] == "supplied"


def test_verify_voltage_control_service_gate(seeded_engine: Engine) -> None:
    make_voltage_control_service(seeded_engine, "r9ancillaryops3bad", deviation_bp="820")
    with assert_refusal("voltage_deviation_over"):
        services_ancillaryops.verify_voltage_control_service(
            seeded_engine, "r9ancillaryops3bad", "boss"
        )
    make_voltage_control_service(seeded_engine, "r9ancillaryops3", controlled_on="2027-11-03")
    done = services_ancillaryops.verify_voltage_control_service(
        seeded_engine, "r9ancillaryops3", "boss"
    )
    assert done["state"] == "verified"


def test_pass_black_start_drill_gate(seeded_engine: Engine) -> None:
    make_black_start_drill(seeded_engine, "r9ancillaryops4bad", start_seconds="1260")
    with assert_refusal("black_start_too_slow"):
        services_ancillaryops.pass_black_start_drill(seeded_engine, "r9ancillaryops4bad", "boss")
    make_black_start_drill(seeded_engine, "r9ancillaryops4", drilled_on="2027-11-04")
    done = services_ancillaryops.pass_black_start_drill(seeded_engine, "r9ancillaryops4", "boss")
    assert done["state"] == "passed"


def test_apply_inertia_emulation_setting_gate(seeded_engine: Engine) -> None:
    make_inertia_emulation_setting(seeded_engine, "r9ancillaryops5bad", emulated_bp="5200")
    with assert_refusal("inertia_emulation_short"):
        services_ancillaryops.apply_inertia_emulation_setting(
            seeded_engine, "r9ancillaryops5bad", "boss"
        )
    make_inertia_emulation_setting(seeded_engine, "r9ancillaryops5", set_on="2027-11-05")
    done = services_ancillaryops.apply_inertia_emulation_setting(
        seeded_engine, "r9ancillaryops5", "boss"
    )
    assert done["state"] == "applied"


def test_submit_ancillary_service_offer_gate(seeded_engine: Engine) -> None:
    make_ancillary_service_offer(seeded_engine, "r9ancillaryops6bad", offered_mw="26")
    with assert_refusal("ancillary_offer_over_cap"):
        services_ancillaryops.submit_ancillary_service_offer(
            seeded_engine, "r9ancillaryops6bad", "boss"
        )
    make_ancillary_service_offer(seeded_engine, "r9ancillaryops6", offered_on="2027-11-06")
    done = services_ancillaryops.submit_ancillary_service_offer(
        seeded_engine, "r9ancillaryops6", "boss"
    )
    assert done["state"] == "submitted"


def test_deploy_fast_frequency_reserve_gate(seeded_engine: Engine) -> None:
    make_fast_frequency_reserve(seeded_engine, "r9ancillaryops7bad", deployed_kw="600")
    with assert_refusal("fast_reserve_short"):
        services_ancillaryops.deploy_fast_frequency_reserve(
            seeded_engine, "r9ancillaryops7bad", "boss"
        )
    make_fast_frequency_reserve(seeded_engine, "r9ancillaryops7", deployed_on="2027-11-07")
    done = services_ancillaryops.deploy_fast_frequency_reserve(
        seeded_engine, "r9ancillaryops7", "boss"
    )
    assert done["state"] == "deployed"


def test_verify_power_factor_correction_gate(seeded_engine: Engine) -> None:
    make_power_factor_correction(seeded_engine, "r9ancillaryops8bad", power_factor_bp="9200")
    with assert_refusal("power_factor_low"):
        services_ancillaryops.verify_power_factor_correction(
            seeded_engine, "r9ancillaryops8bad", "boss"
        )
    make_power_factor_correction(seeded_engine, "r9ancillaryops8", corrected_on="2027-11-08")
    done = services_ancillaryops.verify_power_factor_correction(
        seeded_engine, "r9ancillaryops8", "boss"
    )
    assert done["state"] == "verified"


def test_accept_ancillary_revenue_settlement_gate(seeded_engine: Engine) -> None:
    make_ancillary_revenue_settlement(seeded_engine, "r9ancillaryops9bad", settled_cents="31000.00")
    with assert_refusal("ancillary_settlement_short"):
        services_ancillaryops.accept_ancillary_revenue_settlement(
            seeded_engine, "r9ancillaryops9bad", "boss"
        )
    make_ancillary_revenue_settlement(seeded_engine, "r9ancillaryops9", settled_on="2027-11-09")
    done = services_ancillaryops.accept_ancillary_revenue_settlement(
        seeded_engine, "r9ancillaryops9", "boss"
    )
    assert done["state"] == "accepted"


def test_complete_grid_support_dispatch_gate(seeded_engine: Engine) -> None:
    make_grid_support_dispatch(seeded_engine, "r9ancillaryops10bad", support_kw="750")
    with assert_refusal("grid_support_short"):
        services_ancillaryops.complete_grid_support_dispatch(
            seeded_engine, "r9ancillaryops10bad", "boss"
        )
    make_grid_support_dispatch(seeded_engine, "r9ancillaryops10", due_on="2027-11-22")
    done = services_ancillaryops.complete_grid_support_dispatch(
        seeded_engine, "r9ancillaryops10", "boss"
    )
    assert done["state"] == "completed"
