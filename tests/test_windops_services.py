"""Wind operations workflow gates assert outcomes."""

from solarline import services_windops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_anemometer_check,
    make_clamp_replacement,
    make_storm_securing,
    make_uplift_review,
    make_wind_damage_survey,
)


def test_verify_anemometer_check_gate(seeded_engine: Engine) -> None:
    make_anemometer_check(seeded_engine, "r9windops1bad", reading_error_bp="900")
    with assert_refusal("anemometer_error_over"):
        services_windops.verify_anemometer_check(seeded_engine, "r9windops1bad", "boss")
    make_anemometer_check(seeded_engine, "r9windops1", checked_on="2027-09-27")
    done = services_windops.verify_anemometer_check(seeded_engine, "r9windops1", "boss")
    assert done["state"] == "verified"


def test_accept_uplift_review_gate(seeded_engine: Engine) -> None:
    make_uplift_review(seeded_engine, "r9windops2bad", resistance_bp="7000")
    with assert_refusal("uplift_resistance_short"):
        services_windops.accept_uplift_review(seeded_engine, "r9windops2bad", "boss")
    make_uplift_review(seeded_engine, "r9windops2", reviewed_on="2027-09-28")
    done = services_windops.accept_uplift_review(seeded_engine, "r9windops2", "boss")
    assert done["state"] == "accepted"


def test_verify_storm_securing_gate(seeded_engine: Engine) -> None:
    make_storm_securing(seeded_engine, "r9windops3bad", items_secured="40")
    with assert_refusal("storm_securing_incomplete"):
        services_windops.verify_storm_securing(seeded_engine, "r9windops3bad", "boss")
    make_storm_securing(seeded_engine, "r9windops3", due_on="2027-10-15")
    done = services_windops.verify_storm_securing(seeded_engine, "r9windops3", "boss")
    assert done["state"] == "verified"


def test_review_wind_damage_survey_gate(seeded_engine: Engine) -> None:
    make_wind_damage_survey(seeded_engine, "r9windops4bad", panels_damaged="1500")
    with assert_refusal("wind_damage_over"):
        services_windops.review_wind_damage_survey(seeded_engine, "r9windops4bad", "boss")
    make_wind_damage_survey(seeded_engine, "r9windops4", surveyed_on="2027-09-29")
    done = services_windops.review_wind_damage_survey(seeded_engine, "r9windops4", "boss")
    assert done["state"] == "reviewed"


def test_complete_clamp_replacement_gate(seeded_engine: Engine) -> None:
    make_clamp_replacement(seeded_engine, "r9windops5bad", clamps_replaced="200")
    with assert_refusal("clamp_replacement_short"):
        services_windops.complete_clamp_replacement(seeded_engine, "r9windops5bad", "boss")
    make_clamp_replacement(seeded_engine, "r9windops5", due_on="2027-10-30")
    done = services_windops.complete_clamp_replacement(seeded_engine, "r9windops5", "boss")
    assert done["state"] == "completed"
