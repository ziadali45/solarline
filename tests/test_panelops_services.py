"""Module operations workflow gates assert outcomes."""

from solarline import services_panelops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_connector_inspection,
    make_hotspot_scan,
    make_soiling_measurement,
    make_string_balance_test,
)


def test_close_soiling_measurement_gate(seeded_engine: Engine) -> None:
    make_soiling_measurement(seeded_engine, "r8panelops1bad", loss_bp="520")
    seeded_engine.transition("soiling_measurement", "r8panelops1bad", "assessed", "boss")
    with assert_refusal("soiling_action_mismatch"):
        services_panelops.close_soiling_measurement(seeded_engine, "r8panelops1bad", "boss")
    make_soiling_measurement(seeded_engine, "r8panelops1", measured_on="2027-08-15")
    seeded_engine.transition("soiling_measurement", "r8panelops1", "assessed", "boss")
    done = services_panelops.close_soiling_measurement(seeded_engine, "r8panelops1", "boss")
    assert done["state"] == "closed"


def test_close_hotspot_scan_gate(seeded_engine: Engine) -> None:
    make_hotspot_scan(seeded_engine, "r8panelops2bad", replaced="0")
    seeded_engine.transition("hotspot_scan", "r8panelops2bad", "scanned", "boss")
    with assert_refusal("hotspots_unreplaced"):
        services_panelops.close_hotspot_scan(seeded_engine, "r8panelops2bad", "boss")
    make_hotspot_scan(seeded_engine, "r8panelops2", scanned_on="2027-08-15")
    seeded_engine.transition("hotspot_scan", "r8panelops2", "scanned", "boss")
    done = services_panelops.close_hotspot_scan(seeded_engine, "r8panelops2", "boss")
    assert done["state"] == "closed"


def test_close_connector_inspection_gate(seeded_engine: Engine) -> None:
    make_connector_inspection(seeded_engine, "r8panelops3bad", remade="1")
    seeded_engine.transition("connector_inspection", "r8panelops3bad", "inspected", "boss")
    with assert_refusal("connectors_unremade"):
        services_panelops.close_connector_inspection(seeded_engine, "r8panelops3bad", "boss")
    make_connector_inspection(seeded_engine, "r8panelops3", inspected_on="2027-08-15")
    seeded_engine.transition("connector_inspection", "r8panelops3", "inspected", "boss")
    done = services_panelops.close_connector_inspection(seeded_engine, "r8panelops3", "boss")
    assert done["state"] == "closed"


def test_accept_string_balance_gate(seeded_engine: Engine) -> None:
    make_string_balance_test(seeded_engine, "r8panelops4bad", spread_bp="700")
    seeded_engine.transition("string_balance_test", "r8panelops4bad", "tested", "boss")
    with assert_refusal("string_spread_over_limit"):
        services_panelops.accept_string_balance(seeded_engine, "r8panelops4bad", "boss")
    make_string_balance_test(seeded_engine, "r8panelops4", tested_on="2027-08-15")
    seeded_engine.transition("string_balance_test", "r8panelops4", "tested", "boss")
    done = services_panelops.accept_string_balance(seeded_engine, "r8panelops4", "boss")
    assert done["state"] == "accepted"
