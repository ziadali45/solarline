"""Vegetation operations book, checks and CLI assert outcomes."""

from solarline import reports, services_vegetationops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_array_mowing_round,
    make_erosion_control_works,
    make_firebreak_clearance,
    make_ground_cover_sowing,
    make_hedgerow_trimming,
    make_herbicide_application_record,
    make_invasive_species_treatment,
    make_sheep_grazing_rotation,
    make_tree_canopy_assessment,
    make_vegetation_shading_survey,
)


def _seed_vegetationops(engine: Engine) -> None:
    make_array_mowing_round(engine, "r9vegetationops1")
    services_vegetationops.complete_array_mowing_round(engine, "r9vegetationops1", "boss")
    make_sheep_grazing_rotation(engine, "r9vegetationops2")
    services_vegetationops.confirm_sheep_grazing_rotation(engine, "r9vegetationops2", "boss")
    make_herbicide_application_record(engine, "r9vegetationops3")
    services_vegetationops.record_herbicide_application_record(engine, "r9vegetationops3", "boss")
    make_vegetation_shading_survey(engine, "r9vegetationops4")
    services_vegetationops.review_vegetation_shading_survey(engine, "r9vegetationops4", "boss")
    make_firebreak_clearance(engine, "r9vegetationops5")
    services_vegetationops.verify_firebreak_clearance(engine, "r9vegetationops5", "boss")
    make_invasive_species_treatment(engine, "r9vegetationops6")
    services_vegetationops.eradicate_invasive_species_treatment(engine, "r9vegetationops6", "boss")
    make_hedgerow_trimming(engine, "r9vegetationops7")
    services_vegetationops.complete_hedgerow_trimming(engine, "r9vegetationops7", "boss")
    make_tree_canopy_assessment(engine, "r9vegetationops8")
    services_vegetationops.pass_tree_canopy_assessment(engine, "r9vegetationops8", "boss")
    make_ground_cover_sowing(engine, "r9vegetationops9")
    services_vegetationops.accept_ground_cover_sowing(engine, "r9vegetationops9", "boss")
    make_erosion_control_works(engine, "r9vegetationops10")
    services_vegetationops.certify_erosion_control_works(engine, "r9vegetationops10", "boss")


def test_vegetationops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_vegetationops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "vegetationops", "2027-12-31")
    assert book["mowing_hectares"] == 42
    assert book["grazing_ewes"] == 320
    assert book["herbicide_litres"] == 85
    assert book["vegetation_shading_loss"] == 340
    assert book["firebreak_metres_cleared"] == 2400
    assert book["invasive_plants_treated"] == 140
    assert book["hedge_metres_trimmed_total"] == 850
    assert book["canopy_assessments"] == 1
    assert book["ground_cover_bp"] == 7800
    assert book["gullies_repaired_total"] == 26


def test_vegetationops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_vegetationops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_mowing_round_short",
            "confirmed_grazing_flock_short",
            "recorded_herbicide_over_permit",
            "reviewed_vegetation_shading_over",
            "verified_firebreak_clearance_short",
            "eradicated_invasive_treatment_short",
            "completed_hedgerow_trimming_short",
            "passed_canopy_over_limit",
            "accepted_ground_cover_short",
            "certified_erosion_works_short",
        ),
    )
    store.execute("UPDATE array_mowing_round SET hectares_mown = 18 WHERE id = 'r9vegetationops1'")
    assert "completed_mowing_round_short" in failing_checks(store)


def test_vegetationops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_array_mowing_round, "r9vegetationops1", "array_mowing_round"
    )
    assert_duplicate(
        seeded_engine, make_sheep_grazing_rotation, "r9vegetationops2", "sheep_grazing_rotation"
    )
    assert_duplicate(
        seeded_engine,
        make_herbicide_application_record,
        "r9vegetationops3",
        "herbicide_application_record",
    )
    assert_duplicate(
        seeded_engine,
        make_vegetation_shading_survey,
        "r9vegetationops4",
        "vegetation_shading_survey",
    )
    assert_duplicate(
        seeded_engine, make_firebreak_clearance, "r9vegetationops5", "firebreak_clearance"
    )
    assert_duplicate(
        seeded_engine,
        make_invasive_species_treatment,
        "r9vegetationops6",
        "invasive_species_treatment",
    )
    assert_duplicate(seeded_engine, make_hedgerow_trimming, "r9vegetationops7", "hedgerow_trimming")
    assert_duplicate(
        seeded_engine, make_tree_canopy_assessment, "r9vegetationops8", "tree_canopy_assessment"
    )
    assert_duplicate(
        seeded_engine, make_ground_cover_sowing, "r9vegetationops9", "ground_cover_sowing"
    )
    assert_duplicate(
        seeded_engine, make_erosion_control_works, "r9vegetationops10", "erosion_control_works"
    )


def test_vegetationops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "vegetationops",
        (
            "array_mowing_round",
            "sheep_grazing_rotation",
            "herbicide_application_record",
            "vegetation_shading_survey",
            "firebreak_clearance",
            "invasive_species_treatment",
            "hedgerow_trimming",
            "tree_canopy_assessment",
            "ground_cover_sowing",
            "erosion_control_works",
        ),
        (
            "mowing_hectares",
            "grazing_ewes",
            "herbicide_litres",
            "vegetation_shading_loss",
            "firebreak_metres_cleared",
            "invasive_plants_treated",
            "hedge_metres_trimmed_total",
            "canopy_assessments",
            "ground_cover_bp",
            "gullies_repaired_total",
        ),
    )
