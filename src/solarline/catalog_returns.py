"""Returns logistics: RMA shipments and claim assessments.

An approved RMA still has to travel: the shipment record tracks the
faulty unit out and the replacement back, with carrier references
and freight cost.  A claim assessment records the engineering
decision behind a warranty claim -- covered, partly covered or
refused -- with the assessed value stated before money moves.
"""

from __future__ import annotations

from solarline import declarations

RMA_SHIPMENT = declarations.Entity(
    name="rma_shipment",
    fields=(
        declarations.ref("rma_id", "rma"),
        declarations.enum("direction", ("outbound", "inbound")),
        declarations.text("carrier"),
        declarations.text("tracking_reference"),
        declarations.day("shipped_on"),
        declarations.day("expected_on"),
        declarations.cents("freight_cents", minimum=0),
        declarations.integer("units", minimum=1),
    ),
    states=("booked", "in_transit", "delivered", "lost", "returned"),
    transitions={
        "booked": ("in_transit", "returned"),
        "in_transit": ("delivered", "lost", "returned"),
        "delivered": (),
        "lost": ("returned",),
        "returned": (),
    },
    readonly_fields=("rma_id", "direction"),
    summary_fields=("rma_id", "direction", "carrier", "expected_on"),
)

CLAIM_ASSESSMENT = declarations.Entity(
    name="claim_assessment",
    fields=(
        declarations.ref("warranty_id", "warranty"),
        declarations.ref("rma_id", "rma", required=False),
        declarations.ref("assessor_id", "staff"),
        declarations.day("assessed_on"),
        declarations.enum("decision", ("covered", "part_covered", "refused")),
        declarations.cents("assessed_value_cents", minimum=0),
        declarations.cents("deductible_cents", minimum=0),
        declarations.text("rationale"),
    ),
    states=("draft", "issued", "disputed", "settled", "withdrawn"),
    transitions={
        "draft": ("issued", "withdrawn"),
        "issued": ("disputed", "settled", "withdrawn"),
        "disputed": ("issued", "settled", "withdrawn"),
        "settled": (),
        "withdrawn": (),
    },
    readonly_fields=("warranty_id",),
    summary_fields=("warranty_id", "decision", "assessed_value_cents"),
)

ENTITIES = (RMA_SHIPMENT, CLAIM_ASSESSMENT)
