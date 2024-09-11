"""Service contracts: O&M agreements, SLA credits and guarantees.

A contract binds a site to a service tier with stated response and
availability promises. Credits and guarantees are separate records so
a shortfall is priced and audited, never netted silently.
"""

from __future__ import annotations

from solarline import declarations

SERVICE_CONTRACT = declarations.seated(
    "commercial",
    name="service_contract",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.ref("site_id", "site"),
        declarations.enum("tier", ("essential", "standard", "premium", "full_wrap")),
        declarations.cents("annual_fee_cents", minimum=0),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
        declarations.integer("response_hours", minimum=1),
        declarations.bp("availability_target_bp"),
        declarations.integer("included_visits", minimum=0),
        declarations.boolean("auto_renew"),
    ),
    states=("draft", "active", "suspended", "expired", "terminated", "cancelled"),
    transitions={
        "draft": ("active", "cancelled"),
        "active": ("suspended", "expired", "terminated"),
        "suspended": ("active", "terminated"),
        "expired": (),
        "terminated": (),
        "cancelled": (),
    },
    readonly_fields=("customer_id", "site_id"),
    summary_fields=("site_id", "tier", "ends_on"),
)

SLA_CREDIT = declarations.seated(
    "finance",
    name="sla_credit",
    fields=(
        declarations.ref("contract_id", "service_contract"),
        declarations.day("period_start"),
        declarations.day("period_end"),
        declarations.bp("measured_availability_bp"),
        declarations.bp("target_availability_bp"),
        declarations.cents("credit_cents", minimum=0),
        declarations.text("reason"),
    ),
    states=("raised", "approved", "applied", "rejected", "cancelled"),
    transitions={
        "raised": ("approved", "rejected", "cancelled"),
        "approved": ("applied", "cancelled"),
        "applied": (),
        "rejected": (),
        "cancelled": (),
    },
    readonly_fields=("contract_id", "credit_cents"),
    summary_fields=("contract_id", "credit_cents", "period_end"),
)

PERFORMANCE_GUARANTEE = declarations.seated(
    "commercial",
    name="performance_guarantee",
    fields=(
        declarations.ref("contract_id", "service_contract"),
        declarations.integer("guaranteed_yield_wh", minimum=1),
        declarations.integer("measurement_years", minimum=1),
        declarations.bp("shortfall_rate_bp"),
        declarations.cents("cap_cents", minimum=0),
        declarations.day("assessed_on"),
    ),
    states=("promised", "measuring", "met", "shortfall", "settled", "cancelled"),
    transitions={
        "promised": ("measuring", "cancelled"),
        "measuring": ("met", "shortfall"),
        "met": ("settled",),
        "shortfall": ("settled",),
        "settled": (),
        "cancelled": (),
    },
    readonly_fields=("contract_id", "guaranteed_yield_wh"),
    summary_fields=("contract_id", "guaranteed_yield_wh", "assessed_on"),
)

CONTRACT_RENEWAL = declarations.seated(
    "commercial",
    name="contract_renewal",
    fields=(
        declarations.ref("contract_id", "service_contract"),
        declarations.day("offered_on"),
        declarations.day("new_ends_on"),
        declarations.cents("new_annual_fee_cents", minimum=0),
        declarations.bp("uplift_bp"),
        declarations.text("offer_reference", required=False),
    ),
    states=("offered", "accepted", "declined", "expired", "cancelled"),
    transitions={
        "offered": ("accepted", "declined", "expired", "cancelled"),
        "accepted": (),
        "declined": (),
        "expired": (),
        "cancelled": (),
    },
    readonly_fields=("contract_id",),
    summary_fields=("contract_id", "new_ends_on", "new_annual_fee_cents"),
)

ENTITIES = (
    SERVICE_CONTRACT,
    SLA_CREDIT,
    PERFORMANCE_GUARANTEE,
    CONTRACT_RENEWAL,
)
