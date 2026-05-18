"""
Harmonics operations: Harmonic surveys, filter tuning and distortion reviews keep power
quality clean.
"""

from __future__ import annotations

from solarline import declarations

HARMONIC_SURVEY = declarations.chain(
    "engineering",
    name="harmonic_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:thd_bp",
        "bp:thd_limit_bp",
        "day:surveyed_on",
        "text:analyser_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "thd_bp"),
    summary_fields=("site_id", "thd_bp", "thd_limit_bp", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

FILTER_TUNING_RECORD = declarations.chain(
    "engineering",
    name="filter_tuning_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:filters_tuned",
        "int:filters_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "filters_tuned"),
    summary_fields=("site_id", "filters_tuned", "filters_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

FLICKER_ASSESSMENT = declarations.chain(
    "engineering",
    name="flicker_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:flicker_milli",
        "int:flicker_limit_milli",
        "day:assessed_on",
        "text:meter_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "flicker_milli"),
    summary_fields=("site_id", "flicker_milli", "flicker_limit_milli", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

CAPACITOR_BANK_CHECK = declarations.chain(
    "ops",
    name="capacitor_bank_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cans_checked",
        "int:cans_failed",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "cans_checked"),
    summary_fields=("site_id", "cans_checked", "cans_failed", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

POWER_QUALITY_REPORT = declarations.chain(
    "engineering",
    name="power_quality_report",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:events_recorded",
        "int:events_allowed",
        "day:reported_on",
        "text:report_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "events_recorded"),
    summary_fields=("site_id", "events_recorded", "events_allowed", "reported_on"),
    unique_fields=("site_id", "reported_on"),
)

ENTITIES = (
    HARMONIC_SURVEY,
    FILTER_TUNING_RECORD,
    FLICKER_ASSESSMENT,
    CAPACITOR_BANK_CHECK,
    POWER_QUALITY_REPORT,
)
