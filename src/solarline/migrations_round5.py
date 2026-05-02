"""Literal migration DDL, round-five era: community and charging.

New tables carry real foreign-key references where they point at an
entity.  Shipped DDL is never edited; a correction is a new
migration appended after these."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND5: list[Migration] = [
    (
        28,
        entity_tables(
            "energy_community name:t region:t legal_form:t capacity_w:i share_price_cents:i "
            "founded_on:t ~",
            "community_member community_id>energy_community customer_id>customer shares:i "
            "allocation_bp:i joined_on:t exited_on:t? ~",
            "allocation_period community_id>energy_community period_start:t period_end:t "
            "generated_wh:i allocated_wh:i price_cents_per_kwh:i ~",
            "member_bill member_id>community_member period_id>allocation_period energy_wh:i "
            "amount_cents:i issued_on:t due_on:t paid_on:t? ~",
        ),
    ),
    (
        29,
        entity_tables(
            "charge_point site_id>site code:t rated_w:i connector:t installed_on:t ~",
            "charging_session charge_point_id>charge_point customer_id>customer started_on:t "
            "energy_wh:i idle_minutes:i amount_cents:i ~",
            "roaming_partner name:t country_code:t fee_bp:i joined_on:t ended_on:t? ~",
            "charging_tariff partner_id>?roaming_partner name:t price_cents_per_kwh:i "
            "idle_fee_cents_per_hour:i valid_from:t valid_until:t ~",
        ),
    ),
]
