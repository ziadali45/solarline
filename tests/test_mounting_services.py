"""Mounting hardware workflow gates assert outcomes."""

import pytest

from solarline import errors, services_mounting
from solarline.engine import Engine
from tests.conftest import (
    make_ballast_block,
    make_clamp_record,
    make_mounting_rail,
    make_tracker_drive,
)


def test_inspect_mounting_rail_gate(seeded_engine: Engine) -> None:
    make_mounting_rail(seeded_engine, "r8mounting1bad", span_mm="2000")
    seeded_engine.transition("mounting_rail", "r8mounting1bad", "installed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_mounting.inspect_mounting_rail(seeded_engine, "r8mounting1bad", "boss")
    assert caught.value.code == "rail_span_over"
    make_mounting_rail(seeded_engine, "r8mounting1", rail_ref="RAIL-01-2")
    seeded_engine.transition("mounting_rail", "r8mounting1", "installed", "boss")
    done = services_mounting.inspect_mounting_rail(seeded_engine, "r8mounting1", "boss")
    assert done["state"] == "inspected"


def test_verify_clamp_torque_gate(seeded_engine: Engine) -> None:
    make_clamp_record(seeded_engine, "r8mounting2bad", torque_nm_x10="90")
    seeded_engine.transition("clamp_record", "r8mounting2bad", "torqued", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_mounting.verify_clamp_torque(seeded_engine, "r8mounting2bad", "boss")
    assert caught.value.code == "clamp_torque_low"
    make_clamp_record(seeded_engine, "r8mounting2", clamp_ref="CLP-01-2")
    seeded_engine.transition("clamp_record", "r8mounting2", "torqued", "boss")
    done = services_mounting.verify_clamp_torque(seeded_engine, "r8mounting2", "boss")
    assert done["state"] == "verified"


def test_accept_ballast_gate(seeded_engine: Engine) -> None:
    make_ballast_block(seeded_engine, "r8mounting3bad", mass_kg="100")
    seeded_engine.transition("ballast_block", "r8mounting3bad", "checked", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_mounting.accept_ballast(seeded_engine, "r8mounting3bad", "boss")
    assert caught.value.code == "ballast_light"
    make_ballast_block(seeded_engine, "r8mounting3", block_ref="BAL-01-2")
    seeded_engine.transition("ballast_block", "r8mounting3", "checked", "boss")
    done = services_mounting.accept_ballast(seeded_engine, "r8mounting3", "boss")
    assert done["state"] == "accepted"


def test_activate_tracker_drive_gate(seeded_engine: Engine) -> None:
    make_tracker_drive(seeded_engine, "r8mounting4bad", rows_driven="20")
    seeded_engine.transition("tracker_drive", "r8mounting4bad", "commissioned", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_mounting.activate_tracker_drive(seeded_engine, "r8mounting4bad", "boss")
    assert caught.value.code == "tracker_drive_overloaded"
    make_tracker_drive(seeded_engine, "r8mounting4", drive_ref="TRK-01-2")
    seeded_engine.transition("tracker_drive", "r8mounting4", "commissioned", "boss")
    done = services_mounting.activate_tracker_drive(seeded_engine, "r8mounting4", "boss")
    assert done["state"] == "active"
