"""
Noise operations workflows: Acoustic surveys, complaint investigations and barrier
checks keep noise within consent.
"""

from __future__ import annotations

from solarline import workflow

review_acoustic_survey_record = workflow.field_gate(
    "engineering.manage acoustic_survey_record booked reviewed decibels_measured "
    "> decibels_limit noise_over_limit|decibels measured above consent limit"
)

complete_noise_complaint_investigation = workflow.field_gate(
    "commercial.manage noise_complaint_investigation open completed "
    "complaints_investigated < complaints_due noise_complaint_short|complaints "
    "investigated below complaints due"
)

verify_acoustic_barrier_check = workflow.field_gate(
    "engineering.manage acoustic_barrier_check planned verified panels_damaged > "
    "panels_checked barrier_panels_over|damaged panels above panels checked"
)

review_inverter_hum_audit = workflow.field_gate(
    "engineering.manage inverter_hum_audit booked reviewed units_noisy > "
    "units_checked noisy_units_over|noisy units above units checked"
)

complete_night_noise_monitoring = workflow.field_gate(
    "ops.manage night_noise_monitoring scheduled completed nights_monitored < "
    "nights_due night_noise_short|nights monitored below nights due"
)
