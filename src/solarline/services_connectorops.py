"""
Connector operations workflows: Connector torque checks, mating audits and replacement
batches keep joints cool.
"""

from __future__ import annotations

from solarline import workflow

pass_connector_torque_check = workflow.field_gate(
    "ops.manage connector_torque_check planned passed connectors_loose > "
    "connectors_checked loose_connectors_over|loose connectors above connectors "
    "checked"
)

review_mating_audit_record = workflow.field_gate(
    "engineering.manage mating_audit_record booked reviewed pairs_mismatched > "
    "pairs_audited mismatched_pairs_over|mismatched pairs above pairs audited"
)

complete_connector_replacement_batch = workflow.field_gate(
    "ops.manage connector_replacement_batch open completed connectors_replaced < "
    "connectors_due connector_replacement_short|connectors replaced below "
    "connectors due"
)

review_contact_resistance_survey = workflow.field_gate(
    "engineering.manage contact_resistance_survey booked reviewed "
    "resistance_uohm > resistance_limit_uohm contact_resistance_over|contact "
    "resistance above survey limit"
)

pass_crimp_quality_check = workflow.field_gate(
    "engineering.manage crimp_quality_check planned passed crimps_failed > "
    "crimps_tested crimp_failures_over|failed crimps above crimps tested"
)
