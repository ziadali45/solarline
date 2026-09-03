"""Corrosion operations workflow gates assert outcomes."""

from solarline import services_corrosionops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_coating_thickness_check = _conftest.make_coating_thickness_check
make_rust_treatment_batch = _conftest.make_rust_treatment_batch
make_galvanising_audit = _conftest.make_galvanising_audit
make_anode_replacement_record = _conftest.make_anode_replacement_record
make_corrosion_rate_review = _conftest.make_corrosion_rate_review


def test_verify_coating_thickness_check_gate(seeded_engine: Engine) -> None:
    make_coating_thickness_check(seeded_engine, "r10corrosionops1bad", thickness_um="41")
    with assert_refusal("coating_too_thin"):
        services_corrosionops.verify_coating_thickness_check(
            seeded_engine, "r10corrosionops1bad", "boss"
        )
    make_coating_thickness_check(seeded_engine, "r10corrosionops1", checked_on="2027-11-16")
    done = services_corrosionops.verify_coating_thickness_check(
        seeded_engine, "r10corrosionops1", "boss"
    )
    assert done["state"] == "verified"


def test_complete_rust_treatment_batch_gate(seeded_engine: Engine) -> None:
    make_rust_treatment_batch(seeded_engine, "r10corrosionops2bad", posts_treated="60")
    with assert_refusal("rust_treatment_short"):
        services_corrosionops.complete_rust_treatment_batch(
            seeded_engine, "r10corrosionops2bad", "boss"
        )
    make_rust_treatment_batch(seeded_engine, "r10corrosionops2", due_on="2027-12-22")
    done = services_corrosionops.complete_rust_treatment_batch(
        seeded_engine, "r10corrosionops2", "boss"
    )
    assert done["state"] == "completed"


def test_pass_galvanising_audit_gate(seeded_engine: Engine) -> None:
    make_galvanising_audit(seeded_engine, "r10corrosionops3bad", samples_passed="17")
    with assert_refusal("galvanising_samples_failed"):
        services_corrosionops.pass_galvanising_audit(seeded_engine, "r10corrosionops3bad", "boss")
    make_galvanising_audit(seeded_engine, "r10corrosionops3", audited_on="2027-11-18")
    done = services_corrosionops.pass_galvanising_audit(seeded_engine, "r10corrosionops3", "boss")
    assert done["state"] == "passed"


def test_complete_anode_replacement_record_gate(seeded_engine: Engine) -> None:
    make_anode_replacement_record(seeded_engine, "r10corrosionops4bad", anodes_replaced="12")
    with assert_refusal("anode_replacement_short"):
        services_corrosionops.complete_anode_replacement_record(
            seeded_engine, "r10corrosionops4bad", "boss"
        )
    make_anode_replacement_record(seeded_engine, "r10corrosionops4", due_on="2027-12-24")
    done = services_corrosionops.complete_anode_replacement_record(
        seeded_engine, "r10corrosionops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_corrosion_rate_review_gate(seeded_engine: Engine) -> None:
    make_corrosion_rate_review(seeded_engine, "r10corrosionops5bad", rate_um_year="47")
    with assert_refusal("corrosion_rate_over"):
        services_corrosionops.accept_corrosion_rate_review(
            seeded_engine, "r10corrosionops5bad", "boss"
        )
    make_corrosion_rate_review(seeded_engine, "r10corrosionops5", reviewed_on="2027-11-20")
    done = services_corrosionops.accept_corrosion_rate_review(
        seeded_engine, "r10corrosionops5", "boss"
    )
    assert done["state"] == "accepted"
