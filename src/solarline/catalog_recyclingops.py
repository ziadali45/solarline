"""
Recycling operations: Module batches, material recovery and waste manifests keep end-of-
life kit accounted.
"""

from __future__ import annotations

from solarline import declarations

MODULE_RECYCLING_BATCH = declarations.chain(
    "ops",
    name="module_recycling_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_recycled",
        "int:modules_received",
        "day:processed_on",
        "cents:gate_cents",
    ),
    states=("received", "processed", "closed"),
    readonly_fields=("site_id", "modules_recycled"),
    summary_fields=("site_id", "modules_recycled", "modules_received", "processed_on"),
    unique_fields=("site_id", "processed_on"),
)

GLASS_RECOVERY_YIELD = declarations.chain(
    "engineering",
    name="glass_recovery_yield",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:yield_bp",
        "bp:yield_floor_bp",
        "day:assayed_on",
        "int:tonnes_glass",
    ),
    states=("recorded", "verified", "closed"),
    readonly_fields=("site_id", "yield_bp"),
    summary_fields=("site_id", "yield_bp", "yield_floor_bp", "assayed_on"),
    unique_fields=("site_id", "assayed_on"),
)

ALUMINIUM_FRAME_RECOVERY = declarations.chain(
    "ops",
    name="aluminium_frame_recovery",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:frames_recovered",
        "int:frames_stripped",
        "day:stripped_on",
        "int:kg_recovered",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "frames_recovered"),
    summary_fields=("site_id", "frames_recovered", "frames_stripped", "stripped_on"),
    unique_fields=("site_id", "stripped_on"),
)

HAZARDOUS_WASTE_MANIFEST = declarations.chain(
    "ops",
    name="hazardous_waste_manifest",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:drums_shipped",
        "int:drums_manifested",
        "day:shipped_on",
        "text:manifest_ref",
    ),
    states=("draft", "verified", "closed"),
    readonly_fields=("site_id", "drums_shipped"),
    summary_fields=("site_id", "drums_shipped", "drums_manifested", "shipped_on"),
    unique_fields=("site_id", "shipped_on"),
)

PANEL_REUSE_GRADING = declarations.chain(
    "engineering",
    name="panel_reuse_grading",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:panels_graded",
        "int:panels_passed",
        "day:graded_on",
        "bp:pass_rate_bp",
    ),
    states=("booked", "graded", "closed"),
    readonly_fields=("site_id", "panels_graded"),
    summary_fields=("site_id", "panels_graded", "panels_passed", "graded_on"),
    unique_fields=("site_id", "graded_on"),
)

RECYCLING_CONTRACTOR_AUDIT = declarations.chain(
    "commercial",
    name="recycling_contractor_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:diversion_bp",
        "bp:diversion_target_bp",
        "day:inspected_on",
        "text:contractor_ref",
    ),
    states=("scheduled", "accepted", "filed"),
    readonly_fields=("site_id", "diversion_bp"),
    summary_fields=("site_id", "diversion_bp", "diversion_target_bp", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

BATTERY_RECYCLING_SHIPMENT = declarations.chain(
    "ops",
    name="battery_recycling_shipment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cells_shipped",
        "int:cells_stored",
        "day:consigned_on",
        "enum:route:road|rail",
    ),
    states=("packed", "consigned", "closed"),
    readonly_fields=("site_id", "cells_shipped"),
    summary_fields=("site_id", "cells_shipped", "cells_stored", "consigned_on"),
    unique_fields=("site_id", "consigned_on"),
)

SILICON_RECOVERY_TRIAL = declarations.chain(
    "engineering",
    name="silicon_recovery_trial",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:purity_bp",
        "bp:purity_floor_bp",
        "day:trialled_on",
        "text:lab_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "purity_bp"),
    summary_fields=("site_id", "purity_bp", "purity_floor_bp", "trialled_on"),
    unique_fields=("site_id", "trialled_on"),
)

END_OF_LIFE_PROVISION = declarations.chain(
    "finance",
    name="end_of_life_provision",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "cents:provision_cents",
        "cents:estimated_cents",
        "day:provided_on",
        "bp:discount_bp",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "provision_cents"),
    summary_fields=("site_id", "provision_cents", "estimated_cents", "provided_on"),
    unique_fields=("site_id", "provided_on"),
)

DECOMMISSIONING_WASTE_PLAN = declarations.chain(
    "ops",
    name="decommissioning_waste_plan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:tonnes_removed",
        "int:tonnes_planned",
        "day:due_on",
        "cents:removal_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "tonnes_removed"),
    summary_fields=("site_id", "tonnes_removed", "tonnes_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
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
