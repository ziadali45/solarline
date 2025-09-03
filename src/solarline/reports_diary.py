"""Diary deadline sources: one literal query per operational area.

Each source selects id, label and due_on for records falling due
on or before the diary day.  Queries are literal and bound; the
diary book in reports.py runs them in order.
"""

from __future__ import annotations

DIARY_SOURCES: list[tuple[str, str]] = [
    (
        "task",
        "SELECT id, title AS label, due_on FROM task "
        "WHERE state IN ('open', 'doing') AND due_on <= ?",
    ),
    (
        "fault_ticket",
        "SELECT id, summary AS label, due_on FROM fault_ticket "
        "WHERE state IN ('open', 'triaged', 'in_progress') AND due_on <= ?",
    ),
    (
        "maintenance_plan",
        "SELECT id, kind AS label, next_due_on AS due_on FROM maintenance_plan "
        "WHERE state = 'active' AND next_due_on <= ?",
    ),
    (
        "invoice",
        "SELECT id, number AS label, due_on FROM invoice "
        "WHERE state IN ('issued', 'part_paid', 'overdue') AND due_on <= ?",
    ),
    (
        "quote",
        "SELECT id, customer_id AS label, valid_until AS due_on FROM quote "
        "WHERE state = 'sent' AND valid_until <= ?",
    ),
    (
        "permit",
        "SELECT id, kind AS label, expires_on AS due_on FROM permit "
        "WHERE state = 'approved' AND expires_on IS NOT NULL AND expires_on <= ?",
    ),
    (
        "service_contract",
        "SELECT id, tier AS label, ends_on AS due_on FROM service_contract "
        "WHERE state = 'active' AND ends_on <= ?",
    ),
    (
        "training_record",
        "SELECT id, course AS label, expires_on AS due_on FROM training_record "
        "WHERE state = 'verified' AND expires_on <= ?",
    ),
    (
        "ppe_item",
        "SELECT id, kind AS label, inspection_due_on AS due_on FROM ppe_item "
        "WHERE state = 'issued' AND inspection_due_on <= ?",
    ),
    (
        "purchase_order",
        "SELECT id, number AS label, expected_on AS due_on FROM purchase_order "
        "WHERE state IN ('sent', 'acknowledged', 'part_received') AND expected_on <= ?",
    ),
    (
        "contract_renewal",
        "SELECT id, contract_id AS label, offered_on AS due_on FROM contract_renewal "
        "WHERE state = 'offered' AND offered_on <= ?",
    ),
    (
        "sales_activity",
        "SELECT id, kind AS label, due_on FROM sales_activity "
        "WHERE state = 'planned' AND due_on <= ?",
    ),
    (
        "campaign",
        "SELECT id, name AS label, ends_on AS due_on FROM campaign "
        "WHERE state = 'running' AND ends_on <= ?",
    ),
    (
        "tariff_plan",
        "SELECT id, plan_code AS label, valid_until AS due_on FROM tariff_plan "
        "WHERE state = 'active' AND valid_until <= ?",
    ),
    (
        "member_bill",
        "SELECT id, member_id AS label, due_on FROM member_bill "
        "WHERE state IN ('issued', 'overdue') AND due_on <= ?",
    ),
    (
        "charging_tariff",
        "SELECT id, name AS label, valid_until AS due_on FROM charging_tariff "
        "WHERE state = 'active' AND valid_until <= ?",
    ),
    (
        "allocation_period",
        "SELECT id, community_id AS label, period_end AS due_on FROM allocation_period "
        "WHERE state = 'draft' AND period_end <= ?",
    ),
    (
        "lead",
        "SELECT id, contact_name AS label, next_action_on AS due_on FROM lead "
        "WHERE state IN ('new', 'nurture', 'qualified') AND next_action_on <= ?",
    ),
    (
        "land_lease",
        "SELECT id, parcel_ref AS label, ends_on AS due_on FROM land_lease "
        "WHERE state IN ('active', 'break_served') AND ends_on <= ?",
    ),
    (
        "rent_review",
        "SELECT id, lease_id AS label, review_on AS due_on FROM rent_review "
        "WHERE state IN ('scheduled', 'proposed', 'agreed') AND review_on <= ?",
    ),
    (
        "reinstatement_bond",
        "SELECT id, provider AS label, expires_on AS due_on FROM reinstatement_bond "
        "WHERE state = 'active' AND expires_on <= ?",
    ),
    (
        "easement",
        "SELECT id, beneficiary AS label, expires_on AS due_on FROM easement "
        "WHERE state IN ('granted', 'registered') AND expires_on IS NOT NULL AND expires_on <= ?",
    ),
    (
        "insurance_policy",
        "SELECT id, policy_number AS label, ends_on AS due_on FROM insurance_policy "
        "WHERE state = 'active' AND ends_on <= ?",
    ),
    (
        "claim_notice",
        "SELECT id, policy_id AS label, notified_on AS due_on FROM claim_notice "
        "WHERE state = 'notified' AND notified_on <= ?",
    ),
    (
        "patch_campaign",
        "SELECT id, site_id AS label, scheduled_on AS due_on FROM patch_campaign "
        "WHERE state = 'planned' AND scheduled_on <= ?",
    ),
    (
        "access_review",
        "SELECT id, system AS label, due_on FROM access_review "
        "WHERE state IN ('scheduled', 'in_progress', 'overdue') AND due_on <= ?",
    ),
    (
        "vendor_risk_assessment",
        "SELECT id, supplier_id AS label, next_due_on AS due_on FROM vendor_risk_assessment "
        "WHERE state = 'approved' AND next_due_on <= ?",
    ),
    (
        "subcontractor",
        "SELECT id, name AS label, insurance_expires_on AS due_on FROM subcontractor "
        "WHERE state = 'approved' AND insurance_expires_on <= ?",
    ),
    (
        "vehicle",
        "SELECT id, registration AS label, mot_due_on AS due_on FROM vehicle "
        "WHERE state = 'active' AND mot_due_on <= ?",
    ),
    (
        "timesheet",
        "SELECT id, staff_id AS label, week_starting AS due_on FROM timesheet "
        "WHERE state = 'submitted' AND week_starting <= ?",
    ),
    (
        "calibration_certificate",
        "SELECT id, serial AS label, due_on FROM calibration_certificate "
        "WHERE state = 'issued' AND due_on <= ?",
    ),
    (
        "tool_asset",
        "SELECT id, serial AS label, calibration_due_on AS due_on FROM tool_asset "
        "WHERE state IN ('available', 'checked_out') AND calibration_due_on <= ?",
    ),
    (
        "lab_test",
        "SELECT id, sample_ref AS label, tested_on AS due_on FROM lab_test "
        "WHERE state IN ('requested', 'received') AND tested_on <= ?",
    ),
    (
        "biodiversity_action",
        "SELECT id, action_kind AS label, due_on FROM biodiversity_action "
        "WHERE state IN ('planned', 'in_progress', 'overdue') AND due_on <= ?",
    ),
    (
        "decommissioning_plan",
        "SELECT id, site_id AS label, restoration_due_on AS due_on FROM decommissioning_plan "
        "WHERE state IN ('approved', 'in_progress') AND restoration_due_on <= ?",
    ),
    (
        "audit_finding",
        "SELECT id, clause AS label, due_on FROM audit_finding "
        "WHERE state != 'closed' AND due_on <= ?",
    ),
    (
        "corrective_action",
        "SELECT id, owner AS label, due_on FROM corrective_action "
        "WHERE state IN ('agreed', 'in_progress', 'done') AND due_on <= ?",
    ),
    (
        "compliance_obligation",
        "SELECT id, title AS label, review_on AS due_on FROM compliance_obligation "
        "WHERE state = 'active' AND review_on <= ?",
    ),
    (
        "drone_flight",
        "SELECT id, pilot AS label, flown_on AS due_on FROM drone_flight "
        "WHERE state = 'planned' AND flown_on <= ?",
    ),
    (
        "obsolescence_notice",
        "SELECT id, part_ref AS label, last_order_on AS due_on FROM obsolescence_notice "
        "WHERE state != 'actioned' AND last_order_on <= ?",
    ),
    (
        "last_time_buy",
        "SELECT id, notice_id AS label, order_by_on AS due_on FROM last_time_buy "
        "WHERE state IN ('proposed', 'approved') AND order_by_on <= ?",
    ),
    (
        "delivery_booking",
        "SELECT id, supplier AS label, booked_on AS due_on FROM delivery_booking "
        "WHERE state = 'booked' AND booked_on <= ?",
    ),
    (
        "abnormal_load",
        "SELECT id, load_ref AS label, movement_on AS due_on FROM abnormal_load "
        "WHERE state IN ('notified', 'approved') AND movement_on <= ?",
    ),
    (
        "laydown_area",
        "SELECT id, name AS label, available_until AS due_on FROM laydown_area "
        "WHERE state IN ('available', 'full') AND available_until <= ?",
    ),
    (
        "watercourse_consent",
        "SELECT id, watercourse AS label, expires_on AS due_on FROM watercourse_consent "
        "WHERE state = 'granted' AND expires_on <= ?",
    ),
    (
        "silt_control",
        "SELECT id, location_ref AS label, inspection_due_on AS due_on FROM silt_control "
        "WHERE state IN ('installed', 'inspected') AND inspection_due_on <= ?",
    ),
    (
        "curtailment_instruction",
        "SELECT id, instruction_ref AS label, ends_on AS due_on FROM curtailment_instruction "
        "WHERE state IN ('received', 'acknowledged') AND ends_on <= ?",
    ),
    (
        "export_limit",
        "SELECT id, agreement_ref AS label, effective_until AS due_on FROM export_limit "
        "WHERE state = 'active' AND effective_until <= ?",
    ),
    (
        "ancillary_contract",
        "SELECT id, service AS label, ends_on AS due_on FROM ancillary_contract "
        "WHERE state = 'active' AND ends_on <= ?",
    ),
    (
        "module_replacement_programme",
        "SELECT id, site_id AS label, finishes_on AS due_on FROM module_replacement_programme "
        "WHERE state = 'in_progress' AND finishes_on <= ?",
    ),
    (
        "lightning_protection",
        "SELECT id, protection_class AS label, inspection_due_on AS due_on "
        "FROM lightning_protection "
        "WHERE state IN ('installed', 'inspected') AND inspection_due_on <= ?",
    ),
    (
        "surge_device",
        "SELECT id, location_ref AS label, replacement_due_on AS due_on FROM surge_device "
        "WHERE state IN ('installed', 'degraded') AND replacement_due_on <= ?",
    ),
    (
        "membrane_inspection",
        "SELECT id, site_id AS label, next_due_on AS due_on "
        "FROM membrane_inspection WHERE state IN ('scheduled', 'inspected') AND next_due_on <= ?",
    ),
    (
        "fire_risk_assessment",
        "SELECT id, site_id AS label, review_due_on AS due_on "
        "FROM fire_risk_assessment WHERE state IN ('draft', 'issued') AND review_due_on <= ?",
    ),
    (
        "guarantee_of_origin",
        "SELECT id, registry_ref AS label, expires_on AS due_on "
        "FROM guarantee_of_origin WHERE state IN ('applied', 'issued', 'cancelled') "
        "AND expires_on <= ?",
    ),
    (
        "complaint_case",
        "SELECT id, customer_id AS label, due_on AS due_on "
        "FROM complaint_case WHERE state IN ('open', 'investigating', 'resolved') "
        "AND due_on <= ?",
    ),
    (
        "vehicle_inspection",
        "SELECT id, registration AS label, next_due_on AS due_on "
        "FROM vehicle_inspection WHERE state IN ('scheduled', 'inspected', 'passed') "
        "AND next_due_on <= ?",
    ),
    (
        "certification_renewal",
        "SELECT id, certification AS label, expires_on AS due_on "
        "FROM certification_renewal WHERE state IN ('due', 'renewed') "
        "AND expires_on <= ?",
    ),
    (
        "contract_dispute",
        "SELECT id, customer_id AS label, due_on AS due_on "
        "FROM contract_dispute WHERE state IN ('open', 'negotiating', 'settled') "
        "AND due_on <= ?",
    ),
    (
        "bank_mandate",
        "SELECT id, bank AS label, review_due_on AS due_on "
        "FROM bank_mandate WHERE state IN ('draft', 'active') "
        "AND review_due_on <= ?",
    ),
    (
        "shipment_plan",
        "SELECT id, carrier AS label, ship_on AS due_on "
        "FROM shipment_plan WHERE state IN ('planned', 'booked', 'shipped') "
        "AND ship_on <= ?",
    ),
]
