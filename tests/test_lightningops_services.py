"""Lightning operations workflow gates assert outcomes."""

from solarline import services_lightningops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_air_terminal_audit,
    make_lightning_risk_review,
    make_strike_counter_reading,
    make_surge_device_check,
    make_surge_replacement,
)


def test_review_strike_counter_reading_gate(seeded_engine: Engine) -> None:
    make_strike_counter_reading(seeded_engine, "r9lightningops1bad", strikes="9")
    with assert_refusal("strikes_over_limit"):
        services_lightningops.review_strike_counter_reading(
            seeded_engine, "r9lightningops1bad", "boss"
        )
    make_strike_counter_reading(seeded_engine, "r9lightningops1", read_on="2027-09-15")
    done = services_lightningops.review_strike_counter_reading(
        seeded_engine, "r9lightningops1", "boss"
    )
    assert done["state"] == "reviewed"


def test_verify_surge_device_check_gate(seeded_engine: Engine) -> None:
    make_surge_device_check(seeded_engine, "r9lightningops2bad", devices_failed="200")
    with assert_refusal("failed_surge_over"):
        services_lightningops.verify_surge_device_check(seeded_engine, "r9lightningops2bad", "boss")
    make_surge_device_check(seeded_engine, "r9lightningops2", checked_on="2027-09-16")
    done = services_lightningops.verify_surge_device_check(seeded_engine, "r9lightningops2", "boss")
    assert done["state"] == "verified"


def test_pass_air_terminal_audit_gate(seeded_engine: Engine) -> None:
    make_air_terminal_audit(seeded_engine, "r9lightningops3bad", terminals_damaged="50")
    with assert_refusal("damaged_terminals_over"):
        services_lightningops.pass_air_terminal_audit(seeded_engine, "r9lightningops3bad", "boss")
    make_air_terminal_audit(seeded_engine, "r9lightningops3", audited_on="2027-09-17")
    done = services_lightningops.pass_air_terminal_audit(seeded_engine, "r9lightningops3", "boss")
    assert done["state"] == "passed"


def test_complete_surge_replacement_gate(seeded_engine: Engine) -> None:
    make_surge_replacement(seeded_engine, "r9lightningops4bad", devices_replaced="6")
    with assert_refusal("surge_replacement_short"):
        services_lightningops.complete_surge_replacement(
            seeded_engine, "r9lightningops4bad", "boss"
        )
    make_surge_replacement(seeded_engine, "r9lightningops4", due_on="2027-10-20")
    done = services_lightningops.complete_surge_replacement(
        seeded_engine, "r9lightningops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_lightning_risk_review_gate(seeded_engine: Engine) -> None:
    make_lightning_risk_review(seeded_engine, "r9lightningops5bad", risk_bp="1400")
    with assert_refusal("lightning_risk_over"):
        services_lightningops.accept_lightning_risk_review(
            seeded_engine, "r9lightningops5bad", "boss"
        )
    make_lightning_risk_review(seeded_engine, "r9lightningops5", reviewed_on="2027-09-18")
    done = services_lightningops.accept_lightning_risk_review(
        seeded_engine, "r9lightningops5", "boss"
    )
    assert done["state"] == "accepted"
