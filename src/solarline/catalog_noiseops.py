"""
Noise operations: Acoustic surveys, complaint investigations and barrier checks keep
noise within consent.
"""

from __future__ import annotations

from solarline import declarations

ACOUSTIC_SURVEY_RECORD = declarations.site_chain(
    "engineering",
    "acoustic_survey_record",
    ("int:decibels_measured", "int:decibels_limit", "day:surveyed_on", "text:consultant"),
    ("booked", "reviewed", "closed"),
)

NOISE_COMPLAINT_INVESTIGATION = declarations.site_chain(
    "commercial",
    "noise_complaint_investigation",
    ("int:complaints_investigated", "int:complaints_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ACOUSTIC_BARRIER_CHECK = declarations.site_chain(
    "engineering",
    "acoustic_barrier_check",
    ("int:panels_checked", "int:panels_damaged", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

INVERTER_HUM_AUDIT = declarations.site_chain(
    "engineering",
    "inverter_hum_audit",
    ("int:units_checked", "int:units_noisy", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

NIGHT_NOISE_MONITORING = declarations.site_chain(
    "ops",
    "night_noise_monitoring",
    ("int:nights_monitored", "int:nights_due", "day:due_on", "text:method"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    ACOUSTIC_SURVEY_RECORD,
    NOISE_COMPLAINT_INVESTIGATION,
    ACOUSTIC_BARRIER_CHECK,
    INVERTER_HUM_AUDIT,
    NIGHT_NOISE_MONITORING,
)
