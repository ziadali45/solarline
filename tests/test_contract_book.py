"""Contract book aggregates over active contracts and open credits."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import RunCli, bootstrap_cli, create
from tests.test_contracts import make_contract


def test_contract_book_totals(seeded_engine: Engine, store: Store) -> None:
    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    create(
        seeded_engine,
        "sla_credit",
        "sla1",
        contract_id="sc1",
        period_start="2027-03-01",
        period_end="2027-03-31",
        measured_availability_bp="9750",
        target_availability_bp="9900",
        credit_cents="60.00",
        reason="Outage",
    )
    book = reports.contract_book(store, "2028-03-01")
    assert book["open_sla_credits"] == 1
    assert book["open_sla_credit_cents"] == 6000
    tiers = book["active_by_tier"]
    assert isinstance(tiers, list) and tiers[0]["annual_fee_cents"] == 240000
    expiring = book["expiring_contracts"]
    assert isinstance(expiring, list) and expiring[0]["id"] == "sc1"


def test_contract_book_empty_and_bad_date(seeded_engine: Engine, store: Store) -> None:
    book = reports.contract_book(store, "2027-01-01")
    assert book["active_by_tier"] == []
    assert book["open_sla_credit_cents"] == 0
    try:
        reports.contract_book(store, "2027-13-01")
    except Exception as error:  # typed refusal, code pinned below
        assert getattr(error, "code", "") == "bad_date"
    else:  # pragma: no cover
        raise AssertionError("bad date accepted")


def test_contract_report_cli(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, out, _ = run_cli("report", "contracts", "--as-of", "2027-04-01")
    assert code == 0
    assert "open_sla_credits=0" in out
