"""Hail operations workflow gates assert outcomes."""

from solarline import services_hailops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_cracked_module_swap,
    make_glass_integrity_check,
    make_hail_assessment,
    make_hail_protection_review,
    make_hail_sensor_check,
)


def test_review_hail_assessment_gate(seeded_engine: Engine) -> None:
    make_hail_assessment(seeded_engine, "r9hailops1bad", modules_cracked="1100")
    with assert_refusal("cracked_modules_over"):
        services_hailops.review_hail_assessment(seeded_engine, "r9hailops1bad", "boss")
    make_hail_assessment(seeded_engine, "r9hailops1", assessed_on="2027-10-01")
    done = services_hailops.review_hail_assessment(seeded_engine, "r9hailops1", "boss")
    assert done["state"] == "reviewed"


def test_verify_glass_integrity_check_gate(seeded_engine: Engine) -> None:
    make_glass_integrity_check(seeded_engine, "r9hailops2bad", panels_failed="300")
    with assert_refusal("failed_glass_over"):
        services_hailops.verify_glass_integrity_check(seeded_engine, "r9hailops2bad", "boss")
    make_glass_integrity_check(seeded_engine, "r9hailops2", checked_on="2027-10-02")
    done = services_hailops.verify_glass_integrity_check(seeded_engine, "r9hailops2", "boss")
    assert done["state"] == "verified"


def test_accept_hail_protection_review_gate(seeded_engine: Engine) -> None:
    make_hail_protection_review(seeded_engine, "r9hailops3bad", cover_bp="6000")
    with assert_refusal("hail_cover_short"):
        services_hailops.accept_hail_protection_review(seeded_engine, "r9hailops3bad", "boss")
    make_hail_protection_review(seeded_engine, "r9hailops3", reviewed_on="2027-10-03")
    done = services_hailops.accept_hail_protection_review(seeded_engine, "r9hailops3", "boss")
    assert done["state"] == "accepted"


def test_complete_cracked_module_swap_gate(seeded_engine: Engine) -> None:
    make_cracked_module_swap(seeded_engine, "r9hailops4bad", modules_swapped="18")
    with assert_refusal("module_swap_short"):
        services_hailops.complete_cracked_module_swap(seeded_engine, "r9hailops4bad", "boss")
    make_cracked_module_swap(seeded_engine, "r9hailops4", due_on="2027-11-05")
    done = services_hailops.complete_cracked_module_swap(seeded_engine, "r9hailops4", "boss")
    assert done["state"] == "completed"


def test_verify_hail_sensor_check_gate(seeded_engine: Engine) -> None:
    make_hail_sensor_check(seeded_engine, "r9hailops5bad", hail_sensors_faulty="12")
    with assert_refusal("hail_hail_sensors_faulty_over"):
        services_hailops.verify_hail_sensor_check(seeded_engine, "r9hailops5bad", "boss")
    make_hail_sensor_check(seeded_engine, "r9hailops5", checked_on="2027-10-04")
    done = services_hailops.verify_hail_sensor_check(seeded_engine, "r9hailops5", "boss")
    assert done["state"] == "verified"
