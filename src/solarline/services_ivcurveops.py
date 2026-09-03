"""
IV curve operations workflows: IV curve traces, string comparisons and tracer
calibration keep module faults found.
"""

from __future__ import annotations

from solarline import workflow

pass_iv_curve_trace = workflow.field_gate(
    "engineering.manage iv_curve_trace scheduled passed strings_failed > "
    "strings_traced iv_failures_over|failed strings above strings traced"
)

review_string_current_comparison = workflow.field_gate(
    "engineering.manage string_current_comparison booked reviewed deviation_bp > "
    "deviation_limit_bp string_deviation_over|string current deviation above "
    "limit"
)

pass_tracer_calibration_record = workflow.field_gate(
    "engineering.manage tracer_calibration_record scheduled passed error_bp > "
    "error_limit_bp tracer_error_over|tracer error above calibration limit"
)

pass_bypass_diode_test = workflow.field_gate(
    "ops.manage bypass_diode_test planned passed diodes_failed > diodes_tested "
    "diode_failures_over|failed diodes above diodes tested"
)

complete_module_flash_test_batch = workflow.field_gate(
    "engineering.manage module_flash_test_batch open completed modules_below > "
    "modules_tested flash_below_over|modules below rating above modules tested"
)
