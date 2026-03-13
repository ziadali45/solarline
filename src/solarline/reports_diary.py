"""Diary deadline sources: one literal query per operational area.

Each source selects id, label and due_on for records falling due
on or before the diary day.  Sources are stated as data rows and
expanded to literal bound queries; the diary book in reports.py
runs them in order.
"""

from __future__ import annotations

_ROWS: list[tuple[str, str, str, str]] = [
    ("task", "title", "due_on", "state IN ('open', 'doing')"),
    ("fault_ticket", "summary", "due_on", "state IN ('open', 'triaged', 'in_progress')"),
    ("maintenance_plan", "kind", "next_due_on", "state = 'active'"),
    ("invoice", "number", "due_on", "state IN ('issued', 'part_paid', 'overdue')"),
    ("quote", "customer_id", "valid_until", "state = 'sent'"),
    ("permit", "kind", "expires_on", "state = 'approved' AND expires_on IS NOT NULL"),
    ("service_contract", "tier", "ends_on", "state = 'active'"),
    ("training_record", "course", "expires_on", "state = 'verified'"),
    ("ppe_item", "kind", "inspection_due_on", "state = 'issued'"),
    (
        "purchase_order",
        "number",
        "expected_on",
        "state IN ('sent', 'acknowledged', 'part_received')",
    ),
    ("contract_renewal", "contract_id", "offered_on", "state = 'offered'"),
    ("sales_activity", "kind", "due_on", "state = 'planned'"),
    ("campaign", "name", "ends_on", "state = 'running'"),
    ("tariff_plan", "plan_code", "valid_until", "state = 'active'"),
    ("member_bill", "member_id", "due_on", "state IN ('issued', 'overdue')"),
    ("charging_tariff", "name", "valid_until", "state = 'active'"),
    ("allocation_period", "community_id", "period_end", "state = 'draft'"),
    ("lead", "contact_name", "next_action_on", "state IN ('new', 'nurture', 'qualified')"),
    ("land_lease", "parcel_ref", "ends_on", "state IN ('active', 'break_served')"),
    ("rent_review", "lease_id", "review_on", "state IN ('scheduled', 'proposed', 'agreed')"),
    ("reinstatement_bond", "provider", "expires_on", "state = 'active'"),
    (
        "easement",
        "beneficiary",
        "expires_on",
        "state IN ('granted', 'registered') AND expires_on IS NOT NULL",
    ),
    ("insurance_policy", "policy_number", "ends_on", "state = 'active'"),
    ("claim_notice", "policy_id", "notified_on", "state = 'notified'"),
    ("patch_campaign", "site_id", "scheduled_on", "state = 'planned'"),
    ("access_review", "system", "due_on", "state IN ('scheduled', 'in_progress', 'overdue')"),
    ("vendor_risk_assessment", "supplier_id", "next_due_on", "state = 'approved'"),
    ("subcontractor", "name", "insurance_expires_on", "state = 'approved'"),
    ("vehicle", "registration", "mot_due_on", "state = 'active'"),
    ("timesheet", "staff_id", "week_starting", "state = 'submitted'"),
    ("calibration_certificate", "serial", "due_on", "state = 'issued'"),
    ("tool_asset", "serial", "calibration_due_on", "state IN ('available', 'checked_out')"),
    ("lab_test", "sample_ref", "tested_on", "state IN ('requested', 'received')"),
    (
        "biodiversity_action",
        "action_kind",
        "due_on",
        "state IN ('planned', 'in_progress', 'overdue')",
    ),
    (
        "decommissioning_plan",
        "site_id",
        "restoration_due_on",
        "state IN ('approved', 'in_progress')",
    ),
    ("audit_finding", "clause", "due_on", "state != 'closed'"),
    ("corrective_action", "owner", "due_on", "state IN ('agreed', 'in_progress', 'done')"),
    ("compliance_obligation", "title", "review_on", "state = 'active'"),
    ("drone_flight", "pilot", "flown_on", "state = 'planned'"),
    ("obsolescence_notice", "part_ref", "last_order_on", "state != 'actioned'"),
    ("last_time_buy", "notice_id", "order_by_on", "state IN ('proposed', 'approved')"),
    ("delivery_booking", "supplier", "booked_on", "state = 'booked'"),
    ("abnormal_load", "load_ref", "movement_on", "state IN ('notified', 'approved')"),
    ("laydown_area", "name", "available_until", "state IN ('available', 'full')"),
    ("watercourse_consent", "watercourse", "expires_on", "state = 'granted'"),
    ("silt_control", "location_ref", "inspection_due_on", "state IN ('installed', 'inspected')"),
    (
        "curtailment_instruction",
        "instruction_ref",
        "ends_on",
        "state IN ('received', 'acknowledged')",
    ),
    ("export_limit", "agreement_ref", "effective_until", "state = 'active'"),
    ("ancillary_contract", "service", "ends_on", "state = 'active'"),
    ("module_replacement_programme", "site_id", "finishes_on", "state = 'in_progress'"),
    (
        "lightning_protection",
        "protection_class",
        "inspection_due_on",
        "state IN ('installed', 'inspected')",
    ),
    ("surge_device", "location_ref", "replacement_due_on", "state IN ('installed', 'degraded')"),
    ("membrane_inspection", "site_id", "next_due_on", "state IN ('scheduled', 'inspected')"),
    ("fire_risk_assessment", "site_id", "review_due_on", "state IN ('draft', 'issued')"),
    (
        "guarantee_of_origin",
        "registry_ref",
        "expires_on",
        "state IN ('applied', 'issued', 'cancelled')",
    ),
    ("complaint_case", "customer_id", "due_on", "state IN ('open', 'investigating', 'resolved')"),
    (
        "vehicle_inspection",
        "registration",
        "next_due_on",
        "state IN ('scheduled', 'inspected', 'passed')",
    ),
    ("certification_renewal", "certification", "expires_on", "state IN ('due', 'renewed')"),
    ("contract_dispute", "customer_id", "due_on", "state IN ('open', 'negotiating', 'settled')"),
    ("bank_mandate", "bank", "review_due_on", "state IN ('draft', 'active')"),
    ("shipment_plan", "carrier", "ship_on", "state IN ('planned', 'booked', 'shipped')"),
    ("stakeholder_consultation", "site_id", "closes_on", "state IN ('planned', 'open', 'closed')"),
    ("grazing_agreement", "grazer", "expires_on", "state IN ('draft', 'active')"),
    ("incident_action", "action_ref", "due_on", "state IN ('open', 'verified')"),
    ("framework_agreement", "framework_ref", "expires_on", "state IN ('draft', 'active')"),
    ("battery_augmentation", "site_id", "due_on", "state IN ('proposed', 'approved')"),
    ("tool_calibration", "tool_ref", "expires_on", "state IN ('booked', 'calibrated')"),
    ("thermal_remediation", "site_id", "due_on", "state IN ('open', 'verified')"),
    ("tracker_battery_swap", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("cable_replacement", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("earth_grid_extension", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("surge_replacement", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("culvert_clearance", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("anchor_retorque", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("storm_securing", "site_id", "due_on", "state IN ('open', 'verified')"),
    ("cracked_module_swap", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("robot_cleaner_service", "site_id", "due_on", "state IN ('open', 'completed')"),
    ("array_mowing_round", "site_id", "due_on", "state IN ('scheduled', 'completed')"),
    ("orthomosaic_delivery", "site_id", "due_on", "state IN ('open', 'delivered')"),
    ("scada_access_review", "site_id", "due_on", "state IN ('open', 'approved')"),
    ("ppa_invoice_run", "customer_id", "due_on", "state IN ('draft', 'issued')"),
    ("connection_agreement_renewal", "customer_id", "due_on", "state IN ('pending', 'approved')"),
]


def _source(name: str, label: str, due: str, where: str) -> tuple[str, str]:
    return (
        name,
        f"SELECT id, {label} AS label, {due} AS due_on FROM {name} WHERE {where} AND {due} <= ?",
    )


DIARY_SOURCES: list[tuple[str, str]] = [_source(*row) for row in _ROWS]
