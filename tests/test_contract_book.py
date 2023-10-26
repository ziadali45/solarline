"""Contract book aggregates over active contracts and open credits."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import RunCli, bootstrap_cli, make_sla_credit
from tests.test_contracts import make_contract


def test_contract_book_totals(seeded_engine: Engine, store: Store) -> None:
    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    make_sla_credit(seeded_engine, "sla1")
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
