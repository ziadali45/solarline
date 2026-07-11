"""
Ventilation operations workflows: Inverter room airflow, filter changes and temperature
reviews keep electronics cool.
"""

from __future__ import annotations

from solarline import workflow

verify_room_airflow_check = workflow.field_gate(
    "engineering.manage room_airflow_check planned verified airflow_m3h < "
    "minimum_m3h room_airflow_low|room airflow below the minimum"
)

complete_filter_change_record = workflow.field_gate(
    "ops.manage filter_change_record scheduled completed filters_changed < "
    "filters_due filter_change_short|filters changed below filters due"
)

accept_room_temperature_review = workflow.field_gate(
    "engineering.manage room_temperature_review draft accepted temp_c > "
    "temp_limit_c room_temp_over|room temperature above review limit"
)

pass_louvre_inspection_record = workflow.field_gate(
    "ops.manage louvre_inspection_record planned passed louvres_blocked > "
    "louvres_checked blocked_louvres_over|blocked louvres above louvres checked"
)

verify_humidity_control_check = workflow.field_gate(
    "engineering.manage humidity_control_check planned verified humidity_bp > "
    "humidity_limit_bp humidity_over_limit|room humidity above control limit"
)
