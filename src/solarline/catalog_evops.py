"""
Charging operations: Charger uptime, session disputes, roaming settlements and load
management keep charging revenue collectable.
"""

from __future__ import annotations

from solarline import declarations

CHARGER_UPTIME_RECORD = declarations.chain(
    "ops",
    name="charger_uptime_record",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:recorded_on", "bp:uptime_bp", "bp:target_bp", "int:faults"
    ),
    states=("recorded", "reviewed", "closed"),
    readonly_fields=("site_id", "recorded_on"),
    summary_fields=("site_id", "recorded_on", "uptime_bp", "target_bp"),
    unique_fields=("site_id", "recorded_on"),
)

SESSION_DISPUTE = declarations.chain(
    "commercial",
    name="session_dispute",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:charged_cents",
        "cents:correct_cents",
        "day:raised_on",
        "text:reason",
    ),
    states=("open", "resolved", "closed"),
    readonly_fields=("customer_id", "charged_cents"),
    summary_fields=("customer_id", "charged_cents", "correct_cents", "raised_on"),
    unique_fields=("customer_id", "raised_on", "reason"),
)

ROAMING_SETTLEMENT = declarations.chain(
    "finance",
    name="roaming_settlement",
    fields=declarations.field_spec(
        "text:partner", "cents:gross_cents", "bp:fee_bp", "cents:net_cents", "day:period_end_on"
    ),
    states=("draft", "agreed", "paid"),
    readonly_fields=("partner", "gross_cents"),
    summary_fields=("partner", "gross_cents", "fee_bp", "net_cents"),
    unique_fields=("partner", "period_end_on"),
)

LOAD_MANAGEMENT_EVENT = declarations.chain(
    "ops",
    name="load_management_event",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:event_on", "int:capped_kw", "int:limit_kw", "int:sessions"
    ),
    states=("planned", "active", "completed"),
    readonly_fields=("site_id", "event_on"),
    summary_fields=("site_id", "event_on", "capped_kw", "limit_kw"),
    unique_fields=("site_id", "event_on"),
)

ENTITIES = (CHARGER_UPTIME_RECORD, SESSION_DISPUTE, ROAMING_SETTLEMENT, LOAD_MANAGEMENT_EVENT)
