"""Reporting books over seeded operational data."""

from collections.abc import Callable

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import as_json, make_project, make_quote, seed_site

RunCli = Callable[..., tuple[int, str, str]]


def seeded(engine: Engine) -> None:
    seed_site(engine)
    make_quote(engine)
    engine.transition("quote", "q1", "sent", "boss")
    engine.transition("quote", "q1", "accepted", "boss")
    make_project(engine)


def test_pipeline_and_conversion(engine: Engine, store: Store) -> None:
    seeded(engine)
    book = reports.pipeline(store, engine.catalog)
    assert book["customer"] == {"prospect": 1}
    assert book["quote"] == {"accepted": 1}
    conversion = reports.quote_conversion(store)
    assert conversion["conversion_bp"] == 10000


def test_conversion_unknown_without_decisions(engine: Engine, store: Store) -> None:
    seed_site(engine)
    assert reports.quote_conversion(store)["conversion_bp"] is None


def test_capacity_and_performance(engine: Engine, store: Store) -> None:
    seeded(engine)
    capacity = reports.capacity_book(store)
    assert capacity["accepted_quote_w"] == 10000
    assert capacity["project_w"] == 10000
    performance = reports.performance_book(store)
    sites = performance["sites"]
    assert isinstance(sites, list)
    assert sites[0]["performance_ratio_bp"] is None


def test_diary_collects_due_items(engine: Engine, store: Store) -> None:
    seeded(engine)
    engine.create(
        "task",
        "t1",
        {"title": "Chase", "due_on": "2027-01-10", "priority": "high"},
        "boss",
    )
    book = reports.diary(store, "2027-01-15")
    items = book["items"]
    assert isinstance(items, list)
    assert any(item["entity"] == "task" and item["id"] == "t1" for item in items)


def test_search_literal_and_wildcard_safe(engine: Engine, store: Store) -> None:
    seeded(engine)
    hits = reports.search(store, engine.catalog, "Acme")["hits"]
    assert isinstance(hits, list)
    assert any(hit["entity"] == "customer" for hit in hits)
    wild = reports.search(store, engine.catalog, "%")["hits"]
    assert wild == []


def test_report_cli_json(run_cli: RunCli) -> None:
    assert run_cli("init")[0] == 0
    run_cli(
        "staff",
        "create",
        "boss",
        "--full-name",
        "Boss",
        "--role",
        "admin",
        "--email",
        "boss@example.com",
    )
    code, out, _ = run_cli("--json", "report", "pipeline")
    assert code == 0
    book = as_json(out)
    assert isinstance(book, dict)
    assert book["staff"] == {"active": 1}
    code, _, err = run_cli("report", "diary", "--as-of", "not-a-date")
    assert code == 2
    assert "bad_date" in err
