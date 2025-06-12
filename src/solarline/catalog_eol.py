"""End of life: decommissioning, recycling and waste transfer.

Panels outlive their consent.  A decommissioning plan states the
tonnage and the restoration day, recycling batches state mass in
and mass recovered, and every load leaving site travels under a
waste transfer note naming the carrier and destination.
"""

from __future__ import annotations

from solarline import declarations

DECOMMISSIONING_PLAN = declarations.seated(
    "engineering",
    name="decommissioning_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("planned_start_on"),
        declarations.day("restoration_due_on"),
        declarations.integer("panel_count", minimum=0),
        declarations.integer("estimated_mass_kg", minimum=0),
        declarations.cents("estimated_cost_cents"),
    ),
    states=("draft", "approved", "in_progress", "completed"),
    transitions={
        "draft": ("approved",),
        "approved": ("in_progress",),
        "in_progress": ("completed",),
        "completed": (),
    },
    readonly_fields=("site_id", "planned_start_on"),
    summary_fields=("site_id", "restoration_due_on", "panel_count"),
)

RECYCLING_BATCH = declarations.seated(
    "ops",
    name="recycling_batch",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("material", ("module", "inverter", "cable", "mounting", "battery")),
        declarations.integer("mass_in_kg", minimum=0),
        declarations.integer("mass_recovered_kg", minimum=0),
        declarations.text("processor"),
        declarations.day("sent_on"),
    ),
    states=("prepared", "in_transit", "processed", "rejected"),
    transitions={
        "prepared": ("in_transit",),
        "in_transit": ("processed", "rejected"),
        "processed": (),
        "rejected": (),
    },
    readonly_fields=("site_id", "material", "sent_on"),
    summary_fields=("site_id", "material", "mass_in_kg", "processor"),
)

WASTE_TRANSFER_NOTE = declarations.seated(
    "ops",
    name="waste_transfer_note",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("note_ref"),
        declarations.text("carrier"),
        declarations.text("destination"),
        declarations.integer("mass_kg", minimum=0),
        declarations.day("collected_on"),
    ),
    states=("issued", "collected", "received"),
    transitions={
        "issued": ("collected",),
        "collected": ("received",),
        "received": (),
    },
    readonly_fields=("site_id", "note_ref"),
    summary_fields=("site_id", "note_ref", "carrier", "mass_kg"),
)

MATERIAL_RECOVERY_RECORD = declarations.seated(
    "finance",
    name="material_recovery_record",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("material", ("aluminium", "copper", "glass", "steel", "silicon")),
        declarations.integer("mass_kg", minimum=0),
        declarations.cents("proceeds_cents"),
        declarations.day("sold_on"),
        declarations.text("buyer"),
    ),
    states=("recorded", "invoiced", "settled"),
    transitions={
        "recorded": ("invoiced",),
        "invoiced": ("settled",),
        "settled": (),
    },
    readonly_fields=("site_id", "material", "sold_on"),
    summary_fields=("site_id", "material", "mass_kg", "proceeds_cents"),
)

ENTITIES = (
    DECOMMISSIONING_PLAN,
    RECYCLING_BATCH,
    WASTE_TRANSFER_NOTE,
    MATERIAL_RECOVERY_RECORD,
)
