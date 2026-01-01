"""Inverter operations workflow gates assert outcomes."""

from solarline import services_inverterops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_capacitor_bank,
    make_derating_event,
    make_fan_replacement,
    make_firmware_config,
)


def test_close_derating_event_gate(seeded_engine: Engine) -> None:
    make_derating_event(seeded_engine, "r8inverterops1bad", derated_bp="12000")
    seeded_engine.transition("derating_event", "r8inverterops1bad", "reviewed", "boss")
    with assert_refusal("derating_implausible"):
        services_inverterops.close_derating_event(seeded_engine, "r8inverterops1bad", "boss")
    make_derating_event(seeded_engine, "r8inverterops1", event_on="2027-08-15")
    seeded_engine.transition("derating_event", "r8inverterops1", "reviewed", "boss")
    done = services_inverterops.close_derating_event(seeded_engine, "r8inverterops1", "boss")
    assert done["state"] == "closed"


def test_verify_fan_replacement_gate(seeded_engine: Engine) -> None:
    make_fan_replacement(seeded_engine, "r8inverterops2bad", run_hours="0")
    seeded_engine.transition("fan_replacement", "r8inverterops2bad", "replaced", "boss")
    with assert_refusal("fan_hours_invalid"):
        services_inverterops.verify_fan_replacement(seeded_engine, "r8inverterops2bad", "boss")
    make_fan_replacement(seeded_engine, "r8inverterops2", inverter_ref="INV-01-2")
    seeded_engine.transition("fan_replacement", "r8inverterops2", "replaced", "boss")
    done = services_inverterops.verify_fan_replacement(seeded_engine, "r8inverterops2", "boss")
    assert done["state"] == "verified"


def test_accept_capacitor_bank_gate(seeded_engine: Engine) -> None:
    make_capacitor_bank(seeded_engine, "r8inverterops3bad", capacitance_uf="2000")
    seeded_engine.transition("capacitor_bank", "r8inverterops3bad", "tested", "boss")
    with assert_refusal("capacitance_low"):
        services_inverterops.accept_capacitor_bank(seeded_engine, "r8inverterops3bad", "boss")
    make_capacitor_bank(seeded_engine, "r8inverterops3", bank_ref="CAP-01-2")
    seeded_engine.transition("capacitor_bank", "r8inverterops3", "tested", "boss")
    done = services_inverterops.accept_capacitor_bank(seeded_engine, "r8inverterops3", "boss")
    assert done["state"] == "accepted"


def test_verify_firmware_config_gate(seeded_engine: Engine) -> None:
    make_firmware_config(seeded_engine, "r8inverterops4bad", value_w="14000")
    seeded_engine.transition("firmware_config", "r8inverterops4bad", "applied", "boss")
    with assert_refusal("config_over_rating"):
        services_inverterops.verify_firmware_config(seeded_engine, "r8inverterops4bad", "boss")
    make_firmware_config(seeded_engine, "r8inverterops4", inverter_ref="INV-01-2")
    seeded_engine.transition("firmware_config", "r8inverterops4", "applied", "boss")
    done = services_inverterops.verify_firmware_config(seeded_engine, "r8inverterops4", "boss")
    assert done["state"] == "verified"
