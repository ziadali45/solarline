"""Environment workflows: verdict consistency and delivery days."""

from solarline import services_environment
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_biodiversity_action,
    make_glare_assessment,
    make_habitat_survey,
    make_noise_assessment,
)


def test_noise_verdict_bands_are_exact() -> None:
    assert services_environment.noise_verdict(379, 400) == "pass"
    assert services_environment.noise_verdict(381, 400) == "marginal"
    assert services_environment.noise_verdict(400, 400) == "marginal"
    assert services_environment.noise_verdict(401, 400) == "fail"


def test_issue_habitat_survey_counts_species(seeded_engine: Engine) -> None:
    make_habitat_survey(seeded_engine, species_count="0")
    seeded_engine.transition("habitat_survey", "hab1", "in_progress", "boss")
    with assert_refusal("survey_no_species"):
        services_environment.issue_habitat_survey(seeded_engine, "hab1", "boss")
    make_habitat_survey(seeded_engine, "hab2", habitat_kind="woodland")
    seeded_engine.transition("habitat_survey", "hab2", "in_progress", "boss")
    assert services_environment.issue_habitat_survey(seeded_engine, "hab2", "boss")["state"] == (
        "issued"
    )


def test_complete_biodiversity_records_day(seeded_engine: Engine) -> None:
    make_biodiversity_action(seeded_engine)
    seeded_engine.transition("biodiversity_action", "bio1", "in_progress", "boss")
    done = services_environment.complete_biodiversity(seeded_engine, "bio1", "2027-09-20", "boss")
    assert done["state"] == "completed"
    assert done["completed_on"] == "2027-09-20"


def test_report_noise_verdict_must_match(seeded_engine: Engine) -> None:
    make_noise_assessment(seeded_engine, measured_db_x10="415", verdict="pass")
    with assert_refusal("noise_verdict_mismatch"):
        services_environment.report_noise(seeded_engine, "noise1", "boss")
    make_noise_assessment(seeded_engine, "noise2", receptor="Lane End")
    assert services_environment.report_noise(seeded_engine, "noise2", "boss")["state"] == (
        "reported"
    )


def test_aviation_glare_must_fail(seeded_engine: Engine) -> None:
    make_glare_assessment(seeded_engine, receptor_kind="aviation", verdict="marginal")
    with assert_refusal("glare_aviation_verdict"):
        services_environment.report_glare(seeded_engine, "glare1", "boss")
    make_glare_assessment(seeded_engine, "glare2")
    assert services_environment.report_glare(seeded_engine, "glare2", "boss")["state"] == (
        "reported"
    )


def test_flag_overdue_biodiversity_sweep(seeded_engine: Engine) -> None:
    make_biodiversity_action(seeded_engine)
    result = services_environment.flag_overdue_biodiversity(seeded_engine, "2027-11-01", "boss")
    assert result["flagged"] == ["bio1"]
    again = services_environment.flag_overdue_biodiversity(seeded_engine, "2027-11-01", "boss")
    assert again["count"] == 0
