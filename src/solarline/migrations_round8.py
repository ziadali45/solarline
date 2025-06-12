"""Literal migration DDL, round-eight era.

Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND8: list[Migration] = [
    (
        45,
        (
            entity_table(
                "frequency_response_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "response_ms INTEGER NOT NULL,\n        "
                "limit_ms INTEGER NOT NULL,\n        "
                "delivered_kw INTEGER NOT NULL,\n        "
                "contracted_kw INTEGER NOT NULL,\n        ",
            ),
            entity_table(
                "voltage_dip_test",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "tested_on TEXT NOT NULL,\n        "
                "retained_voltage_bp INTEGER NOT NULL,\n        "
                "dip_duration_ms INTEGER NOT NULL,\n        "
                "required_duration_ms INTEGER NOT NULL,\n        "
                "outcome TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "power_quality_measurement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "measured_on TEXT NOT NULL,\n        "
                "voltage_deviation_bp INTEGER NOT NULL,\n        "
                "flicker_x100 INTEGER NOT NULL,\n        "
                "unbalance_bp INTEGER NOT NULL,\n        "
                "verdict TEXT NOT NULL,\n        ",
            ),
            entity_table(
                "harmonic_assessment",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "thd_bp INTEGER NOT NULL,\n        "
                "limit_bp INTEGER NOT NULL,\n        "
                "dominant_order INTEGER NOT NULL,\n        "
                "mitigation TEXT NOT NULL,\n        ",
            ),
        ),
    ),
]
