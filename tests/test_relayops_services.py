"""Relay operations workflow gates assert outcomes."""

from solarline import services_relayops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_relay_injection_test = _conftest.make_relay_injection_test
make_setting_audit_record = _conftest.make_setting_audit_record
make_event_record_review = _conftest.make_event_record_review
make_battery_trip_test = _conftest.make_battery_trip_test
make_relay_firmware_update = _conftest.make_relay_firmware_update


def test_pass_relay_injection_test_gate(seeded_engine: Engine) -> None:
    make_relay_injection_test(seeded_engine, "r10relayops1bad", elements_failed="58")
    with assert_refusal("relay_elements_failed_over"):
        services_relayops.pass_relay_injection_test(seeded_engine, "r10relayops1bad", "boss")
    make_relay_injection_test(seeded_engine, "r10relayops1", tested_on="2027-12-12")
    done = services_relayops.pass_relay_injection_test(seeded_engine, "r10relayops1", "boss")
    assert done["state"] == "passed"


def test_review_setting_audit_record_gate(seeded_engine: Engine) -> None:
    make_setting_audit_record(seeded_engine, "r10relayops2bad", settings_wrong="170")
    with assert_refusal("wrong_settings_over"):
        services_relayops.review_setting_audit_record(seeded_engine, "r10relayops2bad", "boss")
    make_setting_audit_record(seeded_engine, "r10relayops2", audited_on="2027-12-14")
    done = services_relayops.review_setting_audit_record(seeded_engine, "r10relayops2", "boss")
    assert done["state"] == "reviewed"


def test_accept_event_record_review_gate(seeded_engine: Engine) -> None:
    make_event_record_review(seeded_engine, "r10relayops3bad", events_reviewed="7")
    with assert_refusal("event_review_short"):
        services_relayops.accept_event_record_review(seeded_engine, "r10relayops3bad", "boss")
    make_event_record_review(seeded_engine, "r10relayops3", reviewed_on="2027-12-16")
    done = services_relayops.accept_event_record_review(seeded_engine, "r10relayops3", "boss")
    assert done["state"] == "accepted"


def test_pass_battery_trip_test_gate(seeded_engine: Engine) -> None:
    make_battery_trip_test(seeded_engine, "r10relayops4bad", voltage_mv="94000")
    with assert_refusal("trip_voltage_low"):
        services_relayops.pass_battery_trip_test(seeded_engine, "r10relayops4bad", "boss")
    make_battery_trip_test(seeded_engine, "r10relayops4", tested_on="2027-12-18")
    done = services_relayops.pass_battery_trip_test(seeded_engine, "r10relayops4", "boss")
    assert done["state"] == "passed"


def test_complete_relay_firmware_update_gate(seeded_engine: Engine) -> None:
    make_relay_firmware_update(seeded_engine, "r10relayops5bad", relays_updated="9")
    with assert_refusal("relay_update_short"):
        services_relayops.complete_relay_firmware_update(seeded_engine, "r10relayops5bad", "boss")
    make_relay_firmware_update(seeded_engine, "r10relayops5", due_on="2028-01-04")
    done = services_relayops.complete_relay_firmware_update(seeded_engine, "r10relayops5", "boss")
    assert done["state"] == "completed"
