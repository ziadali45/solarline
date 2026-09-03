"""
Lockout operations workflows: Lockout audits, tag checks and isolation verifications
keep work de-energised.
"""

from __future__ import annotations

from solarline import workflow

review_lockout_audit_record = workflow.field_gate(
    "engineering.manage lockout_audit_record booked reviewed locks_missing > "
    "locks_checked missing_locks_over|missing locks above locks checked"
)

accept_isolation_verification = workflow.field_gate(
    "engineering.manage isolation_verification draft accepted points_verified < "
    "points_required isolation_points_short|isolation points verified below "
    "required"
)

verify_tag_station_check = workflow.field_gate(
    "ops.manage tag_station_check planned verified stations_stocked < "
    "stations_total tag_stations_empty|tag stations stocked below stations total"
)

complete_hasp_replacement_batch = workflow.field_gate(
    "ops.manage hasp_replacement_batch open completed hasps_replaced < hasps_due "
    "hasp_replacement_short|hasps replaced below hasps due"
)

accept_stored_energy_review = workflow.field_gate(
    "engineering.manage stored_energy_review draft accepted sources_live > "
    "sources_checked live_sources_over|live energy sources above sources checked"
)
