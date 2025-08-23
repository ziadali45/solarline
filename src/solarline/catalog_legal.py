"""
Legal matters: Disputes, settlements, limitation deadlines and formal notices are
diarised before rights expire.
"""

from __future__ import annotations

from solarline import declarations

CONTRACT_DISPUTE = declarations.chain(
    "commercial",
    name="contract_dispute",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.day("raised_on"),
        declarations.cents("amount_cents", minimum=0),
        declarations.enum("grounds", ("payment", "delay", "quality", "scope")),
        declarations.day("due_on"),
    ),
    states=("open", "negotiating", "settled", "litigated"),
    readonly_fields=("customer_id", "raised_on"),
    summary_fields=("customer_id", "raised_on", "amount_cents", "grounds"),
    unique_fields=("customer_id", "raised_on", "grounds"),
)

SETTLEMENT_AGREEMENT = declarations.chain(
    "commercial",
    name="settlement_agreement",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.cents("settlement_cents", minimum=0),
        declarations.cents("claimed_cents", minimum=0),
        declarations.day("signed_on"),
        declarations.integer("instalments", minimum=0),
    ),
    states=("draft", "signed", "performed", "breached"),
    readonly_fields=("customer_id", "settlement_cents"),
    summary_fields=("customer_id", "settlement_cents", "claimed_cents", "signed_on"),
    unique_fields=("customer_id", "signed_on"),
)

LIMITATION_DEADLINE = declarations.chain(
    "commercial",
    name="limitation_deadline",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.text("matter_ref"),
        declarations.day("accrued_on"),
        declarations.day("expires_on"),
        declarations.text("owner"),
    ),
    states=("tracked", "protected", "expired"),
    readonly_fields=("customer_id", "matter_ref"),
    summary_fields=("customer_id", "matter_ref", "accrued_on", "expires_on"),
    unique_fields=("matter_ref",),
)

LEGAL_NOTICE = declarations.chain(
    "commercial",
    name="legal_notice",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.enum("kind", ("breach", "termination", "payment", "access")),
        declarations.day("served_on"),
        declarations.integer("cure_days", minimum=0),
        declarations.day("cure_by_on"),
    ),
    states=("draft", "served", "cured", "escalated"),
    readonly_fields=("customer_id", "kind"),
    summary_fields=("customer_id", "kind", "served_on", "cure_days"),
    unique_fields=("customer_id", "kind", "served_on"),
)

ENTITIES = (CONTRACT_DISPUTE, SETTLEMENT_AGREEMENT, LIMITATION_DEADLINE, LEGAL_NOTICE)
