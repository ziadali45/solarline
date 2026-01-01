"""
Grid code compliance: Frequency response, voltage dips, power quality and harmonics
proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import declarations

FREQUENCY_RESPONSE_TEST = declarations.chain(
    "engineering",
    name="frequency_response_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:tested_on",
        "int:response_ms",
        "int:limit_ms",
        "int:delivered_kw",
        "int:contracted_kw",
    ),
    states=("planned", "performed", "accepted", "rejected"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "response_ms", "limit_ms"),
    unique_fields=("site_id", "tested_on"),
)

VOLTAGE_DIP_TEST = declarations.chain(
    "engineering",
    name="voltage_dip_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:tested_on",
        "bp:retained_voltage_bp",
        "int:dip_duration_ms",
        "int:required_duration_ms",
        "enum:outcome:stayed_connected|tripped",
    ),
    states=("planned", "performed", "accepted", "rejected"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "retained_voltage_bp", "dip_duration_ms"),
    unique_fields=("site_id", "tested_on"),
)

POWER_QUALITY_MEASUREMENT = declarations.chain(
    "engineering",
    name="power_quality_measurement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:measured_on",
        "bp:voltage_deviation_bp",
        "int:flicker_x100",
        "int:unbalance_bp",
        "enum:verdict:pass|marginal|fail",
    ),
    states=("taken", "analysed", "reported"),
    readonly_fields=("site_id", "measured_on"),
    summary_fields=("site_id", "measured_on", "voltage_deviation_bp", "flicker_x100"),
    unique_fields=("site_id", "measured_on"),
)

HARMONIC_ASSESSMENT = declarations.chain(
    "engineering",
    name="harmonic_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:assessed_on",
        "bp:thd_bp",
        "bp:limit_bp",
        "int:dominant_order",
        "text:mitigation",
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "assessed_on"),
    summary_fields=("site_id", "assessed_on", "thd_bp", "limit_bp"),
    unique_fields=("site_id", "assessed_on"),
)

ENTITIES = (
    FREQUENCY_RESPONSE_TEST,
    VOLTAGE_DIP_TEST,
    POWER_QUALITY_MEASUREMENT,
    HARMONIC_ASSESSMENT,
)
