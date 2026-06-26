"""
Corrosion operations: Coating checks, galvanising audits and rust treatment keep steel
sound.
"""

from __future__ import annotations

from solarline import declarations

COATING_THICKNESS_CHECK = declarations.site_chain(
    "engineering",
    "coating_thickness_check",
    ("int:thickness_um", "int:minimum_um", "day:checked_on", "text:gauge_ref"),
    ("planned", "verified", "closed"),
)

RUST_TREATMENT_BATCH = declarations.site_chain(
    "ops",
    "rust_treatment_batch",
    ("int:posts_treated", "int:posts_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

GALVANISING_AUDIT = declarations.site_chain(
    "engineering",
    "galvanising_audit",
    ("int:samples_passed", "int:samples_tested", "day:audited_on", "text:lab_ref"),
    ("booked", "passed", "closed"),
)

ANODE_REPLACEMENT_RECORD = declarations.site_chain(
    "ops",
    "anode_replacement_record",
    ("int:anodes_replaced", "int:anodes_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

CORROSION_RATE_REVIEW = declarations.site_chain(
    "engineering",
    "corrosion_rate_review",
    ("int:rate_um_year", "int:rate_limit_um_year", "day:reviewed_on", "text:coupon_ref"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    COATING_THICKNESS_CHECK,
    RUST_TREATMENT_BATCH,
    GALVANISING_AUDIT,
    ANODE_REPLACEMENT_RECORD,
    CORROSION_RATE_REVIEW,
)
