"""Imagery operations book, checks and CLI assert outcomes."""

from solarline import reports, services_imageryops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_aerial_shading_capture,
    make_camera_calibration_record,
    make_defect_annotation_batch,
    make_drone_battery_rotation,
    make_drone_survey_flight,
    make_flight_permission_grant,
    make_image_georeferencing_run,
    make_imagery_archive_transfer,
    make_orthomosaic_delivery,
    make_panel_defect_classification,
)


def _seed_imageryops(engine: Engine) -> None:
    make_drone_survey_flight(engine, "r9imageryops1")
    services_imageryops.complete_drone_survey_flight(engine, "r9imageryops1", "boss")
    make_orthomosaic_delivery(engine, "r9imageryops2")
    services_imageryops.deliver_orthomosaic_delivery(engine, "r9imageryops2", "boss")
    make_defect_annotation_batch(engine, "r9imageryops3")
    services_imageryops.verify_defect_annotation_batch(engine, "r9imageryops3", "boss")
    make_image_georeferencing_run(engine, "r9imageryops4")
    services_imageryops.pass_image_georeferencing_run(engine, "r9imageryops4", "boss")
    make_camera_calibration_record(engine, "r9imageryops5")
    services_imageryops.record_camera_calibration_record(engine, "r9imageryops5", "boss")
    make_flight_permission_grant(engine, "r9imageryops6")
    services_imageryops.approve_flight_permission_grant(engine, "r9imageryops6", "boss")
    make_imagery_archive_transfer(engine, "r9imageryops7")
    services_imageryops.confirm_imagery_archive_transfer(engine, "r9imageryops7", "boss")
    make_panel_defect_classification(engine, "r9imageryops8")
    services_imageryops.accept_panel_defect_classification(engine, "r9imageryops8", "boss")
    make_drone_battery_rotation(engine, "r9imageryops9")
    services_imageryops.dispatch_drone_battery_rotation(engine, "r9imageryops9", "boss")
    make_aerial_shading_capture(engine, "r9imageryops10")
    services_imageryops.review_aerial_shading_capture(engine, "r9imageryops10", "boss")


def test_imageryops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_imageryops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "imageryops", "2027-12-31")
    assert book["drone_flight_minutes"] == 38
    assert book["orthomosaic_tiles"] == 128
    assert book["defects_annotated_total"] == 214
    assert book["georef_runs"] == 1
    assert book["camera_calibrations"] == 1
    assert book["flight_permissions_granted"] == 6
    assert book["imagery_gigabytes_archived"] == 840
    assert book["classification_accuracy_total"] == 9600
    assert book["drone_batteries_rotated"] == 18
    assert book["shade_images_captured_total"] == 96


def test_imageryops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_imageryops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_drone_flight_over_limit",
            "delivered_orthomosaic_tiles_short",
            "verified_annotation_batch_short",
            "passed_georef_error_over",
            "recorded_lens_drift_over",
            "approved_flight_permissions_short",
            "confirmed_imagery_archive_short",
            "accepted_classification_accuracy_short",
            "dispatched_battery_rotation_over",
            "reviewed_shading_capture_short",
        ),
    )
    store.execute("UPDATE drone_survey_flight SET flight_minutes = 62 WHERE id = 'r9imageryops1'")
    assert "completed_drone_flight_over_limit" in failing_checks(store)


def test_imageryops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_drone_survey_flight, "r9imageryops1", "drone_survey_flight"
    )
    assert_duplicate(
        seeded_engine, make_orthomosaic_delivery, "r9imageryops2", "orthomosaic_delivery"
    )
    assert_duplicate(
        seeded_engine, make_defect_annotation_batch, "r9imageryops3", "defect_annotation_batch"
    )
    assert_duplicate(
        seeded_engine, make_image_georeferencing_run, "r9imageryops4", "image_georeferencing_run"
    )
    assert_duplicate(
        seeded_engine, make_camera_calibration_record, "r9imageryops5", "camera_calibration_record"
    )
    assert_duplicate(
        seeded_engine, make_flight_permission_grant, "r9imageryops6", "flight_permission_grant"
    )
    assert_duplicate(
        seeded_engine, make_imagery_archive_transfer, "r9imageryops7", "imagery_archive_transfer"
    )
    assert_duplicate(
        seeded_engine,
        make_panel_defect_classification,
        "r9imageryops8",
        "panel_defect_classification",
    )
    assert_duplicate(
        seeded_engine, make_drone_battery_rotation, "r9imageryops9", "drone_battery_rotation"
    )
    assert_duplicate(
        seeded_engine, make_aerial_shading_capture, "r9imageryops10", "aerial_shading_capture"
    )


def test_imageryops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "imageryops",
        (
            "drone_survey_flight",
            "orthomosaic_delivery",
            "defect_annotation_batch",
            "image_georeferencing_run",
            "camera_calibration_record",
            "flight_permission_grant",
            "imagery_archive_transfer",
            "panel_defect_classification",
            "drone_battery_rotation",
            "aerial_shading_capture",
        ),
        (
            "drone_flight_minutes",
            "orthomosaic_tiles",
            "defects_annotated_total",
            "georef_runs",
            "camera_calibrations",
            "flight_permissions_granted",
            "imagery_gigabytes_archived",
            "classification_accuracy_total",
            "drone_batteries_rotated",
            "shade_images_captured_total",
        ),
    )
