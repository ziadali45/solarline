"""
IV curve operations: IV curve traces, string comparisons and tracer calibration keep
module faults found.
"""

from __future__ import annotations

from solarline import declarations

IV_CURVE_TRACE = declarations.chain(
    "engineering",
    name="iv_curve_trace",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:strings_traced",
        "int:strings_failed",
        "day:traced_on",
        "text:tracer_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "strings_traced"),
    summary_fields=("site_id", "strings_traced", "strings_failed", "traced_on"),
    unique_fields=("site_id", "traced_on"),
)

STRING_CURRENT_COMPARISON = declarations.chain(
    "engineering",
    name="string_current_comparison",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:deviation_bp",
        "bp:deviation_limit_bp",
        "day:compared_on",
        "text:method",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "deviation_bp"),
    summary_fields=("site_id", "deviation_bp", "deviation_limit_bp", "compared_on"),
    unique_fields=("site_id", "compared_on"),
)

TRACER_CALIBRATION_RECORD = declarations.chain(
    "engineering",
    name="tracer_calibration_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:error_bp",
        "bp:error_limit_bp",
        "day:calibrated_on",
        "text:lab_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "error_bp"),
    summary_fields=("site_id", "error_bp", "error_limit_bp", "calibrated_on"),
    unique_fields=("site_id", "calibrated_on"),
)

BYPASS_DIODE_TEST = declarations.chain(
    "ops",
    name="bypass_diode_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:diodes_tested",
        "int:diodes_failed",
        "day:tested_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "diodes_tested"),
    summary_fields=("site_id", "diodes_tested", "diodes_failed", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

MODULE_FLASH_TEST_BATCH = declarations.chain(
    "engineering",
    name="module_flash_test_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:modules_tested",
        "int:modules_below",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "modules_tested"),
    summary_fields=("site_id", "modules_tested", "modules_below", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    IV_CURVE_TRACE,
    STRING_CURRENT_COMPARISON,
    TRACER_CALIBRATION_RECORD,
    BYPASS_DIODE_TEST,
    MODULE_FLASH_TEST_BATCH,
)
