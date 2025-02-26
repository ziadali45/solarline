"""Round 7 service command declarations, merged by cli_services."""

from __future__ import annotations

from typing import Any

from solarline import (
    services_audit,
    services_cyber,
    services_drone,
    services_environment,
    services_eol,
    services_insurance,
    services_land,
    services_quality,
    services_workforce,
)

ROUND7_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "activate-lease": (services_land.activate_lease, ("lease_id",)),
    "serve-break": (
        services_land.serve_break,
        (
            "lease_id",
            "served_on",
        ),
    ),
    "propose-rent-review": (services_land.propose_rent_review, ("review_id",)),
    "agree-rent-review": (
        services_land.agree_rent_review,
        (
            "review_id",
            "agreed_rent_cents",
        ),
    ),
    "apply-rent-review": (services_land.apply_rent_review, ("review_id",)),
    "register-easement": (services_land.register_easement, ("easement_id",)),
    "activate-bond": (services_land.activate_bond, ("bond_id",)),
    "release-bond": (services_land.release_bond, ("bond_id",)),
    "activate-policy": (services_insurance.activate_policy, ("policy_id",)),
    "apply-endorsement": (services_insurance.apply_endorsement, ("endorsement_id",)),
    "acknowledge-claim": (
        services_insurance.acknowledge_claim,
        (
            "claim_id",
            "acknowledged_on",
        ),
    ),
    "pay-claim": (
        services_insurance.pay_claim,
        (
            "payment_id",
            "paid_on",
        ),
    ),
    "reverse-payment": (services_insurance.reverse_payment, ("payment_id",)),
    "approve-release": (services_cyber.approve_release, ("release_id",)),
    "publish-release": (services_cyber.publish_release, ("release_id",)),
    "withdraw-release": (services_cyber.withdraw_release, ("release_id",)),
    "start-campaign": (services_cyber.start_campaign, ("campaign_id",)),
    "complete-campaign": (
        services_cyber.complete_campaign,
        (
            "campaign_id",
            "devices_patched",
        ),
    ),
    "complete-access-review": (
        services_cyber.complete_access_review,
        ("review_id", "accounts_reviewed", "accounts_revoked"),
    ),
    "approve-vendor-risk": (services_cyber.approve_vendor_risk, ("assessment_id",)),
    "approve-subcontractor": (
        services_workforce.approve_subcontractor,
        (
            "subcontractor_id",
            "as_of",
        ),
    ),
    "submit-timesheet": (services_workforce.submit_timesheet, ("timesheet_id",)),
    "approve-timesheet": (services_workforce.approve_timesheet, ("timesheet_id",)),
    "pay-timesheet": (services_workforce.pay_timesheet, ("timesheet_id",)),
    "approve-expense": (services_workforce.approve_expense, ("expense_id",)),
    "reimburse-expense": (services_workforce.reimburse_expense, ("expense_id",)),
    "return-vehicle": (
        services_workforce.return_vehicle,
        (
            "vehicle_id",
            "as_of",
        ),
    ),
    "checkout-tool": (
        services_quality.checkout_tool,
        ("tool_id", "location", "as_of"),
    ),
    "return-tool": (services_quality.return_tool, ("tool_id",)),
    "renew-calibration": (
        services_quality.renew_calibration,
        ("tool_id", "certificate_id", "calibrated_on", "due_on", "lab"),
    ),
    "report-lab-test": (services_quality.report_lab_test, ("lab_test_id",)),
    "issue-structural": (services_quality.issue_structural, ("assessment_id",)),
    "expire-certificates": (services_quality.expire_certificates, ("as_of",)),
    "issue-habitat-survey": (services_environment.issue_habitat_survey, ("survey_id",)),
    "complete-biodiversity": (
        services_environment.complete_biodiversity,
        (
            "action_id",
            "completed_on",
        ),
    ),
    "report-noise": (services_environment.report_noise, ("assessment_id",)),
    "report-glare": (services_environment.report_glare, ("assessment_id",)),
    "flag-overdue-biodiversity": (services_environment.flag_overdue_biodiversity, ("as_of",)),
    "approve-decommissioning": (services_eol.approve_decommissioning, ("plan_id",)),
    "complete-decommissioning": (
        services_eol.complete_decommissioning,
        (
            "plan_id",
            "completed_on",
        ),
    ),
    "process-recycling-batch": (services_eol.process_recycling_batch, ("batch_id",)),
    "receive-waste-note": (services_eol.receive_waste_note, ("note_id",)),
    "settle-material-recovery": (services_eol.settle_material_recovery, ("record_id",)),
    "complete-audit-programme": (services_audit.complete_audit_programme, ("programme_id",)),
    "verify-corrective-action": (services_audit.verify_corrective_action, ("action_id",)),
    "close-audit-finding": (services_audit.close_audit_finding, ("finding_id",)),
    "review-obligation": (
        services_audit.review_obligation,
        (
            "obligation_id",
            "reviewed_on",
        ),
    ),
    "fly-drone": (services_drone.fly_drone, ("flight_id",)),
    "deliver-thermography": (services_drone.deliver_thermography, ("survey_id",)),
    "resolve-defect": (services_drone.resolve_defect, ("defect_id",)),
    "send-imagery": (services_drone.send_imagery, ("delivery_id",)),
}

ROUND7_PARSER_SPECS: dict[
    str, tuple[str, tuple[str, ...], tuple[str, ...], dict[str, int], tuple[str, ...]]
] = {
    "activate-lease": ("activate a draft land lease", ("lease_id",), (), {}, ()),
    "serve-break": ("serve a lease break notice", ("lease_id",), (), {}, ()),
    "propose-rent-review": ("propose a scheduled rent review", ("review_id",), (), {}, ()),
    "agree-rent-review": ("record the agreed rent", ("review_id",), ("agreed_rent_cents",), {}, ()),
    "apply-rent-review": ("apply an agreed rent review", ("review_id",), (), {}, ()),
    "register-easement": ("register a granted easement", ("easement_id",), (), {}, ()),
    "activate-bond": ("activate a reinstatement bond", ("bond_id",), (), {}, ()),
    "release-bond": ("release a reinstatement bond", ("bond_id",), (), {}, ()),
    "activate-policy": ("activate a draft insurance policy", ("policy_id",), (), {}, ()),
    "apply-endorsement": ("apply an agreed policy endorsement", ("endorsement_id",), (), {}, ()),
    "acknowledge-claim": ("acknowledge a notified claim", ("claim_id",), (), {}, ()),
    "pay-claim": ("pay an approved claim payment", ("payment_id",), (), {}, ()),
    "reverse-payment": ("reverse a paid claim payment", ("payment_id",), (), {}, ()),
    "approve-release": ("approve a draft firmware release", ("release_id",), (), {}, ()),
    "publish-release": ("publish an approved firmware release", ("release_id",), (), {}, ()),
    "withdraw-release": ("withdraw a firmware release", ("release_id",), (), {}, ()),
    "start-campaign": ("start a planned patch campaign", ("campaign_id",), (), {}, ()),
    "complete-campaign": (
        "complete a patch campaign",
        ("campaign_id",),
        ("devices_patched",),
        {},
        (),
    ),
    "complete-access-review": (
        "complete an access review",
        ("review_id",),
        (
            "accounts_reviewed",
            "accounts_revoked",
        ),
        {},
        (),
    ),
    "approve-vendor-risk": ("approve a vendor risk assessment", ("assessment_id",), (), {}, ()),
    "approve-subcontractor": (
        "approve a subcontractor with live insurance",
        ("subcontractor_id",),
        (),
        {},
        (),
    ),
    "submit-timesheet": ("submit a draft timesheet", ("timesheet_id",), (), {}, ()),
    "approve-timesheet": ("approve a submitted timesheet", ("timesheet_id",), (), {}, ()),
    "pay-timesheet": ("mark an approved timesheet paid", ("timesheet_id",), (), {}, ()),
    "approve-expense": ("approve a submitted expense claim", ("expense_id",), (), {}, ()),
    "reimburse-expense": ("reimburse an approved expense", ("expense_id",), (), {}, ()),
    "return-vehicle": ("return a vehicle to service", ("vehicle_id",), (), {}, ()),
    "checkout-tool": ("check a calibrated tool out to site", ("tool_id",), (), {}, ()),
    "return-tool": ("return a checked-out tool", ("tool_id",), (), {}, ()),
    "renew-calibration": ("record a calibration and move the due day", ("tool_id",), (), {}, ()),
    "report-lab-test": ("report a received lab test", ("lab_test_id",), (), {}, ()),
    "issue-structural": ("issue a structural assessment", ("assessment_id",), (), {}, ()),
    "expire-certificates": ("expire lapsed calibration certificates", (), (), {}, ()),
    "issue-habitat-survey": ("issue a habitat survey", ("survey_id",), (), {}, ()),
    "complete-biodiversity": ("complete a biodiversity action", ("action_id",), (), {}, ()),
    "report-noise": ("report a noise assessment", ("assessment_id",), (), {}, ()),
    "report-glare": ("report a glare assessment", ("assessment_id",), (), {}, ()),
    "flag-overdue-biodiversity": ("flag overdue biodiversity actions", (), (), {}, ()),
    "approve-decommissioning": ("approve a decommissioning plan", ("plan_id",), (), {}, ()),
    "complete-decommissioning": (
        "complete decommissioning by restoration day",
        ("plan_id",),
        (),
        {},
        (),
    ),
    "process-recycling-batch": ("process a recycling batch", ("batch_id",), (), {}, ()),
    "receive-waste-note": ("confirm waste load received", ("note_id",), (), {}, ()),
    "settle-material-recovery": ("settle scrap proceeds", ("record_id",), (), {}, ()),
    "complete-audit-programme": ("complete an audit programme", ("programme_id",), (), {}, ()),
    "verify-corrective-action": (
        "verify a corrective action on evidence",
        ("action_id",),
        (),
        {},
        (),
    ),
    "close-audit-finding": ("close a finding with verified actions", ("finding_id",), (), {}, ()),
    "review-obligation": ("review a compliance obligation", ("obligation_id",), (), {}, ()),
    "fly-drone": ("fly a planned drone flight", ("flight_id",), (), {}, ()),
    "deliver-thermography": ("deliver a thermography survey", ("survey_id",), (), {}, ()),
    "resolve-defect": ("resolve an actioned defect", ("defect_id",), (), {}, ()),
    "send-imagery": ("send prepared imagery", ("delivery_id",), (), {}, ()),
}
