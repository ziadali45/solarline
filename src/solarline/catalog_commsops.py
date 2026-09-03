"""
Communications operations: Fibre checks, radio surveys and network latency reviews keep
sites reachable.
"""

from __future__ import annotations

from solarline import declarations

FIBRE_LOSS_TEST = declarations.site_chain(
    "engineering",
    "fibre_loss_test",
    ("int:loss_mdb", "int:loss_limit_mdb", "day:tested_on", "text:tester_ref"),
    ("scheduled", "passed", "closed"),
)

RADIO_SURVEY_RECORD = declarations.site_chain(
    "engineering",
    "radio_survey_record",
    ("int:signal_loss_db", "int:loss_limit_db", "day:surveyed_on", "text:radio_ref"),
    ("booked", "reviewed", "closed"),
)

NETWORK_LATENCY_REVIEW = declarations.site_chain(
    "engineering",
    "network_latency_review",
    ("int:latency_ms", "int:latency_limit_ms", "day:reviewed_on", "text:probe_ref"),
    ("draft", "accepted", "filed"),
)

ANTENNA_ALIGNMENT_CHECK = declarations.site_chain(
    "ops",
    "antenna_alignment_check",
    ("int:antennas_checked", "int:antennas_misaligned", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

COMMS_CABINET_SERVICE = declarations.site_chain(
    "ops",
    "comms_cabinet_service",
    ("int:cabinets_serviced", "int:cabinets_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    FIBRE_LOSS_TEST,
    RADIO_SURVEY_RECORD,
    NETWORK_LATENCY_REVIEW,
    ANTENNA_ALIGNMENT_CHECK,
    COMMS_CABINET_SERVICE,
)
