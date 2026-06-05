"""
Transformer operations workflows: Oil analysis, cooling checks and tap changer servicing
keep transformers healthy.
"""

from __future__ import annotations

from solarline import workflow

review_oil_analysis_record = workflow.field_gate(
    "engineering.manage oil_analysis_record booked reviewed moisture_ppm > "
    "moisture_limit_ppm oil_moisture_over|oil moisture above analysis limit"
)

verify_cooling_fan_check = workflow.field_gate(
    "ops.manage cooling_fan_check planned verified fans_running < fans_total "
    "cooling_fans_short|cooling fans running below total"
)

complete_tap_changer_service = workflow.field_gate(
    "ops.manage tap_changer_service open completed operations_done < "
    "operations_due tap_changer_short|tap operations done below operations due"
)

accept_winding_temperature_review = workflow.field_gate(
    "engineering.manage winding_temperature_review draft accepted temp_c > "
    "temp_limit_c winding_temp_over|winding temperature above review limit"
)

pass_buchholz_relay_test = workflow.field_gate(
    "engineering.manage buchholz_relay_test scheduled passed trips_failed > "
    "trips_tested buchholz_failures_over|failed buchholz trips above trips "
    "tested"
)
