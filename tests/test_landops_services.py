"""Land operations workflow gates assert outcomes."""

from solarline import services_landops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_access_track_inspection,
    make_drainage_ditch_clearance,
    make_fence_inspection,
    make_grazing_agreement,
)


def test_close_track_inspection_gate(seeded_engine: Engine) -> None:
    make_access_track_inspection(seeded_engine, "r8landops1bad", rut_depth_mm="120")
    seeded_engine.transition("access_track_inspection", "r8landops1bad", "inspected", "boss")
    with assert_refusal("track_verdict_mismatch"):
        services_landops.close_track_inspection(seeded_engine, "r8landops1bad", "boss")
    make_access_track_inspection(seeded_engine, "r8landops1", inspected_on="2027-08-15")
    seeded_engine.transition("access_track_inspection", "r8landops1", "inspected", "boss")
    done = services_landops.close_track_inspection(seeded_engine, "r8landops1", "boss")
    assert done["state"] == "closed"


def test_verify_ditch_clearance_gate(seeded_engine: Engine) -> None:
    make_drainage_ditch_clearance(seeded_engine, "r8landops2bad", length_m="300")
    seeded_engine.transition("drainage_ditch_clearance", "r8landops2bad", "cleared", "boss")
    with assert_refusal("ditch_clearance_short"):
        services_landops.verify_ditch_clearance(seeded_engine, "r8landops2bad", "boss")
    make_drainage_ditch_clearance(seeded_engine, "r8landops2", cleared_on="2027-08-15")
    seeded_engine.transition("drainage_ditch_clearance", "r8landops2", "cleared", "boss")
    done = services_landops.verify_ditch_clearance(seeded_engine, "r8landops2", "boss")
    assert done["state"] == "verified"


def test_close_fence_inspection_gate(seeded_engine: Engine) -> None:
    make_fence_inspection(seeded_engine, "r8landops3bad", breaches="3")
    seeded_engine.transition("fence_inspection", "r8landops3bad", "inspected", "boss")
    with assert_refusal("fence_condition_mismatch"):
        services_landops.close_fence_inspection(seeded_engine, "r8landops3bad", "boss")
    make_fence_inspection(seeded_engine, "r8landops3", inspected_on="2027-08-15")
    seeded_engine.transition("fence_inspection", "r8landops3", "inspected", "boss")
    done = services_landops.close_fence_inspection(seeded_engine, "r8landops3", "boss")
    assert done["state"] == "closed"


def test_activate_grazing_gate(seeded_engine: Engine) -> None:
    make_grazing_agreement(seeded_engine, "r8landops4bad", sheep_count="450")
    with assert_refusal("grazing_over_stocked"):
        services_landops.activate_grazing(seeded_engine, "r8landops4bad", "boss")
    make_grazing_agreement(seeded_engine, "r8landops4", grazer="Hill Farm-2")
    done = services_landops.activate_grazing(seeded_engine, "r8landops4", "boss")
    assert done["state"] == "active"
