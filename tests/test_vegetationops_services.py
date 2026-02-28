"""Vegetation operations workflow gates assert outcomes."""

from solarline import services_vegetationops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_array_mowing_round = _conftest.make_array_mowing_round
make_erosion_control_works = _conftest.make_erosion_control_works
make_firebreak_clearance = _conftest.make_firebreak_clearance
make_ground_cover_sowing = _conftest.make_ground_cover_sowing
make_hedgerow_trimming = _conftest.make_hedgerow_trimming
make_herbicide_application_record = _conftest.make_herbicide_application_record
make_invasive_species_treatment = _conftest.make_invasive_species_treatment
make_sheep_grazing_rotation = _conftest.make_sheep_grazing_rotation
make_tree_canopy_assessment = _conftest.make_tree_canopy_assessment
make_vegetation_shading_survey = _conftest.make_vegetation_shading_survey


def test_complete_array_mowing_round_gate(seeded_engine: Engine) -> None:
    make_array_mowing_round(seeded_engine, "r9vegetationops1bad", hectares_mown="18")
    with assert_refusal("mowing_round_short"):
        services_vegetationops.complete_array_mowing_round(
            seeded_engine, "r9vegetationops1bad", "boss"
        )
    make_array_mowing_round(seeded_engine, "r9vegetationops1", due_on="2027-11-03")
    done = services_vegetationops.complete_array_mowing_round(
        seeded_engine, "r9vegetationops1", "boss"
    )
    assert done["state"] == "completed"


def test_confirm_sheep_grazing_rotation_gate(seeded_engine: Engine) -> None:
    make_sheep_grazing_rotation(seeded_engine, "r9vegetationops2bad", ewes_grazing="180")
    with assert_refusal("grazing_flock_short"):
        services_vegetationops.confirm_sheep_grazing_rotation(
            seeded_engine, "r9vegetationops2bad", "boss"
        )
    make_sheep_grazing_rotation(seeded_engine, "r9vegetationops2", rotation_on="2027-11-04")
    done = services_vegetationops.confirm_sheep_grazing_rotation(
        seeded_engine, "r9vegetationops2", "boss"
    )
    assert done["state"] == "confirmed"


def test_record_herbicide_application_record_gate(seeded_engine: Engine) -> None:
    make_herbicide_application_record(seeded_engine, "r9vegetationops3bad", litres_applied="160")
    with assert_refusal("herbicide_over_permit"):
        services_vegetationops.record_herbicide_application_record(
            seeded_engine, "r9vegetationops3bad", "boss"
        )
    make_herbicide_application_record(seeded_engine, "r9vegetationops3", sprayed_on="2027-11-05")
    done = services_vegetationops.record_herbicide_application_record(
        seeded_engine, "r9vegetationops3", "boss"
    )
    assert done["state"] == "recorded"


def test_review_vegetation_shading_survey_gate(seeded_engine: Engine) -> None:
    make_vegetation_shading_survey(seeded_engine, "r9vegetationops4bad", shading_loss_bp="950")
    with assert_refusal("vegetation_shading_over"):
        services_vegetationops.review_vegetation_shading_survey(
            seeded_engine, "r9vegetationops4bad", "boss"
        )
    make_vegetation_shading_survey(seeded_engine, "r9vegetationops4", surveyed_on="2027-11-06")
    done = services_vegetationops.review_vegetation_shading_survey(
        seeded_engine, "r9vegetationops4", "boss"
    )
    assert done["state"] == "reviewed"


def test_verify_firebreak_clearance_gate(seeded_engine: Engine) -> None:
    make_firebreak_clearance(seeded_engine, "r9vegetationops5bad", firebreak_metres="1100")
    with assert_refusal("firebreak_clearance_short"):
        services_vegetationops.verify_firebreak_clearance(
            seeded_engine, "r9vegetationops5bad", "boss"
        )
    make_firebreak_clearance(seeded_engine, "r9vegetationops5", cleared_on="2027-11-07")
    done = services_vegetationops.verify_firebreak_clearance(
        seeded_engine, "r9vegetationops5", "boss"
    )
    assert done["state"] == "verified"


def test_eradicate_invasive_species_treatment_gate(seeded_engine: Engine) -> None:
    make_invasive_species_treatment(seeded_engine, "r9vegetationops6bad", plants_treated="60")
    with assert_refusal("invasive_treatment_short"):
        services_vegetationops.eradicate_invasive_species_treatment(
            seeded_engine, "r9vegetationops6bad", "boss"
        )
    make_invasive_species_treatment(seeded_engine, "r9vegetationops6", treated_on="2027-11-08")
    done = services_vegetationops.eradicate_invasive_species_treatment(
        seeded_engine, "r9vegetationops6", "boss"
    )
    assert done["state"] == "eradicated"


def test_complete_hedgerow_trimming_gate(seeded_engine: Engine) -> None:
    make_hedgerow_trimming(seeded_engine, "r9vegetationops7bad", hedge_metres_trimmed="400")
    with assert_refusal("hedgerow_trimming_short"):
        services_vegetationops.complete_hedgerow_trimming(
            seeded_engine, "r9vegetationops7bad", "boss"
        )
    make_hedgerow_trimming(seeded_engine, "r9vegetationops7", trim_due_on="2027-11-09")
    done = services_vegetationops.complete_hedgerow_trimming(
        seeded_engine, "r9vegetationops7", "boss"
    )
    assert done["state"] == "completed"


def test_pass_tree_canopy_assessment_gate(seeded_engine: Engine) -> None:
    make_tree_canopy_assessment(seeded_engine, "r9vegetationops8bad", canopy_height_cm="780")
    with assert_refusal("canopy_over_limit"):
        services_vegetationops.pass_tree_canopy_assessment(
            seeded_engine, "r9vegetationops8bad", "boss"
        )
    make_tree_canopy_assessment(seeded_engine, "r9vegetationops8", assessed_on="2027-11-10")
    done = services_vegetationops.pass_tree_canopy_assessment(
        seeded_engine, "r9vegetationops8", "boss"
    )
    assert done["state"] == "passed"


def test_accept_ground_cover_sowing_gate(seeded_engine: Engine) -> None:
    make_ground_cover_sowing(seeded_engine, "r9vegetationops9bad", cover_established_bp="4500")
    with assert_refusal("ground_cover_short"):
        services_vegetationops.accept_ground_cover_sowing(
            seeded_engine, "r9vegetationops9bad", "boss"
        )
    make_ground_cover_sowing(seeded_engine, "r9vegetationops9", sown_on="2027-11-11")
    done = services_vegetationops.accept_ground_cover_sowing(
        seeded_engine, "r9vegetationops9", "boss"
    )
    assert done["state"] == "accepted"


def test_certify_erosion_control_works_gate(seeded_engine: Engine) -> None:
    make_erosion_control_works(seeded_engine, "r9vegetationops10bad", gullies_repaired="9")
    with assert_refusal("erosion_works_short"):
        services_vegetationops.certify_erosion_control_works(
            seeded_engine, "r9vegetationops10bad", "boss"
        )
    make_erosion_control_works(seeded_engine, "r9vegetationops10", repair_due_on="2027-11-12")
    done = services_vegetationops.certify_erosion_control_works(
        seeded_engine, "r9vegetationops10", "boss"
    )
    assert done["state"] == "certified"
