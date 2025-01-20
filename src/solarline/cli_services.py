"""Service command parsers: cross-record operations, declared once."""

from __future__ import annotations

from typing import Any

from solarline import (
    services,
    services_assets,
    services_charging,
    services_community,
    services_contracts,
    services_crm,
    services_cyber,
    services_design,
    services_dispatch,
    services_environment,
    services_fieldops,
    services_insurance,
    services_land,
    services_portal,
    services_procurement,
    services_quality,
    services_returns,
    services_safety,
    services_sweeps,
    services_tariff,
    services_workforce,
)

# Service command -> (callable, namespace fields in call order). The actor
# is appended by the dispatcher; a result dict with failures exits 1.
SERVICE_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "accept-quote": (
        services.accept_quote_to_project,
        ("quote_id", "project_id", "manager_id", "planned_start", "planned_finish"),
    ),
    "schedule-visits": (services.schedule_maintenance_visits, ("plan_id", "count")),
    "raise-fault": (services.raise_fault_from_alert, ("alert_id", "ticket_id", "due_on")),
    "assess-performance": (
        services.assess_performance,
        ("site_id", "as_of", "threshold_bp"),
    ),
    "overdue-invoices": (services.overdue_invoices, ("as_of",)),
    "check-string": (services.check_string_layout, ("layout_id",)),
    "build-quote": (
        services_design.build_quote,
        (
            "quote_id",
            "customer_id",
            "site_id",
            "panel_model_id",
            "panel_count",
            "inverter_model_id",
            "battery_model_id",
            "labour_cents",
            "discount_bp",
            "tax_bp",
            "valid_until",
        ),
    ),
    "expire": (services.expire_warranties, ("as_of",)),
    "accept-renewal": (services_contracts.accept_renewal, ("renewal_id",)),
    "close-incident": (services_safety.close_incident, ("incident_id",)),
    "expire-training": (services_safety.expire_training, ("as_of",)),
    "receive-goods": (
        services_procurement.receive_goods,
        ("order_id", "receipt_id", "received_on", "units_received", "units_rejected"),
    ),
    "apply-sla-credit": (services_contracts.apply_sla_credit, ("credit_id",)),
    "approve-rma": (services_returns.approve_rma, ("rma_id", "assessment_id")),
    "ship-rma": (
        services_returns.ship_rma,
        (
            "rma_id",
            "shipment_id",
            "carrier",
            "tracking_reference",
            "shipped_on",
            "expected_on",
            "freight_cents",
        ),
    ),
    "settle-assessment": (services_returns.settle_assessment, ("assessment_id",)),
    "complete-cleaning": (
        services_fieldops.complete_cleaning,
        ("visit_id", "completed_on", "soiling_after_bp"),
    ),
    "open-vegetation-action": (
        services_fieldops.open_vegetation_action,
        ("survey_id", "task_id", "due_on"),
    ),
    "generate-export": (
        services_portal.generate_export,
        (
            "export_id",
            "customer_id",
            "site_id",
            "kind",
            "period_start",
            "period_end",
            "generated_on",
        ),
    ),
    "expire-portal-access": (services_portal.expire_portal_access, ("as_of",)),
    "qualify-lead": (services_crm.qualify_lead, ("lead_id", "minimum_score_bp")),
    "convert-lead": (
        services_crm.convert_lead,
        (
            "lead_id",
            "customer_id",
            "opportunity_id",
            "value_cents",
            "probability_bp",
            "expected_close_on",
        ),
    ),
    "complete-activity": (
        services_crm.complete_activity,
        ("activity_id", "completed_on", "outcome"),
    ),
    "win-opportunity": (services_crm.win_opportunity, ("opportunity_id",)),
    "record-campaign-spend": (
        services_crm.record_campaign_spend,
        ("campaign_id", "amount_cents"),
    ),
    "complete-transfer": (services_assets.complete_transfer, ("transfer_id",)),
    "complete-retirement": (services_assets.complete_retirement, ("retirement_id",)),
    "issue-valuation": (services_assets.issue_valuation, ("valuation_id",)),
    "replace-component": (
        services_assets.replace_component,
        ("component_id", "replacement_id"),
    ),
    "activate-plan": (services_tariff.activate_plan, ("plan_id",)),
    "issue-run": (services_tariff.issue_run, ("run_id",)),
    "commit-saving": (
        services_tariff.commit_saving,
        ("run_id", "commitment_id", "committed_saving_cents", "confidence_bp", "committed_on"),
    ),
    "measure-commitment": (
        services_tariff.measure_commitment,
        ("commitment_id", "measured_saving_cents", "measured_on"),
    ),
    "nurture-stale-leads": (
        services_sweeps.nurture_stale_leads,
        ("as_of", "stale_days"),
    ),
    "escalate-overdue-activities": (
        services_sweeps.escalate_overdue_activities,
        ("as_of",),
    ),
    "expire-tariff-plans": (services_sweeps.expire_tariff_plans, ("as_of",)),
    "flag-components-past-life": (
        services_sweeps.flag_components_past_life,
        ("as_of",),
    ),
    "activate-community": (
        services_community.activate_community,
        ("community_id",),
    ),
    "admit-member": (services_community.admit_member, ("member_id",)),
    "allocate-period": (
        services_community.allocate_period,
        ("period_id", "issued_on", "due_on"),
    ),
    "settle-period": (services_community.settle_period, ("period_id",)),
    "pay-member-bill": (
        services_community.pay_member_bill,
        ("bill_id", "paid_on"),
    ),
    "activate-charge-point": (
        services_charging.activate_charge_point,
        ("charge_point_id",),
    ),
    "complete-session": (
        services_charging.complete_session,
        ("session_id", "tariff_id"),
    ),
    "bill-session": (services_charging.bill_session, ("session_id",)),
    "fault-charge-point": (
        services_charging.fault_charge_point,
        ("charge_point_id",),
    ),
    "restore-charge-point": (
        services_charging.restore_charge_point,
        ("charge_point_id",),
    ),
    "activate-charging-tariff": (
        services_charging.activate_charging_tariff,
        ("tariff_id",),
    ),
    "overdue-member-bills": (services_sweeps.overdue_member_bills, ("as_of",)),
    "expire-charging-tariffs": (services_sweeps.expire_charging_tariffs, ("as_of",)),
    "flag-stale-sessions": (services_sweeps.flag_stale_open_sessions, ("as_of",)),
    "execute-dispatch": (
        services_dispatch.execute_dispatch,
        (
            "schedule_id",
            "event_id",
            "event_on",
            "direction",
            "energy_wh",
            "peak_power_w",
            "starting_soc_bp",
            "ending_soc_bp",
            "revenue_cents",
            "trigger",
        ),
    ),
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
}


# Fields for service commands dispatched outside SERVICE_CALLS.
_EXTRA_FIELDS: dict[str, tuple[str, ...]] = {"diagnose": ("as_of",)}

# command -> (help, positional fields, integer fields, defaults, optional fields)
_PARSER_SPECS: dict[
    str, tuple[str, tuple[str, ...], tuple[str, ...], dict[str, int], tuple[str, ...]]
] = {
    "accept-quote": ("accept quote, open project", ("quote_id", "project_id"), (), {}, ()),
    "schedule-visits": ("book maintenance visits", ("plan_id",), ("count",), {"count": 4}, ()),
    "raise-fault": ("escalate alert to fault ticket", ("alert_id", "ticket_id"), (), {}, ()),
    "assess-performance": (
        "assess site yield",
        ("site_id",),
        ("threshold_bp",),
        {"threshold_bp": 8500},
        (),
    ),
    "overdue-invoices": ("sweep overdue invoices", (), (), {}, ()),
    "diagnose": ("integrity and backlog", (), (), {}, ()),
    "check-string": ("verify a string layout", ("layout_id",), (), {}, ()),
    "build-quote": (
        "price a system from catalogue",
        ("quote_id",),
        ("panel_count", "labour_cents", "discount_bp", "tax_bp"),
        {"discount_bp": 0, "tax_bp": 0},
        ("battery_model_id",),
    ),
    "import-telemetry": ("import meter CSV", ("site_id", "import_id", "path"), (), {}, ()),
    "expire": ("expire warranties and permits", (), (), {}, ()),
    "accept-renewal": ("accept a contract renewal", ("renewal_id",), (), {}, ()),
    "apply-sla-credit": ("apply an approved SLA credit", ("credit_id",), (), {}, ()),
    "receive-goods": (
        "record a verified goods receipt",
        ("order_id", "receipt_id"),
        ("units_received", "units_rejected"),
        {"units_rejected": 0},
        (),
    ),
    "close-incident": ("close an incident with actions done", ("incident_id",), (), {}, ()),
    "expire-training": ("expire lapsed training records", (), (), {}, ()),
    "approve-rma": ("approve RMA on issued assessment", ("rma_id", "assessment_id"), (), {}, ()),
    "ship-rma": (
        "book outbound RMA shipment",
        ("rma_id", "shipment_id"),
        ("freight_cents",),
        {},
        (),
    ),
    "settle-assessment": ("settle a claim assessment", ("assessment_id",), (), {}, ()),
    "complete-cleaning": (
        "complete a cleaning visit with measured recovery",
        ("visit_id",),
        ("soiling_after_bp",),
        {},
        (),
    ),
    "open-vegetation-action": (
        "open the vegetation follow-up task",
        ("survey_id", "task_id"),
        (),
        {},
        (),
    ),
    "generate-export": (
        "generate a customer portal export",
        ("export_id", "customer_id"),
        (),
        {},
        ("site_id",),
    ),
    "expire-portal-access": ("expire lapsed portal grants", (), (), {}, ()),
    "qualify-lead": ("qualify a lead by score", ("lead_id",), ("minimum_score_bp",), {}, ()),
    "convert-lead": (
        "convert lead to opportunity",
        ("lead_id", "customer_id", "opportunity_id"),
        ("value_cents", "probability_bp"),
        {},
        (),
    ),
    "complete-activity": ("complete a sales activity", ("activity_id",), (), {}, ()),
    "win-opportunity": ("win a negotiating opportunity", ("opportunity_id",), (), {}, ()),
    "record-campaign-spend": (
        "record campaign spend",
        ("campaign_id",),
        ("amount_cents",),
        {},
        (),
    ),
    "complete-transfer": ("complete an asset transfer", ("transfer_id",), (), {}, ()),
    "complete-retirement": ("complete an asset retirement", ("retirement_id",), (), {}, ()),
    "issue-valuation": ("issue an asset valuation", ("valuation_id",), (), {}, ()),
    "replace-component": (
        "replace a failed component",
        ("component_id", "replacement_id"),
        (),
        {},
        (),
    ),
    "activate-plan": ("activate a tariff plan", ("plan_id",), (), {}, ()),
    "issue-run": ("issue an optimisation run", ("run_id",), (), {}, ()),
    "commit-saving": (
        "commit to a modelled saving",
        ("run_id", "commitment_id"),
        ("committed_saving_cents", "confidence_bp"),
        {},
        (),
    ),
    "measure-commitment": (
        "measure a savings commitment",
        ("commitment_id",),
        ("measured_saving_cents",),
        {},
        (),
    ),
    "nurture-stale-leads": (
        "nurture stale new leads",
        (),
        ("stale_days",),
        {},
        (),
    ),
    "escalate-overdue-activities": (
        "escalate overdue sales activities",
        (),
        (),
        {},
        (),
    ),
    "expire-tariff-plans": ("expire lapsed tariff plans", (), (), {}, ()),
    "flag-components-past-life": (
        "flag components past expected life",
        (),
        (),
        {},
        (),
    ),
    "activate-community": ("activate a forming energy community", ("community_id",), (), {}, ()),
    "admit-member": ("admit an applicant community member", ("member_id",), (), {}, ()),
    "allocate-period": ("allocate a period and bill members", ("period_id",), (), {}, ()),
    "settle-period": ("settle an allocated period", ("period_id",), (), {}, ()),
    "pay-member-bill": ("record a member bill payment", ("bill_id",), (), {}, ()),
    "activate-charge-point": ("activate a planned charge point", ("charge_point_id",), (), {}, ()),
    "complete-session": ("complete and price a charging session", ("session_id",), (), {}, ()),
    "bill-session": ("bill a completed charging session", ("session_id",), (), {}, ()),
    "fault-charge-point": ("fault an idle charge point", ("charge_point_id",), (), {}, ()),
    "restore-charge-point": ("restore a faulted charge point", ("charge_point_id",), (), {}, ()),
    "activate-charging-tariff": ("activate a charging tariff", ("tariff_id",), (), {}, ()),
    "overdue-member-bills": ("sweep overdue member bills", (), (), {}, ()),
    "expire-charging-tariffs": ("expire lapsed charging tariffs", (), (), {}, ()),
    "flag-stale-sessions": ("flag stale open charging sessions", (), (), {}, ()),
    "execute-dispatch": (
        "execute a dispatch event",
        ("schedule_id", "event_id"),
        ("energy_wh", "peak_power_w", "starting_soc_bp", "ending_soc_bp", "revenue_cents"),
        {},
        (),
    ),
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
}


def add_service_parsers(sub: Any) -> None:
    """Register every service command parser on the subparsers action."""
    for command, (help_text, positional, integers, defaults, optional) in _PARSER_SPECS.items():
        parser = sub.add_parser(command, help=help_text)
        fields = SERVICE_CALLS.get(command, (None, positional + _EXTRA_FIELDS.get(command, ())))[1]
        for field in fields:
            if field in positional:
                parser.add_argument(field)
                continue
            options: dict[str, Any] = {}
            if field in integers:
                options["type"] = int
            if field in defaults:
                options["default"] = defaults[field]
            elif field not in optional:
                options["required"] = True
            parser.add_argument("--" + field.replace("_", "-"), **options)
