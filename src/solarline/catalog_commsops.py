"""
Communications operations: Fibre checks, radio surveys and network latency reviews keep
sites reachable.
"""

from __future__ import annotations

from solarline import declarations

FIBRE_LOSS_TEST = declarations.chain(
    "engineering",
    name="fibre_loss_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:loss_mdb",
        "int:loss_limit_mdb",
        "day:tested_on",
        "text:tester_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "loss_mdb"),
    summary_fields=("site_id", "loss_mdb", "loss_limit_mdb", "tested_on"),
    unique_fields=("site_id", "tested_on"),
)

RADIO_SURVEY_RECORD = declarations.chain(
    "engineering",
    name="radio_survey_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:signal_loss_db",
        "int:loss_limit_db",
        "day:surveyed_on",
        "text:radio_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "signal_loss_db"),
    summary_fields=("site_id", "signal_loss_db", "loss_limit_db", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

NETWORK_LATENCY_REVIEW = declarations.chain(
    "engineering",
    name="network_latency_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:latency_ms",
        "int:latency_limit_ms",
        "day:reviewed_on",
        "text:probe_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "latency_ms"),
    summary_fields=("site_id", "latency_ms", "latency_limit_ms", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

ANTENNA_ALIGNMENT_CHECK = declarations.chain(
    "ops",
    name="antenna_alignment_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:antennas_checked",
        "int:antennas_misaligned",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "antennas_checked"),
    summary_fields=("site_id", "antennas_checked", "antennas_misaligned", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

COMMS_CABINET_SERVICE = declarations.chain(
    "ops",
    name="comms_cabinet_service",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:cabinets_serviced",
        "int:cabinets_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "cabinets_serviced"),
    summary_fields=("site_id", "cabinets_serviced", "cabinets_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    FIBRE_LOSS_TEST,
    RADIO_SURVEY_RECORD,
    NETWORK_LATENCY_REVIEW,
    ANTENNA_ALIGNMENT_CHECK,
    COMMS_CABINET_SERVICE,
)
