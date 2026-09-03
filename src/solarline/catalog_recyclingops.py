"""
Recycling operations: Module batches, material recovery and waste manifests keep end-of-
life kit accounted.
"""

from __future__ import annotations

from solarline import declarations

MODULE_RECYCLING_BATCH = declarations.site_chain(
    "ops",
    "module_recycling_batch",
    ("int:modules_recycled", "int:modules_received", "day:processed_on", "cents:gate_cents"),
    ("received", "processed", "closed"),
)

GLASS_RECOVERY_YIELD = declarations.site_chain(
    "engineering",
    "glass_recovery_yield",
    ("bp:yield_bp", "bp:yield_floor_bp", "day:assayed_on", "int:tonnes_glass"),
    ("recorded", "verified", "closed"),
)

ALUMINIUM_FRAME_RECOVERY = declarations.site_chain(
    "ops",
    "aluminium_frame_recovery",
    ("int:frames_recovered", "int:frames_stripped", "day:stripped_on", "int:kg_recovered"),
    ("scheduled", "completed", "closed"),
)

HAZARDOUS_WASTE_MANIFEST = declarations.site_chain(
    "ops",
    "hazardous_waste_manifest",
    ("int:drums_shipped", "int:drums_manifested", "day:shipped_on", "text:manifest_ref"),
    ("draft", "verified", "closed"),
)

PANEL_REUSE_GRADING = declarations.site_chain(
    "engineering",
    "panel_reuse_grading",
    ("int:panels_graded", "int:panels_passed", "day:graded_on", "bp:pass_rate_bp"),
    ("booked", "graded", "closed"),
)

RECYCLING_CONTRACTOR_AUDIT = declarations.site_chain(
    "commercial",
    "recycling_contractor_audit",
    ("bp:diversion_bp", "bp:diversion_target_bp", "day:inspected_on", "text:contractor_ref"),
    ("scheduled", "accepted", "filed"),
)

BATTERY_RECYCLING_SHIPMENT = declarations.site_chain(
    "ops",
    "battery_recycling_shipment",
    ("int:cells_shipped", "int:cells_stored", "day:consigned_on", "enum:route:road|rail"),
    ("packed", "consigned", "closed"),
)

SILICON_RECOVERY_TRIAL = declarations.site_chain(
    "engineering",
    "silicon_recovery_trial",
    ("bp:purity_bp", "bp:purity_floor_bp", "day:trialled_on", "text:lab_ref"),
    ("booked", "reviewed", "closed"),
)

END_OF_LIFE_PROVISION = declarations.site_chain(
    "finance",
    "end_of_life_provision",
    ("cents:provision_cents", "cents:estimated_cents", "day:provided_on", "bp:discount_bp"),
    ("draft", "accepted", "filed"),
)

DECOMMISSIONING_WASTE_PLAN = declarations.site_chain(
    "ops",
    "decommissioning_waste_plan",
    ("int:tonnes_removed", "int:tonnes_planned", "day:due_on", "cents:removal_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    MODULE_RECYCLING_BATCH,
    GLASS_RECOVERY_YIELD,
    ALUMINIUM_FRAME_RECOVERY,
    HAZARDOUS_WASTE_MANIFEST,
    PANEL_REUSE_GRADING,
    RECYCLING_CONTRACTOR_AUDIT,
    BATTERY_RECYCLING_SHIPMENT,
    SILICON_RECOVERY_TRIAL,
    END_OF_LIFE_PROVISION,
    DECOMMISSIONING_WASTE_PLAN,
)
