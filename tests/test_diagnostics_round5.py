"""Diagnostics backlog counts community and charging work."""

from solarline import diagnostics
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_backlog_round5_counts(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    makers.seed_live_charging(seeded_engine)
    makers.make_charging_session(seeded_engine)
    backlog = diagnostics.backlog(store, "2027-04-20")
    assert backlog["active_communities"] == 1
    assert backlog["open_member_bills"] == 1
    assert backlog["overdue_member_bills"] == 1
    assert backlog["draft_allocation_periods"] == 0
    assert backlog["faulted_charge_points"] == 0
    assert backlog["open_charging_sessions"] == 1
    assert backlog["expiring_charging_tariffs"] == 0
    later = diagnostics.backlog(store, "2028-01-01")
    assert later["expiring_charging_tariffs"] == 1


def test_diagnose_bundle_round5_records(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    bundle = diagnostics.diagnose(store, build_catalog(), "2027-04-20")
    assert bundle["integrity"]["integrity_ok"] is True
    assert bundle["schema"]["up_to_date"] is True
    assert bundle["records"]["counts"]["energy_community"] == 1
    assert bundle["records"]["counts"]["member_bill"] == 1
    assert bundle["backlog"]["open_member_bills"] == 1
