"""Drainage operations workflow gates assert outcomes."""

from solarline import services_drainageops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_drainage_inspection_record = _conftest.make_drainage_inspection_record
make_abstraction_meter_reading = _conftest.make_abstraction_meter_reading
make_flood_defence_check = _conftest.make_flood_defence_check
make_silt_trap_service = _conftest.make_silt_trap_service
make_water_sampling_round = _conftest.make_water_sampling_round


def test_verify_drainage_inspection_record_gate(seeded_engine: Engine) -> None:
    make_drainage_inspection_record(seeded_engine, "r10drainageops1bad", drains_blocked="120")
    with assert_refusal("blocked_drains_over"):
        services_drainageops.verify_drainage_inspection_record(
            seeded_engine, "r10drainageops1bad", "boss"
        )
    make_drainage_inspection_record(seeded_engine, "r10drainageops1", inspected_on="2028-01-11")
    done = services_drainageops.verify_drainage_inspection_record(
        seeded_engine, "r10drainageops1", "boss"
    )
    assert done["state"] == "verified"


def test_review_abstraction_meter_reading_gate(seeded_engine: Engine) -> None:
    make_abstraction_meter_reading(seeded_engine, "r10drainageops2bad", kilolitres_used="780")
    with assert_refusal("abstraction_over_licence"):
        services_drainageops.review_abstraction_meter_reading(
            seeded_engine, "r10drainageops2bad", "boss"
        )
    make_abstraction_meter_reading(seeded_engine, "r10drainageops2", read_on="2028-01-12")
    done = services_drainageops.review_abstraction_meter_reading(
        seeded_engine, "r10drainageops2", "boss"
    )
    assert done["state"] == "reviewed"


def test_pass_flood_defence_check_gate(seeded_engine: Engine) -> None:
    make_flood_defence_check(seeded_engine, "r10drainageops3bad", defences_failed="36")
    with assert_refusal("flood_defences_over"):
        services_drainageops.pass_flood_defence_check(seeded_engine, "r10drainageops3bad", "boss")
    make_flood_defence_check(seeded_engine, "r10drainageops3", checked_on="2028-01-13")
    done = services_drainageops.pass_flood_defence_check(seeded_engine, "r10drainageops3", "boss")
    assert done["state"] == "passed"


def test_complete_silt_trap_service_gate(seeded_engine: Engine) -> None:
    make_silt_trap_service(seeded_engine, "r10drainageops4bad", traps_serviced="6")
    with assert_refusal("silt_trap_short"):
        services_drainageops.complete_silt_trap_service(seeded_engine, "r10drainageops4bad", "boss")
    make_silt_trap_service(seeded_engine, "r10drainageops4", due_on="2028-01-31")
    done = services_drainageops.complete_silt_trap_service(seeded_engine, "r10drainageops4", "boss")
    assert done["state"] == "completed"


def test_complete_water_sampling_round_gate(seeded_engine: Engine) -> None:
    make_water_sampling_round(seeded_engine, "r10drainageops5bad", samples_taken="12")
    with assert_refusal("water_sample_short"):
        services_drainageops.complete_water_sampling_round(
            seeded_engine, "r10drainageops5bad", "boss"
        )
    make_water_sampling_round(seeded_engine, "r10drainageops5", due_on="2028-02-07")
    done = services_drainageops.complete_water_sampling_round(
        seeded_engine, "r10drainageops5", "boss"
    )
    assert done["state"] == "completed"
