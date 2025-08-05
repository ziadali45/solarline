"""
Carbon accounting: Avoided emissions are claimed only from metered generation, and
embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import declarations

CARBON_INVENTORY = declarations.chain(
    "engineering",
    name="carbon_inventory",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("year", minimum=0),
        declarations.integer("scope1_kg", minimum=0),
        declarations.integer("scope2_kg", minimum=0),
        declarations.integer("scope3_kg", minimum=0),
    ),
    states=("draft", "verified", "published"),
    readonly_fields=("site_id", "year"),
    summary_fields=("site_id", "year", "scope1_kg", "scope2_kg"),
    unique_fields=("site_id", "year"),
)

EMBODIED_CARBON_RECORD = declarations.chain(
    "engineering",
    name="embodied_carbon_record",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("batch_ref"),
        declarations.integer("module_count", minimum=0),
        declarations.integer("kg_per_module", minimum=0),
        declarations.integer("declared_total_kg", minimum=0),
    ),
    states=("declared", "checked", "accepted"),
    readonly_fields=("site_id", "batch_ref"),
    summary_fields=("site_id", "batch_ref", "module_count", "kg_per_module"),
    unique_fields=("batch_ref",),
)

OFFSET_RETIREMENT = declarations.chain(
    "commercial",
    name="offset_retirement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("registry_ref"),
        declarations.integer("tonnes", minimum=0),
        declarations.day("retired_on"),
        declarations.text("beneficiary"),
    ),
    states=("purchased", "retired", "cancelled"),
    readonly_fields=("site_id", "registry_ref"),
    summary_fields=("site_id", "registry_ref", "tonnes", "retired_on"),
    unique_fields=("registry_ref",),
)

AVOIDED_EMISSIONS_STATEMENT = declarations.chain(
    "engineering",
    name="avoided_emissions_statement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("period_start"),
        declarations.integer("generation_mwh", minimum=0),
        declarations.integer("grid_factor_kg_per_mwh", minimum=0),
        declarations.integer("avoided_kg", minimum=0),
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "period_start"),
    summary_fields=("site_id", "period_start", "generation_mwh", "grid_factor_kg_per_mwh"),
    unique_fields=("site_id", "period_start"),
)

ENTITIES = (
    CARBON_INVENTORY,
    EMBODIED_CARBON_RECORD,
    OFFSET_RETIREMENT,
    AVOIDED_EMISSIONS_STATEMENT,
)
