"""Flood operations workflow gates assert outcomes."""

from solarline import services_floodops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_bund_inspection,
    make_culvert_clearance,
    make_drainage_check,
    make_flood_plan_review,
    make_water_level_sensor_check,
)


def test_verify_drainage_check_gate(seeded_engine: Engine) -> None:
    make_drainage_check(seeded_engine, "r9floodops1bad", channels_blocked="30")
    with assert_refusal("blocked_channels_over"):
        services_floodops.verify_drainage_check(seeded_engine, "r9floodops1bad", "boss")
    make_drainage_check(seeded_engine, "r9floodops1", checked_on="2027-09-19")
    done = services_floodops.verify_drainage_check(seeded_engine, "r9floodops1", "boss")
    assert done["state"] == "verified"


def test_pass_bund_inspection_gate(seeded_engine: Engine) -> None:
    make_bund_inspection(seeded_engine, "r9floodops2bad", bund_volume_l="6000")
    with assert_refusal("bund_too_small"):
        services_floodops.pass_bund_inspection(seeded_engine, "r9floodops2bad", "boss")
    make_bund_inspection(seeded_engine, "r9floodops2", inspected_on="2027-09-20")
    done = services_floodops.pass_bund_inspection(seeded_engine, "r9floodops2", "boss")
    assert done["state"] == "passed"


def test_accept_flood_plan_review_gate(seeded_engine: Engine) -> None:
    make_flood_plan_review(seeded_engine, "r9floodops3bad", actions_done="3")
    with assert_refusal("flood_plan_incomplete"):
        services_floodops.accept_flood_plan_review(seeded_engine, "r9floodops3bad", "boss")
    make_flood_plan_review(seeded_engine, "r9floodops3", reviewed_on="2027-09-21")
    done = services_floodops.accept_flood_plan_review(seeded_engine, "r9floodops3", "boss")
    assert done["state"] == "accepted"


def test_complete_culvert_clearance_gate(seeded_engine: Engine) -> None:
    make_culvert_clearance(seeded_engine, "r9floodops4bad", culverts_cleared="5")
    with assert_refusal("culvert_clearance_short"):
        services_floodops.complete_culvert_clearance(seeded_engine, "r9floodops4bad", "boss")
    make_culvert_clearance(seeded_engine, "r9floodops4", due_on="2027-10-25")
    done = services_floodops.complete_culvert_clearance(seeded_engine, "r9floodops4", "boss")
    assert done["state"] == "completed"


def test_verify_water_level_sensor_check_gate(seeded_engine: Engine) -> None:
    make_water_level_sensor_check(seeded_engine, "r9floodops5bad", sensors_faulty="24")
    with assert_refusal("faulty_sensors_over"):
        services_floodops.verify_water_level_sensor_check(seeded_engine, "r9floodops5bad", "boss")
    make_water_level_sensor_check(seeded_engine, "r9floodops5", checked_on="2027-09-22")
    done = services_floodops.verify_water_level_sensor_check(seeded_engine, "r9floodops5", "boss")
    assert done["state"] == "verified"
