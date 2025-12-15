"""Charging operations book, checks and CLI assert outcomes."""

from solarline import reports, services_evops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_charger_uptime_record,
    make_load_management_event,
    make_roaming_settlement,
    make_session_dispute,
)


def _seed_evops(engine: Engine) -> None:
    make_charger_uptime_record(engine, "r8evops1")
    services_evops.review_charger_uptime(engine, "r8evops1", "boss")
    make_session_dispute(engine, "r8evops2")
    services_evops.resolve_session_dispute(engine, "r8evops2", "boss")
    make_roaming_settlement(engine, "r8evops3")
    services_evops.agree_roaming_settlement(engine, "r8evops3", "boss")
    make_load_management_event(engine, "r8evops4")
    services_evops.activate_load_management(engine, "r8evops4", "boss")


def test_evops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_evops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "evops", "2027-12-31")
    assert book["charger_uptime_bp"] == 9850
    assert book["dispute_refund_cents"] == 450
    assert book["roaming_net_cents"] == 1091200
    assert book["load_events_active"] == 1


def test_evops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_evops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_uptime_below",
            "resolved_dispute_over",
            "agreed_roaming_net_over",
            "active_load_cap_over",
        ),
    )
    store.execute("UPDATE charger_uptime_record SET uptime_bp = 9100 WHERE id = 'r8evops1'")
    assert "reviewed_uptime_below" in failing_checks(store)


def test_evops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_charger_uptime_record, "r8evops1", "charger_uptime_record")
    assert_duplicate(seeded_engine, make_session_dispute, "r8evops2", "session_dispute")
    assert_duplicate(seeded_engine, make_roaming_settlement, "r8evops3", "roaming_settlement")
    assert_duplicate(seeded_engine, make_load_management_event, "r8evops4", "load_management_event")


def test_evops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "evops",
        ("charger_uptime_record", "session_dispute", "roaming_settlement", "load_management_event"),
        ("charger_uptime_bp", "dispute_refund_cents", "roaming_net_cents", "load_events_active"),
    )
