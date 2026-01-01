"""Grid operations workflow gates assert outcomes."""

from solarline import services_gridops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_metering_point,
    make_outage_notice,
    make_protection_setting,
    make_switching_order,
)


def test_acknowledge_outage_gate(seeded_engine: Engine) -> None:
    make_outage_notice(seeded_engine, "r8gridops1bad", notice_days="3")
    with assert_refusal("outage_notice_short"):
        services_gridops.acknowledge_outage(seeded_engine, "r8gridops1bad", "boss")
    make_outage_notice(seeded_engine, "r8gridops1", starts_on="2027-08-15")
    done = services_gridops.acknowledge_outage(seeded_engine, "r8gridops1", "boss")
    assert done["state"] == "acknowledged"


def test_approve_switching_order_gate(seeded_engine: Engine) -> None:
    make_switching_order(seeded_engine, "r8gridops2bad", checked_steps="4")
    with assert_refusal("switching_steps_unchecked"):
        services_gridops.approve_switching_order(seeded_engine, "r8gridops2bad", "boss")
    make_switching_order(seeded_engine, "r8gridops2", circuit_ref="CKT-7-2")
    done = services_gridops.approve_switching_order(seeded_engine, "r8gridops2", "boss")
    assert done["state"] == "approved"


def test_apply_protection_setting_gate(seeded_engine: Engine) -> None:
    make_protection_setting(seeded_engine, "r8gridops3bad", pickup_a="640")
    with assert_refusal("protection_pickup_over_rating"):
        services_gridops.apply_protection_setting(seeded_engine, "r8gridops3bad", "boss")
    make_protection_setting(seeded_engine, "r8gridops3", relay_ref="RLY-3-2")
    done = services_gridops.apply_protection_setting(seeded_engine, "r8gridops3", "boss")
    assert done["state"] == "applied"


def test_register_metering_point_gate(seeded_engine: Engine) -> None:
    make_metering_point(seeded_engine, "r8gridops4bad", export_kw="6000")
    with assert_refusal("metering_export_over_capacity"):
        services_gridops.register_metering_point(seeded_engine, "r8gridops4bad", "boss")
    make_metering_point(seeded_engine, "r8gridops4", mpan_ref="MPAN-991-2")
    done = services_gridops.register_metering_point(seeded_engine, "r8gridops4", "boss")
    assert done["state"] == "registered"
