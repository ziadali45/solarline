"""
Corrosion operations: Coating checks, galvanising audits and rust treatment keep steel
sound.
"""

from __future__ import annotations

from solarline import declarations

COATING_THICKNESS_CHECK = declarations.chain(
    "engineering",
    name="coating_thickness_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:thickness_um",
        "int:minimum_um",
        "day:checked_on",
        "text:gauge_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "thickness_um"),
    summary_fields=("site_id", "thickness_um", "minimum_um", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

RUST_TREATMENT_BATCH = declarations.chain(
    "ops",
    name="rust_treatment_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:posts_treated",
        "int:posts_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "posts_treated"),
    summary_fields=("site_id", "posts_treated", "posts_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

GALVANISING_AUDIT = declarations.chain(
    "engineering",
    name="galvanising_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:samples_passed",
        "int:samples_tested",
        "day:audited_on",
        "text:lab_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "samples_passed"),
    summary_fields=("site_id", "samples_passed", "samples_tested", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

ANODE_REPLACEMENT_RECORD = declarations.chain(
    "ops",
    name="anode_replacement_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:anodes_replaced",
        "int:anodes_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "anodes_replaced"),
    summary_fields=("site_id", "anodes_replaced", "anodes_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

CORROSION_RATE_REVIEW = declarations.chain(
    "engineering",
    name="corrosion_rate_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rate_um_year",
        "int:rate_limit_um_year",
        "day:reviewed_on",
        "text:coupon_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "rate_um_year"),
    summary_fields=("site_id", "rate_um_year", "rate_limit_um_year", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

ENTITIES = (
    COATING_THICKNESS_CHECK,
    RUST_TREATMENT_BATCH,
    GALVANISING_AUDIT,
    ANODE_REPLACEMENT_RECORD,
    CORROSION_RATE_REVIEW,
)
