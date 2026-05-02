"""Imagery operations workflows: Drone flights, orthomosaics and defect annotation keep
array imagery current."""

from __future__ import annotations

from solarline import workflow

complete_drone_survey_flight = workflow.field_gate(
    "ops.manage drone_survey_flight scheduled completed flight_minutes > "
    "flight_limit_minutes drone_flight_over_limit|drone flight minutes above the "
    "limit"
)

deliver_orthomosaic_delivery = workflow.field_gate(
    "engineering.manage orthomosaic_delivery open delivered tiles_delivered < "
    "tiles_expected orthomosaic_tiles_short|orthomosaic tiles delivered below "
    "tiles expected"
)

verify_defect_annotation_batch = workflow.field_gate(
    "engineering.manage defect_annotation_batch planned verified "
    "defects_annotated < defects_detected annotation_batch_short|defects "
    "annotated below defects detected"
)

pass_image_georeferencing_run = workflow.field_gate(
    "engineering.manage image_georeferencing_run booked passed georef_error_cm > "
    "georef_tolerance_cm georef_error_over|georeferencing error above tolerance"
)

record_camera_calibration_record = workflow.field_gate(
    "engineering.manage camera_calibration_record drafted recorded "
    "lens_drift_units > lens_drift_limit lens_drift_over|camera lens drift above "
    "the limit"
)

approve_flight_permission_grant = workflow.field_gate(
    "commercial.manage flight_permission_grant pending approved "
    "permissions_granted < permissions_requested flight_permissions_short|flight "
    "permissions granted below those requested"
)

confirm_imagery_archive_transfer = workflow.field_gate(
    "ops.manage imagery_archive_transfer open confirmed gigabytes_archived < "
    "gigabytes_captured imagery_archive_short|gigabytes archived below gigabytes "
    "captured"
)

accept_panel_defect_classification = workflow.field_gate(
    "engineering.manage panel_defect_classification draft accepted "
    "classification_accuracy_bp < accuracy_target_bp "
    "classification_accuracy_short|defect classification accuracy below target"
)

dispatch_drone_battery_rotation = workflow.field_gate(
    "ops.manage drone_battery_rotation planned dispatched batteries_rotated > "
    "batteries_available battery_rotation_over|drone batteries rotated above "
    "batteries available"
)

review_aerial_shading_capture = workflow.field_gate(
    "engineering.manage aerial_shading_capture booked reviewed "
    "shade_images_captured < shade_images_planned shading_capture_short|shading "
    "images captured below images planned"
)
