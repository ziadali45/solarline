"""Insurance cover: policies, endorsements, claims and payments.

A solar asset is insured against storm, theft, liability and lost
export revenue, and the cover only counts if the policy was live
on the incident day and the claim was notified in time.  Sums
insured, deductibles, reserves and payments are exact cents; an
endorsement that changes a limit states the new limit rather than
a delta nobody can audit later.
"""

from __future__ import annotations

from solarline import declarations

INSURANCE_POLICY = declarations.seated(
    "finance",
    name="insurance_policy",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("insurer"),
        declarations.text("policy_number"),
        declarations.enum(
            "cover_kind",
            ("property", "liability", "business_interruption", "construction"),
        ),
        declarations.cents("sum_insured_cents", minimum=0),
        declarations.cents("deductible_cents", minimum=0),
        declarations.cents("premium_cents", minimum=0),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
    ),
    states=("draft", "active", "lapsed", "cancelled"),
    transitions={
        "draft": ("active", "cancelled"),
        "active": ("lapsed", "cancelled"),
        "lapsed": (),
        "cancelled": (),
    },
    readonly_fields=("site_id", "insurer", "policy_number", "starts_on"),
    summary_fields=("site_id", "insurer", "policy_number", "cover_kind", "ends_on"),
)

POLICY_ENDORSEMENT = declarations.seated(
    "finance",
    name="policy_endorsement",
    fields=(
        declarations.ref("policy_id", "insurance_policy"),
        declarations.enum(
            "kind",
            ("limit_change", "deductible_change", "extension", "exclusion"),
        ),
        declarations.day("effective_on"),
        declarations.cents("premium_delta_cents"),
        declarations.cents("new_sum_insured_cents", required=False, minimum=0),
        declarations.text("summary"),
    ),
    states=("drafted", "agreed", "applied", "rejected"),
    transitions={
        "drafted": ("agreed", "rejected"),
        "agreed": ("applied",),
        "applied": (),
        "rejected": (),
    },
    readonly_fields=("policy_id", "kind", "effective_on"),
    summary_fields=("policy_id", "kind", "effective_on"),
)

CLAIM_NOTICE = declarations.seated(
    "finance",
    name="claim_notice",
    fields=(
        declarations.ref("policy_id", "insurance_policy"),
        declarations.day("incident_on"),
        declarations.day("notified_on"),
        declarations.cents("reserve_cents", minimum=0),
        declarations.text("description"),
    ),
    states=(
        "notified",
        "acknowledged",
        "investigating",
        "settled",
        "rejected",
        "withdrawn",
    ),
    transitions={
        "notified": ("acknowledged", "rejected", "withdrawn"),
        "acknowledged": ("investigating", "rejected", "withdrawn"),
        "investigating": ("settled", "rejected", "withdrawn"),
        "settled": (),
        "rejected": (),
        "withdrawn": (),
    },
    readonly_fields=("policy_id", "incident_on", "notified_on"),
    summary_fields=("policy_id", "incident_on", "reserve_cents"),
)

CLAIM_PAYMENT = declarations.seated(
    "finance",
    name="claim_payment",
    fields=(
        declarations.ref("claim_id", "claim_notice"),
        declarations.enum("kind", ("interim", "final", "recovery")),
        declarations.cents("amount_cents", minimum=0),
        declarations.day("paid_on", required=False),
    ),
    states=("approved", "paid", "reversed"),
    transitions={
        "approved": ("paid", "reversed"),
        "paid": ("reversed",),
        "reversed": (),
    },
    readonly_fields=("claim_id", "kind"),
    summary_fields=("claim_id", "kind", "amount_cents"),
)

ENTITIES = (INSURANCE_POLICY, POLICY_ENDORSEMENT, CLAIM_NOTICE, CLAIM_PAYMENT)
