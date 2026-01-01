"""Commercial operations book, checks and CLI assert outcomes."""

from solarline import reports, services_commercialops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_framework_agreement,
    make_price_review,
    make_rebate_claim,
    make_tender_bid,
)


def _seed_commercialops(engine: Engine) -> None:
    make_tender_bid(engine, "r8commercialops1")
    services_commercialops.submit_tender_bid(engine, "r8commercialops1", "boss")
    make_framework_agreement(engine, "r8commercialops2")
    services_commercialops.activate_framework(engine, "r8commercialops2", "boss")
    make_rebate_claim(engine, "r8commercialops3")
    services_commercialops.submit_rebate_claim(engine, "r8commercialops3", "boss")
    make_price_review(engine, "r8commercialops4")
    services_commercialops.agree_price_review(engine, "r8commercialops4", "boss")


def test_commercialops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_commercialops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "commercialops", "2027-12-31")
    assert book["tender_bid_cents"] == 84000000
    assert book["framework_headroom_cents"] == 180000000
    assert book["rebate_claimed_cents"] == 4200000
    assert book["price_reviews_agreed"] == 1


def test_commercialops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_commercialops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "submitted_bid_below_floor",
            "active_framework_over_ceiling",
            "submitted_rebate_over",
            "agreed_price_over_cap",
        ),
    )
    store.execute("UPDATE tender_bid SET bid_cents = 70000000 WHERE id = 'r8commercialops1'")
    assert "submitted_bid_below_floor" in failing_checks(store)


def test_commercialops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_tender_bid, "r8commercialops1", "tender_bid")
    assert_duplicate(
        seeded_engine, make_framework_agreement, "r8commercialops2", "framework_agreement"
    )
    assert_duplicate(seeded_engine, make_rebate_claim, "r8commercialops3", "rebate_claim")
    assert_duplicate(seeded_engine, make_price_review, "r8commercialops4", "price_review")


def test_commercialops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "commercialops",
        ("tender_bid", "framework_agreement", "rebate_claim", "price_review"),
        (
            "tender_bid_cents",
            "framework_headroom_cents",
            "rebate_claimed_cents",
            "price_reviews_agreed",
        ),
    )
