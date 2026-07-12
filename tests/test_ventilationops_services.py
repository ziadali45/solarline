"""Ventilation operations workflow gates assert outcomes."""

from solarline import services_ventilationops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_room_airflow_check = _conftest.make_room_airflow_check
make_filter_change_record = _conftest.make_filter_change_record
make_room_temperature_review = _conftest.make_room_temperature_review
make_louvre_inspection_record = _conftest.make_louvre_inspection_record
make_humidity_control_check = _conftest.make_humidity_control_check


def test_verify_room_airflow_check_gate(seeded_engine: Engine) -> None:
    make_room_airflow_check(seeded_engine, "r10ventilationops1bad", airflow_m3h="2600")
    with assert_refusal("room_airflow_low"):
        services_ventilationops.verify_room_airflow_check(
            seeded_engine, "r10ventilationops1bad", "boss"
        )
    make_room_airflow_check(seeded_engine, "r10ventilationops1", checked_on="2027-12-30")
    done = services_ventilationops.verify_room_airflow_check(
        seeded_engine, "r10ventilationops1", "boss"
    )
    assert done["state"] == "verified"


def test_complete_filter_change_record_gate(seeded_engine: Engine) -> None:
    make_filter_change_record(seeded_engine, "r10ventilationops2bad", filters_changed="9")
    with assert_refusal("filter_change_short"):
        services_ventilationops.complete_filter_change_record(
            seeded_engine, "r10ventilationops2bad", "boss"
        )
    make_filter_change_record(seeded_engine, "r10ventilationops2", due_on="2028-01-17")
    done = services_ventilationops.complete_filter_change_record(
        seeded_engine, "r10ventilationops2", "boss"
    )
    assert done["state"] == "completed"


def test_accept_room_temperature_review_gate(seeded_engine: Engine) -> None:
    make_room_temperature_review(seeded_engine, "r10ventilationops3bad", temp_c="49")
    with assert_refusal("room_temp_over"):
        services_ventilationops.accept_room_temperature_review(
            seeded_engine, "r10ventilationops3bad", "boss"
        )
    make_room_temperature_review(seeded_engine, "r10ventilationops3", reviewed_on="2028-01-01")
    done = services_ventilationops.accept_room_temperature_review(
        seeded_engine, "r10ventilationops3", "boss"
    )
    assert done["state"] == "accepted"


def test_pass_louvre_inspection_record_gate(seeded_engine: Engine) -> None:
    make_louvre_inspection_record(seeded_engine, "r10ventilationops4bad", louvres_blocked="55")
    with assert_refusal("blocked_louvres_over"):
        services_ventilationops.pass_louvre_inspection_record(
            seeded_engine, "r10ventilationops4bad", "boss"
        )
    make_louvre_inspection_record(seeded_engine, "r10ventilationops4", inspected_on="2028-01-03")
    done = services_ventilationops.pass_louvre_inspection_record(
        seeded_engine, "r10ventilationops4", "boss"
    )
    assert done["state"] == "passed"


def test_verify_humidity_control_check_gate(seeded_engine: Engine) -> None:
    make_humidity_control_check(seeded_engine, "r10ventilationops5bad", humidity_bp="8600")
    with assert_refusal("humidity_over_limit"):
        services_ventilationops.verify_humidity_control_check(
            seeded_engine, "r10ventilationops5bad", "boss"
        )
    make_humidity_control_check(seeded_engine, "r10ventilationops5", checked_on="2028-01-05")
    done = services_ventilationops.verify_humidity_control_check(
        seeded_engine, "r10ventilationops5", "boss"
    )
    assert done["state"] == "verified"
