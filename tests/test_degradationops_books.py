"""Degradation operations book, checks and CLI assert outcomes."""

from solarline import reports, services_degradationops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_degradation_rate_review,
    make_light_induced_loss_check,
    make_module_ageing_sample,
    make_output_warranty_claim,
    make_potential_induced_review,
)


def _seed_degradationops(engine: Engine) -> None:
    make_degradation_rate_review(engine, "r10degradationops1")
    services_degradationops.accept_degradation_rate_review(engine, "r10degradationops1", "boss")
    make_light_induced_loss_check(engine, "r10degradationops2")
    services_degradationops.verify_light_induced_loss_check(engine, "r10degradationops2", "boss")
    make_potential_induced_review(engine, "r10degradationops3")
    services_degradationops.accept_potential_induced_review(engine, "r10degradationops3", "boss")
    make_output_warranty_claim(engine, "r10degradationops4")
    services_degradationops.settle_output_warranty_claim(engine, "r10degradationops4", "boss")
    make_module_ageing_sample(engine, "r10degradationops5")
    services_degradationops.complete_module_ageing_sample(engine, "r10degradationops5", "boss")


def test_degradationops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_degradationops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "degradationops", "2027-12-31")
    assert book["degradation_rate_bp"] == 52
    assert book["lid_loss_bp"] == 160
    assert book["pid_bp"] == 210
    assert book["warranty_claim_cents"] == 630000
    assert book["ageing_sample_cost_cents"] == 540000


def test_degradationops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_degradationops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_degradation_over",
            "verified_lid_loss_over",
            "accepted_pid_over",
            "settled_claim_over_shortfall",
            "completed_ageing_failed_over",
        ),
    )
    store.execute(
        "UPDATE degradation_rate_review SET rate_bp = 124 WHERE id = 'r10degradationops1'"
    )
    assert "accepted_degradation_over" in failing_checks(store)


def test_degradationops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_degradation_rate_review, "r10degradationops1", "degradation_rate_review"
    )
    assert_duplicate(
        seeded_engine,
        make_light_induced_loss_check,
        "r10degradationops2",
        "light_induced_loss_check",
    )
    assert_duplicate(
        seeded_engine,
        make_potential_induced_review,
        "r10degradationops3",
        "potential_induced_review",
    )
    assert_duplicate(
        seeded_engine, make_output_warranty_claim, "r10degradationops4", "output_warranty_claim"
    )
    assert_duplicate(
        seeded_engine, make_module_ageing_sample, "r10degradationops5", "module_ageing_sample"
    )


def test_degradationops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "degradationops",
        (
            "degradation_rate_review",
            "light_induced_loss_check",
            "potential_induced_review",
            "output_warranty_claim",
            "module_ageing_sample",
        ),
        (
            "degradation_rate_bp",
            "lid_loss_bp",
            "pid_bp",
            "warranty_claim_cents",
            "ageing_sample_cost_cents",
        ),
    )
