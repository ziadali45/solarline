"""Service contracts: O&M agreements, SLA credits and guarantees.

A contract binds a site to a service tier with stated response and
availability promises. Credits and guarantees are separate records so
a shortfall is priced and audited, never netted silently.
"""

from __future__ import annotations

from solarline.declarations import boolean, bp, cents, day, enum, integer, ref, seated, text

SERVICE_CONTRACT = seated(
    "commercial",
    name="service_contract",
    fields=(
        ref("customer_id", "customer"),
        ref("site_id", "site"),
        enum("tier", ("essential", "standard", "premium", "full_wrap")),
        cents("annual_fee_cents", minimum=0),
        day("starts_on"),
        day("ends_on"),
        integer("response_hours", minimum=1),
        bp("availability_target_bp"),
        integer("included_visits", minimum=0),
        boolean("auto_renew"),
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

SLA_CREDIT = seated(
    "finance",
    name="sla_credit",
    fields=(
        ref("contract_id", "service_contract"),
        day("period_start"),
        day("period_end"),
        bp("measured_availability_bp"),
        bp("target_availability_bp"),
        cents("credit_cents", minimum=0),
        text("reason"),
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

PERFORMANCE_GUARANTEE = seated(
    "commercial",
    name="performance_guarantee",
    fields=(
        ref("contract_id", "service_contract"),
        integer("guaranteed_yield_wh", minimum=1),
        integer("measurement_years", minimum=1),
        bp("shortfall_rate_bp"),
        cents("cap_cents", minimum=0),
        day("assessed_on"),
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

CONTRACT_RENEWAL = seated(
    "commercial",
    name="contract_renewal",
    fields=(
        ref("contract_id", "service_contract"),
        day("offered_on"),
        day("new_ends_on"),
        cents("new_annual_fee_cents", minimum=0),
        bp("uplift_bp"),
        text("offer_reference", required=False),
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
