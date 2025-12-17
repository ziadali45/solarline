"""Water operations workflow gates assert outcomes."""

from solarline import services_waterops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_borehole_abstraction,
    make_runoff_sample,
    make_wash_water_record,
    make_water_tank_level,
)


def test_verify_wash_water_gate(seeded_engine: Engine) -> None:
    make_wash_water_record(seeded_engine, "r8waterops1bad", litres="6400")
    with assert_refusal("wash_water_over_permit"):
        services_waterops.verify_wash_water(seeded_engine, "r8waterops1bad", "boss")
    make_wash_water_record(seeded_engine, "r8waterops1", washed_on="2027-08-15")
    done = services_waterops.verify_wash_water(seeded_engine, "r8waterops1", "boss")
    assert done["state"] == "verified"


def test_report_abstraction_gate(seeded_engine: Engine) -> None:
    make_borehole_abstraction(seeded_engine, "r8waterops2bad", cubic_metres="140")
    with assert_refusal("abstraction_over_limit"):
        services_waterops.report_abstraction(seeded_engine, "r8waterops2bad", "boss")
    make_borehole_abstraction(seeded_engine, "r8waterops2", meter_ref="BH-1-2")
    done = services_waterops.report_abstraction(seeded_engine, "r8waterops2", "boss")
    assert done["state"] == "reported"


def test_report_runoff_sample_gate(seeded_engine: Engine) -> None:
    make_runoff_sample(seeded_engine, "r8waterops3bad", sediment_mg_l="160")
    seeded_engine.transition("runoff_sample", "r8waterops3bad", "analysed", "boss")
    with assert_refusal("runoff_verdict_mismatch"):
        services_waterops.report_runoff_sample(seeded_engine, "r8waterops3bad", "boss")
    make_runoff_sample(seeded_engine, "r8waterops3", sampled_on="2027-08-15")
    seeded_engine.transition("runoff_sample", "r8waterops3", "analysed", "boss")
    done = services_waterops.report_runoff_sample(seeded_engine, "r8waterops3", "boss")
    assert done["state"] == "reported"


def test_review_tank_level_gate(seeded_engine: Engine) -> None:
    make_water_tank_level(seeded_engine, "r8waterops4bad", level_bp="1200")
    with assert_refusal("tank_level_low"):
        services_waterops.review_tank_level(seeded_engine, "r8waterops4bad", "boss")
    make_water_tank_level(seeded_engine, "r8waterops4", tank_ref="WT-2-2")
    done = services_waterops.review_tank_level(seeded_engine, "r8waterops4", "boss")
    assert done["state"] == "reviewed"
