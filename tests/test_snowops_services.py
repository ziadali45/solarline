"""Snow operations workflow gates assert outcomes."""

from solarline import services_snowops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_snow_load_review_record = _conftest.make_snow_load_review_record
make_snow_clearing_round = _conftest.make_snow_clearing_round
make_ice_dam_inspection = _conftest.make_ice_dam_inspection
make_meltwater_drainage_check = _conftest.make_meltwater_drainage_check
make_winter_yield_review = _conftest.make_winter_yield_review


def test_accept_snow_load_review_record_gate(seeded_engine: Engine) -> None:
    make_snow_load_review_record(seeded_engine, "r10snowops1bad", load_kg_m2="88")
    with assert_refusal("snow_load_over_limit"):
        services_snowops.accept_snow_load_review_record(seeded_engine, "r10snowops1bad", "boss")
    make_snow_load_review_record(seeded_engine, "r10snowops1", assessed_on="2027-11-15")
    done = services_snowops.accept_snow_load_review_record(seeded_engine, "r10snowops1", "boss")
    assert done["state"] == "accepted"


def test_complete_snow_clearing_round_gate(seeded_engine: Engine) -> None:
    make_snow_clearing_round(seeded_engine, "r10snowops2bad", rows_cleared="20")
    with assert_refusal("snow_clearing_short"):
        services_snowops.complete_snow_clearing_round(seeded_engine, "r10snowops2bad", "boss")
    make_snow_clearing_round(seeded_engine, "r10snowops2", due_on="2027-12-20")
    done = services_snowops.complete_snow_clearing_round(seeded_engine, "r10snowops2", "boss")
    assert done["state"] == "completed"


def test_pass_ice_dam_inspection_gate(seeded_engine: Engine) -> None:
    make_ice_dam_inspection(seeded_engine, "r10snowops3bad", dams_found="7")
    with assert_refusal("ice_dams_over"):
        services_snowops.pass_ice_dam_inspection(seeded_engine, "r10snowops3bad", "boss")
    make_ice_dam_inspection(seeded_engine, "r10snowops3", inspected_on="2027-11-17")
    done = services_snowops.pass_ice_dam_inspection(seeded_engine, "r10snowops3", "boss")
    assert done["state"] == "passed"


def test_verify_meltwater_drainage_check_gate(seeded_engine: Engine) -> None:
    make_meltwater_drainage_check(seeded_engine, "r10snowops4bad", channels_clear="9")
    with assert_refusal("meltwater_channels_blocked"):
        services_snowops.verify_meltwater_drainage_check(seeded_engine, "r10snowops4bad", "boss")
    make_meltwater_drainage_check(seeded_engine, "r10snowops4", checked_on="2027-11-19")
    done = services_snowops.verify_meltwater_drainage_check(seeded_engine, "r10snowops4", "boss")
    assert done["state"] == "verified"


def test_accept_winter_yield_review_gate(seeded_engine: Engine) -> None:
    make_winter_yield_review(seeded_engine, "r10snowops5bad", yield_bp="5200")
    with assert_refusal("winter_yield_below_floor"):
        services_snowops.accept_winter_yield_review(seeded_engine, "r10snowops5bad", "boss")
    make_winter_yield_review(seeded_engine, "r10snowops5", reviewed_on="2027-11-21")
    done = services_snowops.accept_winter_yield_review(seeded_engine, "r10snowops5", "boss")
    assert done["state"] == "accepted"
