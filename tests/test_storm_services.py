"""Weather resilience workflow gates assert outcomes."""

import pytest

from solarline import errors, services_storm
from solarline.engine import Engine
from tests.conftest import (
    make_hail_resistance_record,
    make_snow_load_assessment,
    make_storm_damage_inspection,
    make_wind_uplift_test,
)


def test_issue_snow_assessment_gate(seeded_engine: Engine) -> None:
    make_snow_load_assessment(seeded_engine, "r8storm1bad", design_snow_kg_m2="100")
    with pytest.raises(errors.RefusalError) as caught:
        services_storm.issue_snow_assessment(seeded_engine, "r8storm1bad", "boss")
    assert caught.value.code == "snow_over_rating"
    make_snow_load_assessment(seeded_engine, "r8storm1", assessed_on="2027-08-15")
    done = services_storm.issue_snow_assessment(seeded_engine, "r8storm1", "boss")
    assert done["state"] == "issued"


def test_pass_wind_uplift_gate(seeded_engine: Engine) -> None:
    make_wind_uplift_test(seeded_engine, "r8storm2bad", clamp_failures="1")
    seeded_engine.transition("wind_uplift_test", "r8storm2bad", "performed", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_storm.pass_wind_uplift(seeded_engine, "r8storm2bad", "boss")
    assert caught.value.code == "wind_uplift_failed"
    make_wind_uplift_test(seeded_engine, "r8storm2", tested_on="2027-08-15")
    seeded_engine.transition("wind_uplift_test", "r8storm2", "performed", "boss")
    done = services_storm.pass_wind_uplift(seeded_engine, "r8storm2", "boss")
    assert done["state"] == "passed"


def test_verify_hail_resistance_gate(seeded_engine: Engine) -> None:
    make_hail_resistance_record(seeded_engine, "r8storm3bad", cracked_cells="4")
    with pytest.raises(errors.RefusalError) as caught:
        services_storm.verify_hail_resistance(seeded_engine, "r8storm3bad", "boss")
    assert caught.value.code == "hail_resistance_failed"
    make_hail_resistance_record(seeded_engine, "r8storm3", module_ref="MOD-HAIL-2")
    done = services_storm.verify_hail_resistance(seeded_engine, "r8storm3", "boss")
    assert done["state"] == "verified"


def test_clear_storm_damage_gate(seeded_engine: Engine) -> None:
    make_storm_damage_inspection(seeded_engine, "r8storm4bad", isolated_strings="0")
    seeded_engine.transition("storm_damage_inspection", "r8storm4bad", "inspected", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_storm.clear_storm_damage(seeded_engine, "r8storm4bad", "boss")
    assert caught.value.code == "storm_damage_not_isolated"
    make_storm_damage_inspection(seeded_engine, "r8storm4", storm_on="2027-08-15")
    seeded_engine.transition("storm_damage_inspection", "r8storm4", "inspected", "boss")
    done = services_storm.clear_storm_damage(seeded_engine, "r8storm4", "boss")
    assert done["state"] == "cleared"
