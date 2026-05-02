"""
Decommissioning operations: Disconnection, dismantling and land restoration return
retired arrays to clean ground.
"""

from __future__ import annotations

from solarline import declarations

ARRAY_DISCONNECTION_RECORD = declarations.chain(
    "ops",
    name="array_disconnection_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:strings_isolated",
        "int:strings_connected",
        "day:isolated_on",
        "text:isolation_permit_ref",
    ),
    states=("planned", "confirmed", "closed"),
    readonly_fields=("site_id", "strings_isolated"),
    summary_fields=("site_id", "strings_isolated", "strings_connected", "isolated_on"),
    unique_fields=("site_id", "isolated_on"),
)

MODULE_DISMANTLING_BATCH = declarations.chain(
    "ops",
    name="module_dismantling_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_dismantled",
        "int:modules_scheduled",
        "day:dismantled_on",
        "cents:dismantling_cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "modules_dismantled"),
    summary_fields=("site_id", "modules_dismantled", "modules_scheduled", "dismantled_on"),
    unique_fields=("site_id", "dismantled_on"),
)

INVERTER_DECOMMISSIONING_RECORD = declarations.chain(
    "engineering",
    name="inverter_decommissioning_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:inverters_deenergised",
        "int:inverters_registered",
        "day:deenergised_on",
        "text:switchgear_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "inverters_deenergised"),
    summary_fields=("site_id", "inverters_deenergised", "inverters_registered", "deenergised_on"),
    unique_fields=("site_id", "deenergised_on"),
)

MOUNTING_POST_EXTRACTION = declarations.chain(
    "ops",
    name="mounting_post_extraction",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:posts_extracted",
        "int:posts_installed",
        "day:extracted_on",
        "int:steel_tonnes_recovered",
    ),
    states=("open", "extracted", "closed"),
    readonly_fields=("site_id", "posts_extracted"),
    summary_fields=("site_id", "posts_extracted", "posts_installed", "extracted_on"),
    unique_fields=("site_id", "extracted_on"),
)

BURIED_CABLE_RECOVERY = declarations.chain(
    "commercial",
    name="buried_cable_recovery",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cable_metres_recovered",
        "int:cable_metres_buried",
        "day:recovered_on",
        "cents:copper_scrap_value_cents",
    ),
    states=("open", "recovered", "closed"),
    readonly_fields=("site_id", "cable_metres_recovered"),
    summary_fields=("site_id", "cable_metres_recovered", "cable_metres_buried", "recovered_on"),
    unique_fields=("site_id", "recovered_on"),
)

LAND_RESTORATION_SURVEY = declarations.chain(
    "engineering",
    name="land_restoration_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:topsoil_cover_bp",
        "bp:restoration_target_bp",
        "day:surveyed_on",
        "int:hectares_restored",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "topsoil_cover_bp"),
    summary_fields=("site_id", "topsoil_cover_bp", "restoration_target_bp", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

SITE_HANDOVER_INSPECTION = declarations.chain(
    "ops",
    name="site_handover_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:defects_closed",
        "int:defects_raised",
        "day:due_on",
        "cents:holdback_cents",
    ),
    states=("open", "closed", "archived"),
    readonly_fields=("site_id", "defects_closed"),
    summary_fields=("site_id", "defects_closed", "defects_raised", "due_on"),
    unique_fields=("site_id", "due_on"),
)

DECOMMISSIONING_BOND_RELEASE = declarations.chain(
    "finance",
    name="decommissioning_bond_release",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:bond_released_cents",
        "cents:bond_held_cents",
        "day:released_on",
        "text:bank_guarantee_ref",
    ),
    states=("pending", "released", "closed"),
    readonly_fields=("customer_id", "bond_released_cents"),
    summary_fields=("customer_id", "bond_released_cents", "bond_held_cents", "released_on"),
    unique_fields=("customer_id", "released_on"),
)

ASBESTOS_SHEET_CLEARANCE = declarations.chain(
    "engineering",
    name="asbestos_sheet_clearance",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:sheets_removed",
        "int:sheets_identified",
        "day:cleared_on",
        "text:removal_contractor_ref",
    ),
    states=("planned", "certified", "closed"),
    readonly_fields=("site_id", "sheets_removed"),
    summary_fields=("site_id", "sheets_removed", "sheets_identified", "cleared_on"),
    unique_fields=("site_id", "cleared_on"),
)

GRID_DISCONNECTION_CERTIFICATE = declarations.chain(
    "commercial",
    name="grid_disconnection_certificate",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:feeders_disconnected",
        "int:feeders_supplied",
        "day:certified_on",
        "text:network_operator_ref",
    ),
    states=("pending", "approved", "filed"),
    readonly_fields=("site_id", "feeders_disconnected"),
    summary_fields=("site_id", "feeders_disconnected", "feeders_supplied", "certified_on"),
    unique_fields=("site_id", "certified_on"),
)

ENTITIES = (
    ARRAY_DISCONNECTION_RECORD,
    MODULE_DISMANTLING_BATCH,
    INVERTER_DECOMMISSIONING_RECORD,
    MOUNTING_POST_EXTRACTION,
    BURIED_CABLE_RECOVERY,
    LAND_RESTORATION_SURVEY,
    SITE_HANDOVER_INSPECTION,
    DECOMMISSIONING_BOND_RELEASE,
    ASBESTOS_SHEET_CLEARANCE,
    GRID_DISCONNECTION_CERTIFICATE,
)
