"""
Imagery operations workflows: Drone flights, orthomosaics and defect annotation keep
array imagery current.
"""

from __future__ import annotations

from solarline import workflow

complete_drone_survey_flight = workflow.gate(
    "ops.manage",
    "drone_survey_flight",
    "scheduled",
    "completed",
    lambda row: int(row["flight_minutes"]) > int(row["flight_limit_minutes"]),
    "drone_flight_over_limit",
    "drone flight minutes above the limit",
)

deliver_orthomosaic_delivery = workflow.gate(
    "engineering.manage",
    "orthomosaic_delivery",
    "open",
    "delivered",
    lambda row: int(row["tiles_delivered"]) < int(row["tiles_expected"]),
    "orthomosaic_tiles_short",
    "orthomosaic tiles delivered below tiles expected",
)

verify_defect_annotation_batch = workflow.gate(
    "engineering.manage",
    "defect_annotation_batch",
    "planned",
    "verified",
    lambda row: int(row["defects_annotated"]) < int(row["defects_detected"]),
    "annotation_batch_short",
    "defects annotated below defects detected",
)

pass_image_georeferencing_run = workflow.gate(
    "engineering.manage",
    "image_georeferencing_run",
    "booked",
    "passed",
    lambda row: int(row["georef_error_cm"]) > int(row["georef_tolerance_cm"]),
    "georef_error_over",
    "georeferencing error above tolerance",
)

record_camera_calibration_record = workflow.gate(
    "engineering.manage",
    "camera_calibration_record",
    "drafted",
    "recorded",
    lambda row: int(row["lens_drift_units"]) > int(row["lens_drift_limit"]),
    "lens_drift_over",
    "camera lens drift above the limit",
)

approve_flight_permission_grant = workflow.gate(
    "commercial.manage",
    "flight_permission_grant",
    "pending",
    "approved",
    lambda row: int(row["permissions_granted"]) < int(row["permissions_requested"]),
    "flight_permissions_short",
    "flight permissions granted below those requested",
)

confirm_imagery_archive_transfer = workflow.gate(
    "ops.manage",
    "imagery_archive_transfer",
    "open",
    "confirmed",
    lambda row: int(row["gigabytes_archived"]) < int(row["gigabytes_captured"]),
    "imagery_archive_short",
    "gigabytes archived below gigabytes captured",
)

accept_panel_defect_classification = workflow.gate(
    "engineering.manage",
    "panel_defect_classification",
    "draft",
    "accepted",
    lambda row: int(row["classification_accuracy_bp"]) < int(row["accuracy_target_bp"]),
    "classification_accuracy_short",
    "defect classification accuracy below target",
)

dispatch_drone_battery_rotation = workflow.gate(
    "ops.manage",
    "drone_battery_rotation",
    "planned",
    "dispatched",
    lambda row: int(row["batteries_rotated"]) > int(row["batteries_available"]),
    "battery_rotation_over",
    "drone batteries rotated above batteries available",
)

review_aerial_shading_capture = workflow.gate(
    "engineering.manage",
    "aerial_shading_capture",
    "booked",
    "reviewed",
    lambda row: int(row["shade_images_captured"]) < int(row["shade_images_planned"]),
    "shading_capture_short",
    "shading images captured below images planned",
)
