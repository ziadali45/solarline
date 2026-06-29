"""
IV curve operations: IV curve traces, string comparisons and tracer calibration keep
module faults found.
"""

from __future__ import annotations

from solarline import declarations

IV_CURVE_TRACE = declarations.site_chain(
    "engineering",
    "iv_curve_trace",
    ("int:strings_traced", "int:strings_failed", "day:traced_on", "text:tracer_ref"),
    ("scheduled", "passed", "closed"),
)

STRING_CURRENT_COMPARISON = declarations.site_chain(
    "engineering",
    "string_current_comparison",
    ("bp:deviation_bp", "bp:deviation_limit_bp", "day:compared_on", "text:method"),
    ("booked", "reviewed", "closed"),
)

TRACER_CALIBRATION_RECORD = declarations.site_chain(
    "engineering",
    "tracer_calibration_record",
    ("bp:error_bp", "bp:error_limit_bp", "day:calibrated_on", "text:lab_ref"),
    ("scheduled", "passed", "closed"),
)

BYPASS_DIODE_TEST = declarations.site_chain(
    "ops",
    "bypass_diode_test",
    ("int:diodes_tested", "int:diodes_failed", "day:tested_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

MODULE_FLASH_TEST_BATCH = declarations.site_chain(
    "engineering",
    "module_flash_test_batch",
    ("int:modules_tested", "int:modules_below", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    IV_CURVE_TRACE,
    STRING_CURRENT_COMPARISON,
    TRACER_CALIBRATION_RECORD,
    BYPASS_DIODE_TEST,
    MODULE_FLASH_TEST_BATCH,
)
