"""
Harmonics operations workflows: Harmonic surveys, filter tuning and distortion reviews
keep power quality clean.
"""

from __future__ import annotations

from solarline import workflow

review_harmonic_survey = workflow.field_gate(
    "engineering.manage harmonic_survey booked reviewed thd_bp > thd_limit_bp "
    "thd_over_limit|total harmonic distortion above limit"
)

complete_filter_tuning_record = workflow.field_gate(
    "engineering.manage filter_tuning_record open completed filters_tuned < "
    "filters_due filter_tuning_short|filters tuned below filters due"
)

accept_flicker_assessment = workflow.field_gate(
    "engineering.manage flicker_assessment draft accepted flicker_milli > "
    "flicker_limit_milli flicker_over_limit|flicker above the assessment limit"
)

pass_capacitor_bank_check = workflow.field_gate(
    "ops.manage capacitor_bank_check planned passed cans_failed > cans_checked "
    "capacitor_failures_over|failed capacitor cans above cans checked"
)

accept_power_quality_report = workflow.field_gate(
    "engineering.manage power_quality_report draft accepted events_recorded > "
    "events_allowed pq_events_over|power quality events above allowance"
)
