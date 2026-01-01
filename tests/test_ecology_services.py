"""Ecology enhancements workflow gates assert outcomes."""

from solarline import services_ecology
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_bat_box,
    make_hedgerow_planting,
    make_pond_creation,
    make_wildflower_strip,
)


def test_establish_hedgerow_gate(seeded_engine: Engine) -> None:
    make_hedgerow_planting(seeded_engine, "r8ecology1bad", survival_bp="4000")
    seeded_engine.transition("hedgerow_planting", "r8ecology1bad", "planted", "boss")
    with assert_refusal("hedgerow_survival_low"):
        services_ecology.establish_hedgerow(seeded_engine, "r8ecology1bad", "boss")
    make_hedgerow_planting(seeded_engine, "r8ecology1", planted_on="2027-08-15")
    seeded_engine.transition("hedgerow_planting", "r8ecology1", "planted", "boss")
    done = services_ecology.establish_hedgerow(seeded_engine, "r8ecology1", "boss")
    assert done["state"] == "established"


def test_fill_pond_gate(seeded_engine: Engine) -> None:
    make_pond_creation(seeded_engine, "r8ecology2bad", depth_mm="200")
    seeded_engine.transition("pond_creation", "r8ecology2bad", "dug", "boss")
    with assert_refusal("pond_too_shallow"):
        services_ecology.fill_pond(seeded_engine, "r8ecology2bad", "boss")
    make_pond_creation(seeded_engine, "r8ecology2", dug_on="2027-08-15")
    seeded_engine.transition("pond_creation", "r8ecology2", "dug", "boss")
    done = services_ecology.fill_pond(seeded_engine, "r8ecology2", "boss")
    assert done["state"] == "filled"


def test_inspect_bat_box_gate(seeded_engine: Engine) -> None:
    make_bat_box(seeded_engine, "r8ecology3bad", height_m_x10="10")
    with assert_refusal("bat_box_low"):
        services_ecology.inspect_bat_box(seeded_engine, "r8ecology3bad", "boss")
    make_bat_box(seeded_engine, "r8ecology3", box_ref="BAT-01-2")
    done = services_ecology.inspect_bat_box(seeded_engine, "r8ecology3", "boss")
    assert done["state"] == "inspected"


def test_confirm_wildflower_gate(seeded_engine: Engine) -> None:
    make_wildflower_strip(seeded_engine, "r8ecology4bad", species_count="4")
    seeded_engine.transition("wildflower_strip", "r8ecology4bad", "germinated", "boss")
    with assert_refusal("wildflower_species_low"):
        services_ecology.confirm_wildflower(seeded_engine, "r8ecology4bad", "boss")
    make_wildflower_strip(seeded_engine, "r8ecology4", sown_on="2027-08-15")
    seeded_engine.transition("wildflower_strip", "r8ecology4", "germinated", "boss")
    done = services_ecology.confirm_wildflower(seeded_engine, "r8ecology4", "boss")
    assert done["state"] == "flowering"
