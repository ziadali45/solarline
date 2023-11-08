"""Returns logistics: RMA shipments and claim assessments.

An approved RMA still has to travel: the shipment record tracks the
faulty unit out and the replacement back, with carrier references
and freight cost.  A claim assessment records the engineering
decision behind a warranty claim -- covered, partly covered or
refused -- with the assessed value stated before money moves.
"""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, integer, ref, text

RMA_SHIPMENT = Entity(
    name="rma_shipment",
    fields=(
        ref("rma_id", "rma"),
        enum("direction", ("outbound", "inbound")),
        text("carrier"),
        text("tracking_reference"),
        day("shipped_on"),
        day("expected_on"),
        cents("freight_cents", minimum=0),
        integer("units", minimum=1),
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

CLAIM_ASSESSMENT = Entity(
    name="claim_assessment",
    fields=(
        ref("warranty_id", "warranty"),
        ref("rma_id", "rma", required=False),
        ref("assessor_id", "staff"),
        day("assessed_on"),
        enum("decision", ("covered", "part_covered", "refused")),
        cents("assessed_value_cents", minimum=0),
        cents("deductible_cents", minimum=0),
        text("rationale"),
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
