"""Switchgear operations workflow gates assert outcomes."""

from solarline import services_switchgearops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_breaker_timing_test = _conftest.make_breaker_timing_test
make_busbar_inspection_record = _conftest.make_busbar_inspection_record
make_mechanism_service_visit = _conftest.make_mechanism_service_visit
make_sf6_pressure_check = _conftest.make_sf6_pressure_check
make_switchgear_cleaning_record = _conftest.make_switchgear_cleaning_record


def test_pass_breaker_timing_test_gate(seeded_engine: Engine) -> None:
    make_breaker_timing_test(seeded_engine, "r10switchgearops1bad", open_ms="130")
    with assert_refusal("breaker_too_slow"):
        services_switchgearops.pass_breaker_timing_test(
            seeded_engine, "r10switchgearops1bad", "boss"
        )
    make_breaker_timing_test(seeded_engine, "r10switchgearops1", tested_on="2027-12-06")
    done = services_switchgearops.pass_breaker_timing_test(
        seeded_engine, "r10switchgearops1", "boss"
    )
    assert done["state"] == "passed"


def test_pass_busbar_inspection_record_gate(seeded_engine: Engine) -> None:
    make_busbar_inspection_record(seeded_engine, "r10switchgearops2bad", joints_hot="120")
    with assert_refusal("hot_joints_over"):
        services_switchgearops.pass_busbar_inspection_record(
            seeded_engine, "r10switchgearops2bad", "boss"
        )
    make_busbar_inspection_record(seeded_engine, "r10switchgearops2", inspected_on="2027-12-08")
    done = services_switchgearops.pass_busbar_inspection_record(
        seeded_engine, "r10switchgearops2", "boss"
    )
    assert done["state"] == "passed"


def test_complete_mechanism_service_visit_gate(seeded_engine: Engine) -> None:
    make_mechanism_service_visit(seeded_engine, "r10switchgearops3bad", mechanisms_serviced="5")
    with assert_refusal("mechanism_service_short"):
        services_switchgearops.complete_mechanism_service_visit(
            seeded_engine, "r10switchgearops3bad", "boss"
        )
    make_mechanism_service_visit(seeded_engine, "r10switchgearops3", due_on="2027-12-31")
    done = services_switchgearops.complete_mechanism_service_visit(
        seeded_engine, "r10switchgearops3", "boss"
    )
    assert done["state"] == "completed"


def test_verify_sf6_pressure_check_gate(seeded_engine: Engine) -> None:
    make_sf6_pressure_check(seeded_engine, "r10switchgearops4bad", pressure_mbar="4300")
    with assert_refusal("sf6_pressure_low"):
        services_switchgearops.verify_sf6_pressure_check(
            seeded_engine, "r10switchgearops4bad", "boss"
        )
    make_sf6_pressure_check(seeded_engine, "r10switchgearops4", checked_on="2027-12-10")
    done = services_switchgearops.verify_sf6_pressure_check(
        seeded_engine, "r10switchgearops4", "boss"
    )
    assert done["state"] == "verified"


def test_complete_switchgear_cleaning_record_gate(seeded_engine: Engine) -> None:
    make_switchgear_cleaning_record(seeded_engine, "r10switchgearops5bad", cubicles_cleaned="10")
    with assert_refusal("cubicle_cleaning_short"):
        services_switchgearops.complete_switchgear_cleaning_record(
            seeded_engine, "r10switchgearops5bad", "boss"
        )
    make_switchgear_cleaning_record(seeded_engine, "r10switchgearops5", due_on="2028-01-02")
    done = services_switchgearops.complete_switchgear_cleaning_record(
        seeded_engine, "r10switchgearops5", "boss"
    )
    assert done["state"] == "completed"
