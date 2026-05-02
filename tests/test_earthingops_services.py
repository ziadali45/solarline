"""Earthing operations workflow gates assert outcomes."""

from solarline import services_earthingops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_bonding_audit,
    make_earth_grid_extension,
    make_earth_resistance_test,
    make_electrode_inspection,
    make_lightning_down_conductor_check,
)


def test_pass_earth_resistance_test_gate(seeded_engine: Engine) -> None:
    make_earth_resistance_test(seeded_engine, "r9earthingops1bad", resistance_milliohm="15000")
    with assert_refusal("earth_resistance_over"):
        services_earthingops.pass_earth_resistance_test(seeded_engine, "r9earthingops1bad", "boss")
    make_earth_resistance_test(seeded_engine, "r9earthingops1", tested_on="2027-08-27")
    done = services_earthingops.pass_earth_resistance_test(seeded_engine, "r9earthingops1", "boss")
    assert done["state"] == "passed"


def test_verify_electrode_inspection_gate(seeded_engine: Engine) -> None:
    make_electrode_inspection(seeded_engine, "r9earthingops2bad", electrodes_failed="90")
    with assert_refusal("failed_electrodes_over"):
        services_earthingops.verify_electrode_inspection(seeded_engine, "r9earthingops2bad", "boss")
    make_electrode_inspection(seeded_engine, "r9earthingops2", inspected_on="2027-08-28")
    done = services_earthingops.verify_electrode_inspection(seeded_engine, "r9earthingops2", "boss")
    assert done["state"] == "verified"


def test_pass_bonding_audit_gate(seeded_engine: Engine) -> None:
    make_bonding_audit(seeded_engine, "r9earthingops3bad", bonds_missing="600")
    with assert_refusal("missing_bonds_over"):
        services_earthingops.pass_bonding_audit(seeded_engine, "r9earthingops3bad", "boss")
    make_bonding_audit(seeded_engine, "r9earthingops3", audited_on="2027-08-29")
    done = services_earthingops.pass_bonding_audit(seeded_engine, "r9earthingops3", "boss")
    assert done["state"] == "passed"


def test_verify_lightning_down_conductor_check_gate(seeded_engine: Engine) -> None:
    make_lightning_down_conductor_check(seeded_engine, "r9earthingops4bad", conductors_damaged="40")
    with assert_refusal("damaged_conductors_over"):
        services_earthingops.verify_lightning_down_conductor_check(
            seeded_engine, "r9earthingops4bad", "boss"
        )
    make_lightning_down_conductor_check(seeded_engine, "r9earthingops4", checked_on="2027-08-30")
    done = services_earthingops.verify_lightning_down_conductor_check(
        seeded_engine, "r9earthingops4", "boss"
    )
    assert done["state"] == "verified"


def test_complete_earth_grid_extension_gate(seeded_engine: Engine) -> None:
    make_earth_grid_extension(seeded_engine, "r9earthingops5bad", metres_added="200")
    with assert_refusal("earth_extension_short"):
        services_earthingops.complete_earth_grid_extension(
            seeded_engine, "r9earthingops5bad", "boss"
        )
    make_earth_grid_extension(seeded_engine, "r9earthingops5", due_on="2027-09-30")
    done = services_earthingops.complete_earth_grid_extension(
        seeded_engine, "r9earthingops5", "boss"
    )
    assert done["state"] == "completed"
