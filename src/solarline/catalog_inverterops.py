"""
Inverter operations: Derating, fans, capacitor banks and firmware configuration keep
inverters converting at rating.
"""

from __future__ import annotations

from solarline import declarations

DERATING_EVENT = declarations.chain(
    "engineering",
    name="derating_event",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("event_on"),
        declarations.integer("ambient_c", minimum=0),
        declarations.integer("derated_bp", minimum=0),
        declarations.integer("lost_kwh", minimum=0),
    ),
    states=("recorded", "reviewed", "closed"),
    readonly_fields=("site_id", "event_on"),
    summary_fields=("site_id", "event_on", "ambient_c", "derated_bp"),
    unique_fields=("site_id", "event_on"),
)

FAN_REPLACEMENT = declarations.chain(
    "ops",
    name="fan_replacement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("inverter_ref"),
        declarations.day("replaced_on"),
        declarations.integer("run_hours", minimum=0),
        declarations.integer("rated_hours", minimum=0),
    ),
    states=("planned", "replaced", "verified"),
    readonly_fields=("site_id", "inverter_ref"),
    summary_fields=("site_id", "inverter_ref", "replaced_on", "run_hours"),
    unique_fields=("site_id", "inverter_ref", "replaced_on"),
)

CAPACITOR_BANK = declarations.chain(
    "engineering",
    name="capacitor_bank",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("bank_ref"),
        declarations.integer("capacitance_uf", minimum=0),
        declarations.integer("minimum_uf", minimum=0),
        declarations.day("tested_on"),
    ),
    states=("installed", "tested", "accepted", "replaced"),
    readonly_fields=("site_id", "bank_ref"),
    summary_fields=("site_id", "bank_ref", "capacitance_uf", "minimum_uf"),
    unique_fields=("site_id", "bank_ref"),
)

FIRMWARE_CONFIG = declarations.chain(
    "engineering",
    name="firmware_config",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("inverter_ref"),
        declarations.text("parameter"),
        declarations.integer("value_w", minimum=0),
        declarations.integer("rated_w", minimum=0),
    ),
    states=("draft", "applied", "verified", "reverted"),
    readonly_fields=("site_id", "inverter_ref"),
    summary_fields=("site_id", "inverter_ref", "parameter", "value_w"),
    unique_fields=("site_id", "inverter_ref", "parameter"),
)

ENTITIES = (DERATING_EVENT, FAN_REPLACEMENT, CAPACITOR_BANK, FIRMWARE_CONFIG)
