"""Imagery operations workflow gates assert outcomes."""

from solarline import services_imageryops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_aerial_shading_capture = _conftest.make_aerial_shading_capture
make_camera_calibration_record = _conftest.make_camera_calibration_record
make_defect_annotation_batch = _conftest.make_defect_annotation_batch
make_drone_battery_rotation = _conftest.make_drone_battery_rotation
make_drone_survey_flight = _conftest.make_drone_survey_flight
make_flight_permission_grant = _conftest.make_flight_permission_grant
make_image_georeferencing_run = _conftest.make_image_georeferencing_run
make_imagery_archive_transfer = _conftest.make_imagery_archive_transfer
make_orthomosaic_delivery = _conftest.make_orthomosaic_delivery
make_panel_defect_classification = _conftest.make_panel_defect_classification


def test_complete_drone_survey_flight_gate(seeded_engine: Engine) -> None:
    make_drone_survey_flight(seeded_engine, "r9imageryops1bad", flight_minutes="62")
    with assert_refusal("drone_flight_over_limit"):
        services_imageryops.complete_drone_survey_flight(seeded_engine, "r9imageryops1bad", "boss")
    make_drone_survey_flight(seeded_engine, "r9imageryops1", flown_on="2027-11-03")
    done = services_imageryops.complete_drone_survey_flight(seeded_engine, "r9imageryops1", "boss")
    assert done["state"] == "completed"


def test_deliver_orthomosaic_delivery_gate(seeded_engine: Engine) -> None:
    make_orthomosaic_delivery(seeded_engine, "r9imageryops2bad", tiles_delivered="84")
    with assert_refusal("orthomosaic_tiles_short"):
        services_imageryops.deliver_orthomosaic_delivery(seeded_engine, "r9imageryops2bad", "boss")
    make_orthomosaic_delivery(seeded_engine, "r9imageryops2", due_on="2027-11-14")
    done = services_imageryops.deliver_orthomosaic_delivery(seeded_engine, "r9imageryops2", "boss")
    assert done["state"] == "delivered"


def test_verify_defect_annotation_batch_gate(seeded_engine: Engine) -> None:
    make_defect_annotation_batch(seeded_engine, "r9imageryops3bad", defects_annotated="130")
    with assert_refusal("annotation_batch_short"):
        services_imageryops.verify_defect_annotation_batch(
            seeded_engine, "r9imageryops3bad", "boss"
        )
    make_defect_annotation_batch(seeded_engine, "r9imageryops3", annotated_on="2027-11-05")
    done = services_imageryops.verify_defect_annotation_batch(
        seeded_engine, "r9imageryops3", "boss"
    )
    assert done["state"] == "verified"


def test_pass_image_georeferencing_run_gate(seeded_engine: Engine) -> None:
    make_image_georeferencing_run(seeded_engine, "r9imageryops4bad", georef_error_cm="22")
    with assert_refusal("georef_error_over"):
        services_imageryops.pass_image_georeferencing_run(seeded_engine, "r9imageryops4bad", "boss")
    make_image_georeferencing_run(seeded_engine, "r9imageryops4", processed_on="2027-11-06")
    done = services_imageryops.pass_image_georeferencing_run(seeded_engine, "r9imageryops4", "boss")
    assert done["state"] == "passed"


def test_record_camera_calibration_record_gate(seeded_engine: Engine) -> None:
    make_camera_calibration_record(seeded_engine, "r9imageryops5bad", lens_drift_units="15")
    with assert_refusal("lens_drift_over"):
        services_imageryops.record_camera_calibration_record(
            seeded_engine, "r9imageryops5bad", "boss"
        )
    make_camera_calibration_record(seeded_engine, "r9imageryops5", calibrated_on="2027-11-07")
    done = services_imageryops.record_camera_calibration_record(
        seeded_engine, "r9imageryops5", "boss"
    )
    assert done["state"] == "recorded"


def test_approve_flight_permission_grant_gate(seeded_engine: Engine) -> None:
    make_flight_permission_grant(seeded_engine, "r9imageryops6bad", permissions_granted="2")
    with assert_refusal("flight_permissions_short"):
        services_imageryops.approve_flight_permission_grant(
            seeded_engine, "r9imageryops6bad", "boss"
        )
    make_flight_permission_grant(seeded_engine, "r9imageryops6", granted_on="2027-11-08")
    done = services_imageryops.approve_flight_permission_grant(
        seeded_engine, "r9imageryops6", "boss"
    )
    assert done["state"] == "approved"


def test_confirm_imagery_archive_transfer_gate(seeded_engine: Engine) -> None:
    make_imagery_archive_transfer(seeded_engine, "r9imageryops7bad", gigabytes_archived="390")
    with assert_refusal("imagery_archive_short"):
        services_imageryops.confirm_imagery_archive_transfer(
            seeded_engine, "r9imageryops7bad", "boss"
        )
    make_imagery_archive_transfer(seeded_engine, "r9imageryops7", archived_on="2027-11-09")
    done = services_imageryops.confirm_imagery_archive_transfer(
        seeded_engine, "r9imageryops7", "boss"
    )
    assert done["state"] == "confirmed"


def test_accept_panel_defect_classification_gate(seeded_engine: Engine) -> None:
    make_panel_defect_classification(
        seeded_engine, "r9imageryops8bad", classification_accuracy_bp="8100"
    )
    with assert_refusal("classification_accuracy_short"):
        services_imageryops.accept_panel_defect_classification(
            seeded_engine, "r9imageryops8bad", "boss"
        )
    make_panel_defect_classification(seeded_engine, "r9imageryops8", classified_on="2027-11-10")
    done = services_imageryops.accept_panel_defect_classification(
        seeded_engine, "r9imageryops8", "boss"
    )
    assert done["state"] == "accepted"


def test_dispatch_drone_battery_rotation_gate(seeded_engine: Engine) -> None:
    make_drone_battery_rotation(seeded_engine, "r9imageryops9bad", batteries_rotated="32")
    with assert_refusal("battery_rotation_over"):
        services_imageryops.dispatch_drone_battery_rotation(
            seeded_engine, "r9imageryops9bad", "boss"
        )
    make_drone_battery_rotation(seeded_engine, "r9imageryops9", rotated_on="2027-11-11")
    done = services_imageryops.dispatch_drone_battery_rotation(
        seeded_engine, "r9imageryops9", "boss"
    )
    assert done["state"] == "dispatched"


def test_review_aerial_shading_capture_gate(seeded_engine: Engine) -> None:
    make_aerial_shading_capture(seeded_engine, "r9imageryops10bad", shade_images_captured="41")
    with assert_refusal("shading_capture_short"):
        services_imageryops.review_aerial_shading_capture(
            seeded_engine, "r9imageryops10bad", "boss"
        )
    make_aerial_shading_capture(seeded_engine, "r9imageryops10", capture_due_on="2027-11-12")
    done = services_imageryops.review_aerial_shading_capture(
        seeded_engine, "r9imageryops10", "boss"
    )
    assert done["state"] == "reviewed"
