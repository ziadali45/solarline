"""
Grid code compliance: Frequency response, voltage dips, power quality and harmonics
proven against the connection agreement, not asserted.
"""

from __future__ import annotations

from solarline import declarations

FREQUENCY_RESPONSE_TEST = declarations.chain(
    "engineering",
    name="frequency_response_test",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("tested_on"),
        declarations.integer("response_ms", minimum=0),
        declarations.integer("limit_ms", minimum=0),
        declarations.integer("delivered_kw", minimum=0),
        declarations.integer("contracted_kw", minimum=0),
    ),
    states=("planned", "performed", "accepted", "rejected"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "response_ms", "limit_ms"),
    unique_fields=("site_id", "tested_on"),
)

VOLTAGE_DIP_TEST = declarations.chain(
    "engineering",
    name="voltage_dip_test",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("tested_on"),
        declarations.bp("retained_voltage_bp"),
        declarations.integer("dip_duration_ms", minimum=0),
        declarations.integer("required_duration_ms", minimum=0),
        declarations.enum("outcome", ("stayed_connected", "tripped")),
    ),
    states=("planned", "performed", "accepted", "rejected"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "retained_voltage_bp", "dip_duration_ms"),
    unique_fields=("site_id", "tested_on"),
)

POWER_QUALITY_MEASUREMENT = declarations.chain(
    "engineering",
    name="power_quality_measurement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("measured_on"),
        declarations.bp("voltage_deviation_bp"),
        declarations.integer("flicker_x100", minimum=0),
        declarations.integer("unbalance_bp", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("taken", "analysed", "reported"),
    readonly_fields=("site_id", "measured_on"),
    summary_fields=("site_id", "measured_on", "voltage_deviation_bp", "flicker_x100"),
    unique_fields=("site_id", "measured_on"),
)

HARMONIC_ASSESSMENT = declarations.chain(
    "engineering",
    name="harmonic_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.bp("thd_bp"),
        declarations.bp("limit_bp"),
        declarations.integer("dominant_order", minimum=0),
        declarations.text("mitigation"),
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
