"""
Earthing operations: Earth resistance tests, electrode checks and bonding audits keep
fault paths proven.
"""

from __future__ import annotations

from solarline import declarations

EARTH_RESISTANCE_TEST = declarations.chain(
    "engineering",
    name="earth_resistance_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:resistance_milliohm",
        "int:limit_milliohm",
        "day:tested_on",
        "text:electrode_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "resistance_milliohm"),
    summary_fields=("site_id", "resistance_milliohm", "limit_milliohm", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

ELECTRODE_INSPECTION = declarations.chain(
    "ops",
    name="electrode_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:electrodes_checked",
        "int:electrodes_failed",
        "day:inspected_on",
        "text:inspector",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "electrodes_checked"),
    summary_fields=("site_id", "electrodes_checked", "electrodes_failed", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

BONDING_AUDIT = declarations.chain(
    "engineering",
    name="bonding_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:bonds_checked",
        "int:bonds_missing",
        "day:audited_on",
        "bp:coverage_bp",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "bonds_checked"),
    summary_fields=("site_id", "bonds_checked", "bonds_missing", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

LIGHTNING_DOWN_CONDUCTOR_CHECK = declarations.chain(
    "ops",
    name="lightning_down_conductor_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:conductors_checked",
        "int:conductors_damaged",
        "day:checked_on",
        "text:route_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "conductors_checked"),
    summary_fields=("site_id", "conductors_checked", "conductors_damaged", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

EARTH_GRID_EXTENSION = declarations.chain(
    "engineering",
    name="earth_grid_extension",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:metres_added",
        "int:metres_planned",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "metres_added"),
    summary_fields=("site_id", "metres_added", "metres_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    EARTH_RESISTANCE_TEST,
    ELECTRODE_INSPECTION,
    BONDING_AUDIT,
    LIGHTNING_DOWN_CONDUCTOR_CHECK,
    EARTH_GRID_EXTENSION,
)
