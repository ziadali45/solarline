"""
Privacy operations workflows: Data subject requests, retention reviews and access audits
keep personal data governed.
"""

from __future__ import annotations

from solarline import workflow

complete_data_subject_request = workflow.field_gate(
    "commercial.manage data_subject_request open completed requests_done < "
    "requests_due subject_request_short|requests done below requests due"
)

accept_retention_review_record = workflow.field_gate(
    "commercial.manage retention_review_record draft accepted records_reviewed < "
    "records_due retention_review_short|records reviewed below records due"
)

review_access_audit_record = workflow.field_gate(
    "engineering.manage access_audit_record booked reviewed accounts_stale > "
    "accounts_checked stale_accounts_over|stale accounts above accounts checked"
)

review_consent_record_audit = workflow.field_gate(
    "commercial.manage consent_record_audit booked reviewed consents_missing > "
    "consents_checked missing_consents_over|missing consents above consents "
    "checked"
)

complete_breach_drill_record = workflow.field_gate(
    "engineering.manage breach_drill_record scheduled completed actions_done < "
    "actions_required breach_drill_short|drill actions done below actions "
    "required"
)
