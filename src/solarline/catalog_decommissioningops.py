"""
Decommissioning operations: Disconnection, dismantling and land restoration return
retired arrays to clean ground.
"""

from __future__ import annotations

from solarline import declarations

ARRAY_DISCONNECTION_RECORD = declarations.site_chain(
    "ops",
    "array_disconnection_record",
    (
        "int:strings_isolated",
        "int:strings_connected",
        "day:isolated_on",
        "text:isolation_permit_ref",
    ),
    ("planned", "confirmed", "closed"),
)

MODULE_DISMANTLING_BATCH = declarations.site_chain(
    "ops",
    "module_dismantling_batch",
    (
        "int:modules_dismantled",
        "int:modules_scheduled",
        "day:dismantled_on",
        "cents:dismantling_cost_cents",
    ),
    ("scheduled", "completed", "closed"),
)

INVERTER_DECOMMISSIONING_RECORD = declarations.site_chain(
    "engineering",
    "inverter_decommissioning_record",
    (
        "int:inverters_deenergised",
        "int:inverters_registered",
        "day:deenergised_on",
        "text:switchgear_ref",
    ),
    ("planned", "verified", "closed"),
)

MOUNTING_POST_EXTRACTION = declarations.site_chain(
    "ops",
    "mounting_post_extraction",
    (
        "int:posts_extracted",
        "int:posts_installed",
        "day:extracted_on",
        "int:steel_tonnes_recovered",
    ),
    ("open", "extracted", "closed"),
)

BURIED_CABLE_RECOVERY = declarations.site_chain(
    "commercial",
    "buried_cable_recovery",
    (
        "int:cable_metres_recovered",
        "int:cable_metres_buried",
        "day:recovered_on",
        "cents:copper_scrap_value_cents",
    ),
    ("open", "recovered", "closed"),
)

LAND_RESTORATION_SURVEY = declarations.site_chain(
    "engineering",
    "land_restoration_survey",
    ("bp:topsoil_cover_bp", "bp:restoration_target_bp", "day:surveyed_on", "int:hectares_restored"),
    ("draft", "accepted", "filed"),
)

SITE_HANDOVER_INSPECTION = declarations.site_chain(
    "ops",
    "site_handover_inspection",
    ("int:defects_closed", "int:defects_raised", "day:due_on", "cents:holdback_cents"),
    ("open", "closed", "archived"),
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

ASBESTOS_SHEET_CLEARANCE = declarations.site_chain(
    "engineering",
    "asbestos_sheet_clearance",
    (
        "int:sheets_removed",
        "int:sheets_identified",
        "day:cleared_on",
        "text:removal_contractor_ref",
    ),
    ("planned", "certified", "closed"),
)

GRID_DISCONNECTION_CERTIFICATE = declarations.site_chain(
    "commercial",
    "grid_disconnection_certificate",
    (
        "int:feeders_disconnected",
        "int:feeders_supplied",
        "day:certified_on",
        "text:network_operator_ref",
    ),
    ("pending", "approved", "filed"),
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
