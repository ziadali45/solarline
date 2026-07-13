"""Generator operations workflow gates assert outcomes."""

from solarline import services_generatorops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_generator_start_test = _conftest.make_generator_start_test
make_fuel_quality_check = _conftest.make_fuel_quality_check
make_load_bank_run_record = _conftest.make_load_bank_run_record
make_fuel_tank_inspection = _conftest.make_fuel_tank_inspection
make_generator_service_visit = _conftest.make_generator_service_visit


def test_pass_generator_start_test_gate(seeded_engine: Engine) -> None:
    make_generator_start_test(seeded_engine, "r10generatorops1bad", starts_passed="2")
    with assert_refusal("generator_starts_failed"):
        services_generatorops.pass_generator_start_test(
            seeded_engine, "r10generatorops1bad", "boss"
        )
    make_generator_start_test(seeded_engine, "r10generatorops1", tested_on="2027-12-31")
    done = services_generatorops.pass_generator_start_test(
        seeded_engine, "r10generatorops1", "boss"
    )
    assert done["state"] == "passed"


def test_verify_fuel_quality_check_gate(seeded_engine: Engine) -> None:
    make_fuel_quality_check(seeded_engine, "r10generatorops2bad", water_ppm="340")
    with assert_refusal("fuel_water_over"):
        services_generatorops.verify_fuel_quality_check(
            seeded_engine, "r10generatorops2bad", "boss"
        )
    make_fuel_quality_check(seeded_engine, "r10generatorops2", checked_on="2028-01-02")
    done = services_generatorops.verify_fuel_quality_check(
        seeded_engine, "r10generatorops2", "boss"
    )
    assert done["state"] == "verified"


def test_complete_load_bank_run_record_gate(seeded_engine: Engine) -> None:
    make_load_bank_run_record(seeded_engine, "r10generatorops3bad", load_kw="260")
    with assert_refusal("load_bank_over_rated"):
        services_generatorops.complete_load_bank_run_record(
            seeded_engine, "r10generatorops3bad", "boss"
        )
    make_load_bank_run_record(seeded_engine, "r10generatorops3", due_on="2028-01-18")
    done = services_generatorops.complete_load_bank_run_record(
        seeded_engine, "r10generatorops3", "boss"
    )
    assert done["state"] == "completed"


def test_pass_fuel_tank_inspection_gate(seeded_engine: Engine) -> None:
    make_fuel_tank_inspection(seeded_engine, "r10generatorops4bad", litres_stored="6100")
    with assert_refusal("fuel_over_capacity"):
        services_generatorops.pass_fuel_tank_inspection(
            seeded_engine, "r10generatorops4bad", "boss"
        )
    make_fuel_tank_inspection(seeded_engine, "r10generatorops4", inspected_on="2028-01-04")
    done = services_generatorops.pass_fuel_tank_inspection(
        seeded_engine, "r10generatorops4", "boss"
    )
    assert done["state"] == "passed"


def test_complete_generator_service_visit_gate(seeded_engine: Engine) -> None:
    make_generator_service_visit(seeded_engine, "r10generatorops5bad", items_serviced="7")
    with assert_refusal("generator_service_short"):
        services_generatorops.complete_generator_service_visit(
            seeded_engine, "r10generatorops5bad", "boss"
        )
    make_generator_service_visit(seeded_engine, "r10generatorops5", due_on="2028-01-19")
    done = services_generatorops.complete_generator_service_visit(
        seeded_engine, "r10generatorops5", "boss"
    )
    assert done["state"] == "completed"
