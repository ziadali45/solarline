"""Transformer operations workflow gates assert outcomes."""

from solarline import services_transformerops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_oil_analysis_record = _conftest.make_oil_analysis_record
make_cooling_fan_check = _conftest.make_cooling_fan_check
make_tap_changer_service = _conftest.make_tap_changer_service
make_winding_temperature_review = _conftest.make_winding_temperature_review
make_buchholz_relay_test = _conftest.make_buchholz_relay_test


def test_review_oil_analysis_record_gate(seeded_engine: Engine) -> None:
    make_oil_analysis_record(seeded_engine, "r10transformerops1bad", moisture_ppm="41")
    with assert_refusal("oil_moisture_over"):
        services_transformerops.review_oil_analysis_record(
            seeded_engine, "r10transformerops1bad", "boss"
        )
    make_oil_analysis_record(seeded_engine, "r10transformerops1", sampled_on="2027-12-09")
    done = services_transformerops.review_oil_analysis_record(
        seeded_engine, "r10transformerops1", "boss"
    )
    assert done["state"] == "reviewed"


def test_verify_cooling_fan_check_gate(seeded_engine: Engine) -> None:
    make_cooling_fan_check(seeded_engine, "r10transformerops2bad", fans_running="7")
    with assert_refusal("cooling_fans_short"):
        services_transformerops.verify_cooling_fan_check(
            seeded_engine, "r10transformerops2bad", "boss"
        )
    make_cooling_fan_check(seeded_engine, "r10transformerops2", checked_on="2027-12-11")
    done = services_transformerops.verify_cooling_fan_check(
        seeded_engine, "r10transformerops2", "boss"
    )
    assert done["state"] == "verified"


def test_complete_tap_changer_service_gate(seeded_engine: Engine) -> None:
    make_tap_changer_service(seeded_engine, "r10transformerops3bad", operations_done="200")
    with assert_refusal("tap_changer_short"):
        services_transformerops.complete_tap_changer_service(
            seeded_engine, "r10transformerops3bad", "boss"
        )
    make_tap_changer_service(seeded_engine, "r10transformerops3", due_on="2028-01-03")
    done = services_transformerops.complete_tap_changer_service(
        seeded_engine, "r10transformerops3", "boss"
    )
    assert done["state"] == "completed"


def test_accept_winding_temperature_review_gate(seeded_engine: Engine) -> None:
    make_winding_temperature_review(seeded_engine, "r10transformerops4bad", temp_c="128")
    with assert_refusal("winding_temp_over"):
        services_transformerops.accept_winding_temperature_review(
            seeded_engine, "r10transformerops4bad", "boss"
        )
    make_winding_temperature_review(seeded_engine, "r10transformerops4", reviewed_on="2027-12-13")
    done = services_transformerops.accept_winding_temperature_review(
        seeded_engine, "r10transformerops4", "boss"
    )
    assert done["state"] == "accepted"


def test_pass_buchholz_relay_test_gate(seeded_engine: Engine) -> None:
    make_buchholz_relay_test(seeded_engine, "r10transformerops5bad", trips_failed="9")
    with assert_refusal("buchholz_failures_over"):
        services_transformerops.pass_buchholz_relay_test(
            seeded_engine, "r10transformerops5bad", "boss"
        )
    make_buchholz_relay_test(seeded_engine, "r10transformerops5", tested_on="2027-12-15")
    done = services_transformerops.pass_buchholz_relay_test(
        seeded_engine, "r10transformerops5", "boss"
    )
    assert done["state"] == "passed"
