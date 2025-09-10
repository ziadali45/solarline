"""Weather resilience workflow gates assert outcomes."""

from solarline import services_storm
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_hail_resistance_record,
    make_snow_load_assessment,
    make_storm_damage_inspection,
    make_wind_uplift_test,
)


def test_issue_snow_assessment_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_snow_load_assessment,
        services_storm.issue_snow_assessment,
        "snow_load_assessment",
        "r8storm1bad",
        "r8storm1",
        "snow_over_rating",
        "issued",
        path=(),
        bad={"design_snow_kg_m2": "100"},
        good={"assessed_on": "2027-08-15"},
    )


def test_pass_wind_uplift_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_wind_uplift_test,
        services_storm.pass_wind_uplift,
        "wind_uplift_test",
        "r8storm2bad",
        "r8storm2",
        "wind_uplift_failed",
        "passed",
        path=("performed",),
        bad={"clamp_failures": "1"},
        good={"tested_on": "2027-08-15"},
    )


def test_verify_hail_resistance_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_hail_resistance_record,
        services_storm.verify_hail_resistance,
        "hail_resistance_record",
        "r8storm3bad",
        "r8storm3",
        "hail_resistance_failed",
        "verified",
        path=(),
        bad={"cracked_cells": "4"},
        good={"module_ref": "MOD-HAIL-2"},
    )


def test_clear_storm_damage_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_storm_damage_inspection,
        services_storm.clear_storm_damage,
        "storm_damage_inspection",
        "r8storm4bad",
        "r8storm4",
        "storm_damage_not_isolated",
        "cleared",
        path=("inspected",),
        bad={"isolated_strings": "0"},
        good={"storm_on": "2027-08-15"},
    )
