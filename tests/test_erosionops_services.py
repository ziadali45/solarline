"""Erosion operations workflow gates assert outcomes."""

from solarline import services_erosionops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_erosion_survey_record = _conftest.make_erosion_survey_record
make_gully_repair_batch = _conftest.make_gully_repair_batch
make_ground_cover_assessment = _conftest.make_ground_cover_assessment
make_sediment_fence_check = _conftest.make_sediment_fence_check
make_topsoil_restoration_record = _conftest.make_topsoil_restoration_record


def test_review_erosion_survey_record_gate(seeded_engine: Engine) -> None:
    make_erosion_survey_record(seeded_engine, "r10erosionops1bad", gullies_found="11")
    with assert_refusal("gullies_over_allowance"):
        services_erosionops.review_erosion_survey_record(seeded_engine, "r10erosionops1bad", "boss")
    make_erosion_survey_record(seeded_engine, "r10erosionops1", surveyed_on="2027-12-29")
    done = services_erosionops.review_erosion_survey_record(seeded_engine, "r10erosionops1", "boss")
    assert done["state"] == "reviewed"


def test_complete_gully_repair_batch_gate(seeded_engine: Engine) -> None:
    make_gully_repair_batch(seeded_engine, "r10erosionops2bad", gullies_repaired="5")
    with assert_refusal("gully_repair_short"):
        services_erosionops.complete_gully_repair_batch(seeded_engine, "r10erosionops2bad", "boss")
    make_gully_repair_batch(seeded_engine, "r10erosionops2", due_on="2028-01-15")
    done = services_erosionops.complete_gully_repair_batch(seeded_engine, "r10erosionops2", "boss")
    assert done["state"] == "completed"


def test_accept_ground_cover_assessment_gate(seeded_engine: Engine) -> None:
    make_ground_cover_assessment(seeded_engine, "r10erosionops3bad", cover_bp="4900")
    with assert_refusal("ground_cover_below_floor"):
        services_erosionops.accept_ground_cover_assessment(
            seeded_engine, "r10erosionops3bad", "boss"
        )
    make_ground_cover_assessment(seeded_engine, "r10erosionops3", assessed_on="2027-12-31")
    done = services_erosionops.accept_ground_cover_assessment(
        seeded_engine, "r10erosionops3", "boss"
    )
    assert done["state"] == "accepted"


def test_pass_sediment_fence_check_gate(seeded_engine: Engine) -> None:
    make_sediment_fence_check(seeded_engine, "r10erosionops4bad", metres_failed="1100")
    with assert_refusal("sediment_fence_failed_over"):
        services_erosionops.pass_sediment_fence_check(seeded_engine, "r10erosionops4bad", "boss")
    make_sediment_fence_check(seeded_engine, "r10erosionops4", checked_on="2028-01-02")
    done = services_erosionops.pass_sediment_fence_check(seeded_engine, "r10erosionops4", "boss")
    assert done["state"] == "passed"


def test_complete_topsoil_restoration_record_gate(seeded_engine: Engine) -> None:
    make_topsoil_restoration_record(seeded_engine, "r10erosionops5bad", hectares_restored="3")
    with assert_refusal("topsoil_restoration_short"):
        services_erosionops.complete_topsoil_restoration_record(
            seeded_engine, "r10erosionops5bad", "boss"
        )
    make_topsoil_restoration_record(seeded_engine, "r10erosionops5", due_on="2028-01-16")
    done = services_erosionops.complete_topsoil_restoration_record(
        seeded_engine, "r10erosionops5", "boss"
    )
    assert done["state"] == "completed"
