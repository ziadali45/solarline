"""
Imagery operations book: Drone flights, orthomosaics and defect annotation keep array
imagery current.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def imageryops_book(store: store.Store, as_of: str) -> Book:
    """Imagery operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "drone_flight_minutes drone_survey_flight sum:flight_minutes completed",
        "orthomosaic_tiles orthomosaic_delivery sum:tiles_delivered delivered",
        "defects_annotated_total defect_annotation_batch sum:defects_annotated verified",
        "georef_runs image_georeferencing_run count passed",
        "camera_calibrations camera_calibration_record count recorded",
        "flight_permissions_granted flight_permission_grant sum:permissions_granted approved",
        "imagery_gigabytes_archived imagery_archive_transfer sum:gigabytes_archived confirmed",
        "classification_accuracy_total panel_defect_classification "
        "sum:classification_accuracy_bp accepted",
        "drone_batteries_rotated drone_battery_rotation sum:batteries_rotated dispatched",
        "shade_images_captured_total aerial_shading_capture sum:shade_images_captured reviewed",
    )
