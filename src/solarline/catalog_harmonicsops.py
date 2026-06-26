"""
Harmonics operations: Harmonic surveys, filter tuning and distortion reviews keep power
quality clean.
"""

from __future__ import annotations

from solarline import declarations

HARMONIC_SURVEY = declarations.site_chain(
    "engineering",
    "harmonic_survey",
    ("bp:thd_bp", "bp:thd_limit_bp", "day:surveyed_on", "text:analyser_ref"),
    ("booked", "reviewed", "closed"),
)

FILTER_TUNING_RECORD = declarations.site_chain(
    "engineering",
    "filter_tuning_record",
    ("int:filters_tuned", "int:filters_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

FLICKER_ASSESSMENT = declarations.site_chain(
    "engineering",
    "flicker_assessment",
    ("int:flicker_milli", "int:flicker_limit_milli", "day:assessed_on", "text:meter_ref"),
    ("draft", "accepted", "filed"),
)

CAPACITOR_BANK_CHECK = declarations.site_chain(
    "ops",
    "capacitor_bank_check",
    ("int:cans_checked", "int:cans_failed", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

POWER_QUALITY_REPORT = declarations.site_chain(
    "engineering",
    "power_quality_report",
    ("int:events_recorded", "int:events_allowed", "day:reported_on", "text:report_ref"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    HARMONIC_SURVEY,
    FILTER_TUNING_RECORD,
    FLICKER_ASSESSMENT,
    CAPACITOR_BANK_CHECK,
    POWER_QUALITY_REPORT,
)
