"""Heritage operations workflow gates assert outcomes."""

from solarline import services_heritageops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_watching_brief_record = _conftest.make_watching_brief_record
make_listed_structure_check = _conftest.make_listed_structure_check
make_finds_processing_record = _conftest.make_finds_processing_record
make_heritage_condition_survey = _conftest.make_heritage_condition_survey
make_exclusion_zone_audit = _conftest.make_exclusion_zone_audit


def test_complete_watching_brief_record_gate(seeded_engine: Engine) -> None:
    make_watching_brief_record(seeded_engine, "r10heritageops1bad", days_covered="7")
    with assert_refusal("watching_brief_short"):
        services_heritageops.complete_watching_brief_record(
            seeded_engine, "r10heritageops1bad", "boss"
        )
    make_watching_brief_record(seeded_engine, "r10heritageops1", due_on="2028-01-28")
    done = services_heritageops.complete_watching_brief_record(
        seeded_engine, "r10heritageops1", "boss"
    )
    assert done["state"] == "completed"


def test_verify_listed_structure_check_gate(seeded_engine: Engine) -> None:
    make_listed_structure_check(seeded_engine, "r10heritageops2bad", structures_damaged="14")
    with assert_refusal("damaged_structures_over"):
        services_heritageops.verify_listed_structure_check(
            seeded_engine, "r10heritageops2bad", "boss"
        )
    make_listed_structure_check(seeded_engine, "r10heritageops2", checked_on="2028-01-12")
    done = services_heritageops.verify_listed_structure_check(
        seeded_engine, "r10heritageops2", "boss"
    )
    assert done["state"] == "verified"


def test_complete_finds_processing_record_gate(seeded_engine: Engine) -> None:
    make_finds_processing_record(seeded_engine, "r10heritageops3bad", finds_processed="58")
    with assert_refusal("finds_processing_short"):
        services_heritageops.complete_finds_processing_record(
            seeded_engine, "r10heritageops3bad", "boss"
        )
    make_finds_processing_record(seeded_engine, "r10heritageops3", due_on="2028-01-30")
    done = services_heritageops.complete_finds_processing_record(
        seeded_engine, "r10heritageops3", "boss"
    )
    assert done["state"] == "completed"


def test_review_heritage_condition_survey_gate(seeded_engine: Engine) -> None:
    make_heritage_condition_survey(seeded_engine, "r10heritageops4bad", features_at_risk="52")
    with assert_refusal("heritage_features_over"):
        services_heritageops.review_heritage_condition_survey(
            seeded_engine, "r10heritageops4bad", "boss"
        )
    make_heritage_condition_survey(seeded_engine, "r10heritageops4", surveyed_on="2028-01-23")
    done = services_heritageops.review_heritage_condition_survey(
        seeded_engine, "r10heritageops4", "boss"
    )
    assert done["state"] == "reviewed"


def test_review_exclusion_zone_audit_gate(seeded_engine: Engine) -> None:
    make_exclusion_zone_audit(seeded_engine, "r10heritageops5bad", zones_breached="19")
    with assert_refusal("breached_zones_over"):
        services_heritageops.review_exclusion_zone_audit(
            seeded_engine, "r10heritageops5bad", "boss"
        )
    make_exclusion_zone_audit(seeded_engine, "r10heritageops5", audited_on="2028-01-24")
    done = services_heritageops.review_exclusion_zone_audit(
        seeded_engine, "r10heritageops5", "boss"
    )
    assert done["state"] == "reviewed"
