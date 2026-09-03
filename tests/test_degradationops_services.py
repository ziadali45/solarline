"""Degradation operations workflow gates assert outcomes."""

from solarline import services_degradationops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_degradation_rate_review = _conftest.make_degradation_rate_review
make_light_induced_loss_check = _conftest.make_light_induced_loss_check
make_potential_induced_review = _conftest.make_potential_induced_review
make_output_warranty_claim = _conftest.make_output_warranty_claim
make_module_ageing_sample = _conftest.make_module_ageing_sample


def test_accept_degradation_rate_review_gate(seeded_engine: Engine) -> None:
    make_degradation_rate_review(seeded_engine, "r10degradationops1bad", rate_bp="124")
    with assert_refusal("degradation_over_limit"):
        services_degradationops.accept_degradation_rate_review(
            seeded_engine, "r10degradationops1bad", "boss"
        )
    make_degradation_rate_review(seeded_engine, "r10degradationops1", reviewed_on="2027-12-26")
    done = services_degradationops.accept_degradation_rate_review(
        seeded_engine, "r10degradationops1", "boss"
    )
    assert done["state"] == "accepted"


def test_verify_light_induced_loss_check_gate(seeded_engine: Engine) -> None:
    make_light_induced_loss_check(seeded_engine, "r10degradationops2bad", loss_bp="510")
    with assert_refusal("lid_loss_over"):
        services_degradationops.verify_light_induced_loss_check(
            seeded_engine, "r10degradationops2bad", "boss"
        )
    make_light_induced_loss_check(seeded_engine, "r10degradationops2", checked_on="2027-12-28")
    done = services_degradationops.verify_light_induced_loss_check(
        seeded_engine, "r10degradationops2", "boss"
    )
    assert done["state"] == "verified"


def test_accept_potential_induced_review_gate(seeded_engine: Engine) -> None:
    make_potential_induced_review(seeded_engine, "r10degradationops3bad", pid_bp="830")
    with assert_refusal("pid_over_limit"):
        services_degradationops.accept_potential_induced_review(
            seeded_engine, "r10degradationops3bad", "boss"
        )
    make_potential_induced_review(seeded_engine, "r10degradationops3", reviewed_on="2027-12-30")
    done = services_degradationops.accept_potential_induced_review(
        seeded_engine, "r10degradationops3", "boss"
    )
    assert done["state"] == "accepted"


def test_settle_output_warranty_claim_gate(seeded_engine: Engine) -> None:
    make_output_warranty_claim(seeded_engine, "r10degradationops4bad", claim_kwh="61000")
    with assert_refusal("claim_over_shortfall"):
        services_degradationops.settle_output_warranty_claim(
            seeded_engine, "r10degradationops4bad", "boss"
        )
    make_output_warranty_claim(seeded_engine, "r10degradationops4", due_on="2028-01-09")
    done = services_degradationops.settle_output_warranty_claim(
        seeded_engine, "r10degradationops4", "boss"
    )
    assert done["state"] == "settled"


def test_complete_module_ageing_sample_gate(seeded_engine: Engine) -> None:
    make_module_ageing_sample(seeded_engine, "r10degradationops5bad", samples_failed="52")
    with assert_refusal("ageing_samples_failed_over"):
        services_degradationops.complete_module_ageing_sample(
            seeded_engine, "r10degradationops5bad", "boss"
        )
    make_module_ageing_sample(seeded_engine, "r10degradationops5", due_on="2028-01-10")
    done = services_degradationops.complete_module_ageing_sample(
        seeded_engine, "r10degradationops5", "boss"
    )
    assert done["state"] == "completed"
