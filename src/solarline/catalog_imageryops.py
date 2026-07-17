"""
Imagery operations: Drone flights, orthomosaics and defect annotation keep array imagery
current.
"""

from __future__ import annotations

from solarline import declarations

DRONE_SURVEY_FLIGHT = declarations.site_chain(
    "ops",
    "drone_survey_flight",
    ("int:flight_minutes", "int:flight_limit_minutes", "day:flown_on", "text:pilot_ref"),
    ("scheduled", "completed", "closed"),
)

ORTHOMOSAIC_DELIVERY = declarations.site_chain(
    "engineering",
    "orthomosaic_delivery",
    ("int:tiles_delivered", "int:tiles_expected", "day:due_on", "cents:processing_cost_cents"),
    ("open", "delivered", "closed"),
)

DEFECT_ANNOTATION_BATCH = declarations.site_chain(
    "engineering",
    "defect_annotation_batch",
    (
        "int:defects_annotated",
        "int:defects_detected",
        "day:annotated_on",
        "bp:annotation_confidence_bp",
    ),
    ("planned", "verified", "closed"),
)

IMAGE_GEOREFERENCING_RUN = declarations.site_chain(
    "engineering",
    "image_georeferencing_run",
    ("int:georef_error_cm", "int:georef_tolerance_cm", "day:processed_on", "text:datum_ref"),
    ("booked", "passed", "filed"),
)

CAMERA_CALIBRATION_RECORD = declarations.site_chain(
    "engineering",
    "camera_calibration_record",
    (
        "int:lens_drift_units",
        "int:lens_drift_limit",
        "day:calibrated_on",
        "enum:lens_type:wide|thermal|rgb",
    ),
    ("drafted", "recorded", "filed"),
)

FLIGHT_PERMISSION_GRANT = declarations.site_chain(
    "commercial",
    "flight_permission_grant",
    (
        "int:permissions_granted",
        "int:permissions_requested",
        "day:granted_on",
        "text:authority_ref",
    ),
    ("pending", "approved", "filed"),
)

IMAGERY_ARCHIVE_TRANSFER = declarations.site_chain(
    "ops",
    "imagery_archive_transfer",
    (
        "int:gigabytes_archived",
        "int:gigabytes_captured",
        "day:archived_on",
        "cents:storage_cost_cents",
    ),
    ("open", "confirmed", "closed"),
)

PANEL_DEFECT_CLASSIFICATION = declarations.site_chain(
    "engineering",
    "panel_defect_classification",
    (
        "bp:classification_accuracy_bp",
        "bp:accuracy_target_bp",
        "day:classified_on",
        "int:modules_classified",
    ),
    ("draft", "accepted", "filed"),
)

DRONE_BATTERY_ROTATION = declarations.site_chain(
    "ops",
    "drone_battery_rotation",
    ("int:batteries_rotated", "int:batteries_available", "day:rotated_on", "text:charger_ref"),
    ("planned", "dispatched", "closed"),
)

AERIAL_SHADING_CAPTURE = declarations.site_chain(
    "engineering",
    "aerial_shading_capture",
    (
        "int:shade_images_captured",
        "int:shade_images_planned",
        "day:capture_due_on",
        "int:altitude_m",
    ),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    DRONE_SURVEY_FLIGHT,
    ORTHOMOSAIC_DELIVERY,
    DEFECT_ANNOTATION_BATCH,
    IMAGE_GEOREFERENCING_RUN,
    CAMERA_CALIBRATION_RECORD,
    FLIGHT_PERMISSION_GRANT,
    IMAGERY_ARCHIVE_TRANSFER,
    PANEL_DEFECT_CLASSIFICATION,
    DRONE_BATTERY_ROTATION,
    AERIAL_SHADING_CAPTURE,
)
