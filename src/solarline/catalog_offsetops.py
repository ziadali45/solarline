"""
Offset operations: Carbon purchases, certificate retirements and origin transfers keep
claims backed.
"""

from __future__ import annotations

from solarline import declarations

CARBON_OFFSET_PURCHASE = declarations.chain(
    "commercial",
    name="carbon_offset_purchase",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:tonnes_bought",
        "int:tonnes_pledged",
        "day:bought_on",
        "cents:purchase_cents",
    ),
    states=("draft", "confirmed", "closed"),
    readonly_fields=("site_id", "tonnes_bought"),
    summary_fields=("site_id", "tonnes_bought", "tonnes_pledged", "bought_on"),
    unique_fields=("site_id", "bought_on"),
)

OFFSET_RETIREMENT_CERTIFICATE = declarations.chain(
    "commercial",
    name="offset_retirement_certificate",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:certificates_retired",
        "int:certificates_due",
        "day:retired_on",
        "text:registry_ref",
    ),
    states=("issued", "retired", "closed"),
    readonly_fields=("site_id", "certificates_retired"),
    summary_fields=("site_id", "certificates_retired", "certificates_due", "retired_on"),
    unique_fields=("site_id", "retired_on"),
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

EMISSIONS_OFFSET_AUDIT = declarations.chain(
    "finance",
    name="emissions_offset_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:emissions_tonnes",
        "int:offsets_tonnes",
        "day:verified_on",
        "bp:offset_coverage_bp",
    ),
    states=("booked", "verified", "closed"),
    readonly_fields=("site_id", "emissions_tonnes"),
    summary_fields=("site_id", "emissions_tonnes", "offsets_tonnes", "verified_on"),
    unique_fields=("site_id", "verified_on"),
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

OFFSET_PROJECT_DILIGENCE = declarations.chain(
    "commercial",
    name="offset_project_diligence",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:quality_bp",
        "bp:quality_floor_bp",
        "day:assessed_on",
        "text:project_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "quality_bp"),
    summary_fields=("site_id", "quality_bp", "quality_floor_bp", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

BIODIVERSITY_OFFSET_PLAN = declarations.chain(
    "engineering",
    name="biodiversity_offset_plan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:hectares_restored",
        "int:hectares_required",
        "day:due_on",
        "cents:restoration_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "hectares_restored"),
    summary_fields=("site_id", "hectares_restored", "hectares_required", "due_on"),
    unique_fields=("site_id", "due_on"),
)

CARBON_CREDIT_ISSUANCE = declarations.chain(
    "finance",
    name="carbon_credit_issuance",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:credits_issued",
        "int:credits_verified",
        "day:issued_on",
        "cents:credit_cents",
    ),
    states=("draft", "issued", "closed"),
    readonly_fields=("site_id", "credits_issued"),
    summary_fields=("site_id", "credits_issued", "credits_verified", "issued_on"),
    unique_fields=("site_id", "issued_on"),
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

NET_ZERO_LEDGER_ENTRY = declarations.chain(
    "finance",
    name="net_zero_ledger_entry",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:net_tonnes",
        "int:net_cap_tonnes",
        "day:booked_on",
        "text:ledger_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "net_tonnes"),
    summary_fields=("site_id", "net_tonnes", "net_cap_tonnes", "booked_on"),
    unique_fields=("site_id", "booked_on"),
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
