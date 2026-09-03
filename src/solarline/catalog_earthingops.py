"""
Earthing operations: Earth resistance tests, electrode checks and bonding audits keep
fault paths proven.
"""

from __future__ import annotations

from solarline import declarations

EARTH_RESISTANCE_TEST = declarations.site_chain(
    "engineering",
    "earth_resistance_test",
    ("int:resistance_milliohm", "int:limit_milliohm", "day:tested_on", "text:electrode_ref"),
    ("booked", "passed", "closed"),
)

ELECTRODE_INSPECTION = declarations.site_chain(
    "ops",
    "electrode_inspection",
    ("int:electrodes_checked", "int:electrodes_failed", "day:inspected_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

BONDING_AUDIT = declarations.site_chain(
    "engineering",
    "bonding_audit",
    ("int:bonds_checked", "int:bonds_missing", "day:audited_on", "bp:coverage_bp"),
    ("scheduled", "passed", "closed"),
)

LIGHTNING_DOWN_CONDUCTOR_CHECK = declarations.site_chain(
    "ops",
    "lightning_down_conductor_check",
    ("int:conductors_checked", "int:conductors_damaged", "day:checked_on", "text:route_ref"),
    ("planned", "verified", "closed"),
)

EARTH_GRID_EXTENSION = declarations.site_chain(
    "engineering",
    "earth_grid_extension",
    ("int:metres_added", "int:metres_planned", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    EARTH_RESISTANCE_TEST,
    ELECTRODE_INSPECTION,
    BONDING_AUDIT,
    LIGHTNING_DOWN_CONDUCTOR_CHECK,
    EARTH_GRID_EXTENSION,
)
