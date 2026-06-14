"""
Communications operations workflows: Fibre checks, radio surveys and network latency
reviews keep sites reachable.
"""

from __future__ import annotations

from solarline import workflow

pass_fibre_loss_test = workflow.field_gate(
    "engineering.manage fibre_loss_test scheduled passed loss_mdb > "
    "loss_limit_mdb fibre_loss_over|fibre loss above test limit"
)

review_radio_survey_record = workflow.field_gate(
    "engineering.manage radio_survey_record booked reviewed signal_loss_db > "
    "loss_limit_db radio_signal_low|radio signal loss above survey limit"
)

accept_network_latency_review = workflow.field_gate(
    "engineering.manage network_latency_review draft accepted latency_ms > "
    "latency_limit_ms latency_over_limit|network latency above review limit"
)

pass_antenna_alignment_check = workflow.field_gate(
    "ops.manage antenna_alignment_check planned passed antennas_misaligned > "
    "antennas_checked misaligned_antennas_over|misaligned antennas above "
    "antennas checked"
)

complete_comms_cabinet_service = workflow.field_gate(
    "ops.manage comms_cabinet_service scheduled completed cabinets_serviced < "
    "cabinets_due cabinet_service_short|cabinets serviced below cabinets due"
)
