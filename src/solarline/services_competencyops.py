"""
Competency operations workflows: Authorisations, refresher training and assessments keep
crews qualified.
"""

from __future__ import annotations

from solarline import workflow

complete_authorisation_renewal_record = workflow.field_gate(
    "ops.manage authorisation_renewal_record scheduled completed renewals_done < "
    "renewals_due authorisation_renewal_short|renewals done below renewals due"
)

complete_refresher_training_batch = workflow.field_gate(
    "ops.manage refresher_training_batch scheduled completed staff_trained < "
    "staff_due refresher_training_short|staff trained below staff due"
)

review_competency_assessment_record = workflow.field_gate(
    "engineering.manage competency_assessment_record booked reviewed passed > "
    "assessed passed_over_assessed|passed above assessed count"
)

review_permit_holder_audit = workflow.field_gate(
    "ops.manage permit_holder_audit booked reviewed holders_expired > "
    "holders_checked expired_holders_over|expired holders above holders checked"
)

complete_induction_completion_record = workflow.field_gate(
    "ops.manage induction_completion_record scheduled completed inductions_done "
    "< inductions_due induction_short|inductions done below inductions due"
)
