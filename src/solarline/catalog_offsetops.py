"""
Offset operations: Carbon purchases, certificate retirements and origin transfers keep
claims backed.
"""

from __future__ import annotations

from solarline import declarations

CARBON_OFFSET_PURCHASE = declarations.site_chain(
    "commercial",
    "carbon_offset_purchase",
    ("int:tonnes_bought", "int:tonnes_pledged", "day:bought_on", "cents:purchase_cents"),
    ("draft", "confirmed", "closed"),
)

OFFSET_RETIREMENT_CERTIFICATE = declarations.site_chain(
    "commercial",
    "offset_retirement_certificate",
    ("int:certificates_retired", "int:certificates_due", "day:retired_on", "text:registry_ref"),
    ("issued", "retired", "closed"),
)

RENEWABLE_CERTIFICATE_SALE = declarations.chain(
    "finance",
    name="renewable_certificate_sale",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:certificates_sold",
        "int:certificates_held",
        "day:sold_on",
        "cents:sale_cents",
    ),
    states=("draft", "confirmed", "closed"),
    readonly_fields=("customer_id", "certificates_sold"),
    summary_fields=("customer_id", "certificates_sold", "certificates_held", "sold_on"),
    unique_fields=("customer_id", "sold_on"),
)

EMISSIONS_OFFSET_AUDIT = declarations.site_chain(
    "finance",
    "emissions_offset_audit",
    ("int:emissions_tonnes", "int:offsets_tonnes", "day:verified_on", "bp:offset_coverage_bp"),
    ("booked", "verified", "closed"),
)

GUARANTEE_ORIGIN_TRANSFER = declarations.chain(
    "commercial",
    name="guarantee_origin_transfer",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:mwh_transferred",
        "int:mwh_generated",
        "day:transferred_on",
        "text:scheme_ref",
    ),
    states=("draft", "confirmed", "closed"),
    readonly_fields=("customer_id", "mwh_transferred"),
    summary_fields=("customer_id", "mwh_transferred", "mwh_generated", "transferred_on"),
    unique_fields=("customer_id", "transferred_on"),
)

OFFSET_PROJECT_DILIGENCE = declarations.site_chain(
    "commercial",
    "offset_project_diligence",
    ("bp:quality_bp", "bp:quality_floor_bp", "day:assessed_on", "text:project_ref"),
    ("draft", "accepted", "filed"),
)

BIODIVERSITY_OFFSET_PLAN = declarations.site_chain(
    "engineering",
    "biodiversity_offset_plan",
    ("int:hectares_restored", "int:hectares_required", "day:due_on", "cents:restoration_cents"),
    ("open", "completed", "closed"),
)

CARBON_CREDIT_ISSUANCE = declarations.site_chain(
    "finance",
    "carbon_credit_issuance",
    ("int:credits_issued", "int:credits_verified", "day:issued_on", "cents:credit_cents"),
    ("draft", "issued", "closed"),
)

OFFSET_SHORTFALL_NOTICE = declarations.chain(
    "commercial",
    name="offset_shortfall_notice",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:shortfall_tonnes",
        "int:grace_tonnes",
        "day:served_on",
        "bp:offset_surcharge_bp",
    ),
    states=("issued", "reviewed", "closed"),
    readonly_fields=("customer_id", "shortfall_tonnes"),
    summary_fields=("customer_id", "shortfall_tonnes", "grace_tonnes", "served_on"),
    unique_fields=("customer_id", "served_on"),
)

NET_ZERO_LEDGER_ENTRY = declarations.site_chain(
    "finance",
    "net_zero_ledger_entry",
    ("int:net_tonnes", "int:net_cap_tonnes", "day:booked_on", "text:ledger_ref"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    CARBON_OFFSET_PURCHASE,
    OFFSET_RETIREMENT_CERTIFICATE,
    RENEWABLE_CERTIFICATE_SALE,
    EMISSIONS_OFFSET_AUDIT,
    GUARANTEE_ORIGIN_TRANSFER,
    OFFSET_PROJECT_DILIGENCE,
    BIODIVERSITY_OFFSET_PLAN,
    CARBON_CREDIT_ISSUANCE,
    OFFSET_SHORTFALL_NOTICE,
    NET_ZERO_LEDGER_ENTRY,
)
