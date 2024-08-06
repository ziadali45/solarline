"""Each round-five check names planted external drift."""

from solarline import checks, services_charging
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _names(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-04-20")
    return {row["check"] for row in result["checks"] if row["status"] == "fail"}


def test_allocation_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    assert _names(store) == set()
    store.execute(
        "UPDATE allocation_period SET allocated_wh = generated_wh + 1 WHERE id = ?",
        ("alloc1",),
    )
    assert "allocation_exceeds_generation" in _names(store)
    store.execute(
        "UPDATE allocation_period SET period_end = '2027-02-01' WHERE id = ?",
        ("alloc1",),
    )
    assert "allocation_period_inverted" in _names(store)


def test_member_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    store.execute(
        "UPDATE community_member SET allocation_bp = 10001 WHERE id = ?",
        ("member1",),
    )
    assert "member_allocation_oversubscribed" in _names(store)
    store.execute(
        "UPDATE member_bill SET due_on = '2027-04-01' WHERE id = ?",
        ("alloc1-member1",),
    )
    assert "member_bill_due_before_issue" in _names(store)
    store.execute(
        "UPDATE member_bill SET state = 'paid', paid_on = NULL WHERE id = ?",
        ("alloc1-member1",),
    )
    assert "paid_member_bill_without_day" in _names(store)


def test_charging_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    makers.make_roaming_partner(seeded_engine)
    makers.make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    makers.make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    makers.make_charging_session(seeded_engine)
    services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    services_charging.bill_session(seeded_engine, "sess1", "boss")
    assert _names(store) == set()
    store.execute("UPDATE charge_point SET rated_w = 0 WHERE id = ?", ("cp1",))
    assert "active_charge_point_unrated" in _names(store)
    store.execute(
        "UPDATE charging_tariff SET valid_until = '2026-12-31' WHERE id = ?",
        ("ctariff1",),
    )
    assert "charging_tariff_period_inverted" in _names(store)
    store.execute("UPDATE charging_session SET energy_wh = 0 WHERE id = ?", ("sess1",))
    assert "billed_session_without_energy" in _names(store)
