"""Harmonics operations workflow gates assert outcomes."""

from solarline import services_harmonicsops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_harmonic_survey = _conftest.make_harmonic_survey
make_filter_tuning_record = _conftest.make_filter_tuning_record
make_flicker_assessment = _conftest.make_flicker_assessment
make_capacitor_bank_check = _conftest.make_capacitor_bank_check
make_power_quality_report = _conftest.make_power_quality_report


def test_review_harmonic_survey_gate(seeded_engine: Engine) -> None:
    make_harmonic_survey(seeded_engine, "r10harmonicsops1bad", thd_bp="760")
    with assert_refusal("thd_over_limit"):
        services_harmonicsops.review_harmonic_survey(seeded_engine, "r10harmonicsops1bad", "boss")
    make_harmonic_survey(seeded_engine, "r10harmonicsops1", surveyed_on="2027-11-23")
    done = services_harmonicsops.review_harmonic_survey(seeded_engine, "r10harmonicsops1", "boss")
    assert done["state"] == "reviewed"


def test_complete_filter_tuning_record_gate(seeded_engine: Engine) -> None:
    make_filter_tuning_record(seeded_engine, "r10harmonicsops2bad", filters_tuned="3")
    with assert_refusal("filter_tuning_short"):
        services_harmonicsops.complete_filter_tuning_record(
            seeded_engine, "r10harmonicsops2bad", "boss"
        )
    make_filter_tuning_record(seeded_engine, "r10harmonicsops2", due_on="2027-12-28")
    done = services_harmonicsops.complete_filter_tuning_record(
        seeded_engine, "r10harmonicsops2", "boss"
    )
    assert done["state"] == "completed"


def test_accept_flicker_assessment_gate(seeded_engine: Engine) -> None:
    make_flicker_assessment(seeded_engine, "r10harmonicsops3bad", flicker_milli="1420")
    with assert_refusal("flicker_over_limit"):
        services_harmonicsops.accept_flicker_assessment(
            seeded_engine, "r10harmonicsops3bad", "boss"
        )
    make_flicker_assessment(seeded_engine, "r10harmonicsops3", assessed_on="2027-11-25")
    done = services_harmonicsops.accept_flicker_assessment(
        seeded_engine, "r10harmonicsops3", "boss"
    )
    assert done["state"] == "accepted"


def test_pass_capacitor_bank_check_gate(seeded_engine: Engine) -> None:
    make_capacitor_bank_check(seeded_engine, "r10harmonicsops4bad", cans_failed="44")
    with assert_refusal("capacitor_failures_over"):
        services_harmonicsops.pass_capacitor_bank_check(
            seeded_engine, "r10harmonicsops4bad", "boss"
        )
    make_capacitor_bank_check(seeded_engine, "r10harmonicsops4", checked_on="2027-11-27")
    done = services_harmonicsops.pass_capacitor_bank_check(
        seeded_engine, "r10harmonicsops4", "boss"
    )
    assert done["state"] == "passed"


def test_accept_power_quality_report_gate(seeded_engine: Engine) -> None:
    make_power_quality_report(seeded_engine, "r10harmonicsops5bad", events_recorded="17")
    with assert_refusal("pq_events_over"):
        services_harmonicsops.accept_power_quality_report(
            seeded_engine, "r10harmonicsops5bad", "boss"
        )
    make_power_quality_report(seeded_engine, "r10harmonicsops5", reported_on="2027-11-29")
    done = services_harmonicsops.accept_power_quality_report(
        seeded_engine, "r10harmonicsops5", "boss"
    )
    assert done["state"] == "accepted"
