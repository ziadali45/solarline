"""Charging operations workflow gates assert outcomes."""

from solarline import services_evops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_charger_uptime_record,
    make_load_management_event,
    make_roaming_settlement,
    make_session_dispute,
)


def test_review_charger_uptime_gate(seeded_engine: Engine) -> None:
    make_charger_uptime_record(seeded_engine, "r8evops1bad", uptime_bp="9100")
    with assert_refusal("charger_uptime_below_target"):
        services_evops.review_charger_uptime(seeded_engine, "r8evops1bad", "boss")
    make_charger_uptime_record(seeded_engine, "r8evops1", recorded_on="2027-08-15")
    done = services_evops.review_charger_uptime(seeded_engine, "r8evops1", "boss")
    assert done["state"] == "reviewed"


def test_resolve_session_dispute_gate(seeded_engine: Engine) -> None:
    make_session_dispute(seeded_engine, "r8evops2bad", correct_cents="55.00")
    with assert_refusal("dispute_correct_over_charged"):
        services_evops.resolve_session_dispute(seeded_engine, "r8evops2bad", "boss")
    make_session_dispute(seeded_engine, "r8evops2", reason="overstay_fee-2")
    done = services_evops.resolve_session_dispute(seeded_engine, "r8evops2", "boss")
    assert done["state"] == "resolved"


def test_agree_roaming_settlement_gate(seeded_engine: Engine) -> None:
    make_roaming_settlement(seeded_engine, "r8evops3bad", net_cents="13000.00")
    with assert_refusal("roaming_net_over_gross"):
        services_evops.agree_roaming_settlement(seeded_engine, "r8evops3bad", "boss")
    make_roaming_settlement(seeded_engine, "r8evops3", partner="ChargeNet-2")
    done = services_evops.agree_roaming_settlement(seeded_engine, "r8evops3", "boss")
    assert done["state"] == "agreed"


def test_activate_load_management_gate(seeded_engine: Engine) -> None:
    make_load_management_event(seeded_engine, "r8evops4bad", capped_kw="420")
    with assert_refusal("load_cap_over_limit"):
        services_evops.activate_load_management(seeded_engine, "r8evops4bad", "boss")
    make_load_management_event(seeded_engine, "r8evops4", event_on="2027-08-15")
    done = services_evops.activate_load_management(seeded_engine, "r8evops4", "boss")
    assert done["state"] == "active"
