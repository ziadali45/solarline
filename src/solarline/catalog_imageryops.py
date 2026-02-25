"""
Imagery operations: Drone flights, orthomosaics and defect annotation keep array imagery
current.
"""

from __future__ import annotations

from solarline import declarations

DRONE_SURVEY_FLIGHT = declarations.chain(
    "ops",
    name="drone_survey_flight",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:flight_minutes",
        "int:flight_limit_minutes",
        "day:flown_on",
        "text:pilot_ref",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "flight_minutes"),
    summary_fields=("site_id", "flight_minutes", "flight_limit_minutes", "flown_on"),
    unique_fields=("site_id", "flown_on"),
)

ORTHOMOSAIC_DELIVERY = declarations.chain(
    "engineering",
    name="orthomosaic_delivery",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:tiles_delivered",
        "int:tiles_expected",
        "day:due_on",
        "cents:processing_cost_cents",
    ),
    states=("open", "delivered", "closed"),
    readonly_fields=("site_id", "tiles_delivered"),
    summary_fields=("site_id", "tiles_delivered", "tiles_expected", "due_on"),
    unique_fields=("site_id", "due_on"),
)

DEFECT_ANNOTATION_BATCH = declarations.chain(
    "engineering",
    name="defect_annotation_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:defects_annotated",
        "int:defects_detected",
        "day:annotated_on",
        "bp:annotation_confidence_bp",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "defects_annotated"),
    summary_fields=("site_id", "defects_annotated", "defects_detected", "annotated_on"),
    unique_fields=("site_id", "annotated_on"),
)

IMAGE_GEOREFERENCING_RUN = declarations.chain(
    "engineering",
    name="image_georeferencing_run",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:georef_error_cm",
        "int:georef_tolerance_cm",
        "day:processed_on",
        "text:datum_ref",
    ),
    states=("booked", "passed", "filed"),
    readonly_fields=("site_id", "georef_error_cm"),
    summary_fields=("site_id", "georef_error_cm", "georef_tolerance_cm", "processed_on"),
    unique_fields=("site_id", "processed_on"),
)

CAMERA_CALIBRATION_RECORD = declarations.chain(
    "engineering",
    name="camera_calibration_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:lens_drift_units",
        "int:lens_drift_limit",
        "day:calibrated_on",
        "enum:lens_type:wide|thermal|rgb",
    ),
    states=("drafted", "recorded", "filed"),
    readonly_fields=("site_id", "lens_drift_units"),
    summary_fields=("site_id", "lens_drift_units", "lens_drift_limit", "calibrated_on"),
    unique_fields=("site_id", "calibrated_on"),
)

FLIGHT_PERMISSION_GRANT = declarations.chain(
    "commercial",
    name="flight_permission_grant",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:permissions_granted",
        "int:permissions_requested",
        "day:granted_on",
        "text:authority_ref",
    ),
    states=("pending", "approved", "filed"),
    readonly_fields=("site_id", "permissions_granted"),
    summary_fields=("site_id", "permissions_granted", "permissions_requested", "granted_on"),
    unique_fields=("site_id", "granted_on"),
)

IMAGERY_ARCHIVE_TRANSFER = declarations.chain(
    "ops",
    name="imagery_archive_transfer",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:gigabytes_archived",
        "int:gigabytes_captured",
        "day:archived_on",
        "cents:storage_cost_cents",
    ),
    states=("open", "confirmed", "closed"),
    readonly_fields=("site_id", "gigabytes_archived"),
    summary_fields=("site_id", "gigabytes_archived", "gigabytes_captured", "archived_on"),
    unique_fields=("site_id", "archived_on"),
)

PANEL_DEFECT_CLASSIFICATION = declarations.chain(
    "engineering",
    name="panel_defect_classification",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:classification_accuracy_bp",
        "bp:accuracy_target_bp",
        "day:classified_on",
        "int:modules_classified",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "classification_accuracy_bp"),
    summary_fields=("site_id", "classification_accuracy_bp", "accuracy_target_bp", "classified_on"),
    unique_fields=("site_id", "classified_on"),
)

DRONE_BATTERY_ROTATION = declarations.chain(
    "ops",
    name="drone_battery_rotation",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:batteries_rotated",
        "int:batteries_available",
        "day:rotated_on",
        "text:charger_ref",
    ),
    states=("planned", "dispatched", "closed"),
    readonly_fields=("site_id", "batteries_rotated"),
    summary_fields=("site_id", "batteries_rotated", "batteries_available", "rotated_on"),
    unique_fields=("site_id", "rotated_on"),
)

AERIAL_SHADING_CAPTURE = declarations.chain(
    "engineering",
    name="aerial_shading_capture",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:shade_images_captured",
        "int:shade_images_planned",
        "day:capture_due_on",
        "int:altitude_m",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "shade_images_captured"),
    summary_fields=("site_id", "shade_images_captured", "shade_images_planned", "capture_due_on"),
    unique_fields=("site_id", "capture_due_on"),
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
