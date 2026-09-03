"""
Waste operations: Panel recycling, packaging waste and hazardous consignments keep
disposal lawful.
"""

from __future__ import annotations

from solarline import declarations

PANEL_RECYCLING_BATCH = declarations.site_chain(
    "ops",
    "panel_recycling_batch",
    ("int:panels_recycled", "int:panels_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

PACKAGING_WASTE_RECORD = declarations.site_chain(
    "ops",
    "packaging_waste_record",
    ("int:kg_diverted", "int:kg_total", "day:weighed_on", "text:contractor"),
    ("booked", "reviewed", "closed"),
)

HAZARDOUS_CONSIGNMENT_RECORD = declarations.site_chain(
    "ops",
    "hazardous_consignment_record",
    ("int:drums_shipped", "int:drums_due", "day:due_on", "text:carrier_ref"),
    ("scheduled", "completed", "closed"),
)

SPILL_RESPONSE_DRILL = declarations.site_chain(
    "engineering",
    "spill_response_drill",
    ("int:actions_done", "int:actions_required", "day:due_on", "text:lead"),
    ("scheduled", "completed", "closed"),
)

WASTE_TRANSFER_AUDIT = declarations.site_chain(
    "commercial",
    "waste_transfer_audit",
    ("int:notes_checked", "int:notes_missing", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    PANEL_RECYCLING_BATCH,
    PACKAGING_WASTE_RECORD,
    HAZARDOUS_CONSIGNMENT_RECORD,
    SPILL_RESPONSE_DRILL,
    WASTE_TRANSFER_AUDIT,
)
