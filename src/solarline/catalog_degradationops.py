"""
Degradation operations: Degradation rate reviews, light induced loss checks and warranty
claims keep output priced.
"""

from __future__ import annotations

from solarline import declarations

DEGRADATION_RATE_REVIEW = declarations.site_chain(
    "engineering",
    "degradation_rate_review",
    ("bp:rate_bp", "bp:rate_limit_bp", "day:reviewed_on", "int:array_years"),
    ("draft", "accepted", "filed"),
)

LIGHT_INDUCED_LOSS_CHECK = declarations.site_chain(
    "engineering",
    "light_induced_loss_check",
    ("bp:loss_bp", "bp:loss_limit_bp", "day:checked_on", "text:method"),
    ("planned", "verified", "closed"),
)

POTENTIAL_INDUCED_REVIEW = declarations.site_chain(
    "engineering",
    "potential_induced_review",
    ("bp:pid_bp", "bp:pid_limit_bp", "day:reviewed_on", "text:lab_ref"),
    ("draft", "accepted", "filed"),
)

OUTPUT_WARRANTY_CLAIM = declarations.site_chain(
    "commercial",
    "output_warranty_claim",
    ("int:claim_kwh", "int:shortfall_kwh", "day:due_on", "cents:claim_cents"),
    ("open", "settled", "closed"),
)

MODULE_AGEING_SAMPLE = declarations.site_chain(
    "engineering",
    "module_ageing_sample",
    ("int:samples_tested", "int:samples_failed", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    DEGRADATION_RATE_REVIEW,
    LIGHT_INDUCED_LOSS_CHECK,
    POTENTIAL_INDUCED_REVIEW,
    OUTPUT_WARRANTY_CLAIM,
    MODULE_AGEING_SAMPLE,
)
