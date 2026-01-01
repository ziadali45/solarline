"""
Inverter operations: Derating, fans, capacitor banks and firmware configuration keep
inverters converting at rating.
"""

from __future__ import annotations

from solarline import declarations

DERATING_EVENT = declarations.chain(
    "engineering",
    name="derating_event",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:event_on", "int:ambient_c", "int:derated_bp", "int:lost_kwh"
    ),
    states=("recorded", "reviewed", "closed"),
    readonly_fields=("site_id", "event_on"),
    summary_fields=("site_id", "event_on", "ambient_c", "derated_bp"),
    unique_fields=("site_id", "event_on"),
)

FAN_REPLACEMENT = declarations.chain(
    "ops",
    name="fan_replacement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:inverter_ref",
        "day:replaced_on",
        "int:run_hours",
        "int:rated_hours",
    ),
    states=("planned", "replaced", "verified"),
    readonly_fields=("site_id", "inverter_ref"),
    summary_fields=("site_id", "inverter_ref", "replaced_on", "run_hours"),
    unique_fields=("site_id", "inverter_ref", "replaced_on"),
)

CAPACITOR_BANK = declarations.chain(
    "engineering",
    name="capacitor_bank",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:bank_ref", "int:capacitance_uf", "int:minimum_uf", "day:tested_on"
    ),
    states=("installed", "tested", "accepted", "replaced"),
    readonly_fields=("site_id", "bank_ref"),
    summary_fields=("site_id", "bank_ref", "capacitance_uf", "minimum_uf"),
    unique_fields=("site_id", "bank_ref"),
)

FIRMWARE_CONFIG = declarations.chain(
    "engineering",
    name="firmware_config",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:inverter_ref", "text:parameter", "int:value_w", "int:rated_w"
    ),
    states=("draft", "applied", "verified", "reverted"),
    readonly_fields=("site_id", "inverter_ref"),
    summary_fields=("site_id", "inverter_ref", "parameter", "value_w"),
    unique_fields=("site_id", "inverter_ref", "parameter"),
)

ENTITIES = (DERATING_EVENT, FAN_REPLACEMENT, CAPACITOR_BANK, FIRMWARE_CONFIG)
