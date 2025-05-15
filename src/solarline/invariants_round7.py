"""Round-seven cross-record invariants, re-read in the write lock.

Most are uniqueness rules stated as data: the fields that identify
a record, the states in which a match clashes, and the refusal
code.  The engine builds the bound-parameter query from declared
identifiers only.  Period containment for claims and endorsements
stays explicit because it compares against another record.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store

# entity, identifying fields, clash states (None = every state), code, message
_UNIQUE: tuple[tuple[str, tuple[str, ...], tuple[str, ...] | None, str, str], ...] = (
    (
        "land_lease",
        ("site_id", "parcel_ref"),
        ("draft", "active", "break_served"),
        "duplicate_live_lease",
        "parcel already held by live lease {id}",
    ),
    (
        "rent_review",
        ("lease_id",),
        ("scheduled", "proposed", "agreed"),
        "duplicate_open_review",
        "lease already has open rent review {id}",
    ),
    (
        "easement",
        ("site_id", "beneficiary", "kind"),
        ("proposed", "granted", "registered"),
        "duplicate_easement",
        "beneficiary already holds a {kind} easement {id}",
    ),
    (
        "insurance_policy",
        ("insurer", "policy_number"),
        ("draft", "active"),
        "duplicate_policy_number",
        "insurer already holds live policy {id} with this number",
    ),
    (
        "firmware_release",
        ("device_kind", "version"),
        ("draft", "approved", "released"),
        "duplicate_firmware_version",
        "version already recorded as release {id}",
    ),
    (
        "subcontractor",
        ("name", "trade"),
        ("onboarding", "approved", "suspended"),
        "duplicate_subcontractor",
        "subcontractor already recorded as {id}",
    ),
    (
        "timesheet",
        ("staff_id", "week_starting"),
        ("draft", "submitted", "approved", "paid"),
        "duplicate_timesheet",
        "staff already has timesheet {id} for this week",
    ),
    (
        "vehicle",
        ("registration",),
        ("active", "in_service", "off_road"),
        "duplicate_vehicle",
        "registration already recorded as {id}",
    ),
    (
        "tool_asset",
        ("serial",),
        ("available", "checked_out", "in_calibration"),
        "duplicate_tool_serial",
        "serial already recorded as {id}",
    ),
    ("lab_test", ("sample_ref",), None, "duplicate_lab_sample", "sample already recorded as {id}"),
    (
        "habitat_survey",
        ("site_id", "habitat_kind", "surveyed_on"),
        None,
        "duplicate_habitat_survey",
        "survey already recorded as {id}",
    ),
    (
        "biodiversity_action",
        ("site_id", "action_kind", "due_on"),
        ("planned", "in_progress", "overdue"),
        "duplicate_biodiversity_action",
        "action already recorded as {id}",
    ),
    (
        "waste_transfer_note",
        ("note_ref",),
        None,
        "duplicate_waste_note",
        "note already recorded as {id}",
    ),
    (
        "decommissioning_plan",
        ("site_id",),
        ("draft", "approved", "in_progress"),
        "duplicate_decommissioning_plan",
        "live plan already recorded as {id}",
    ),
    (
        "audit_programme",
        ("standard", "year"),
        ("planned", "in_progress", "completed"),
        "duplicate_audit_programme",
        "programme already recorded as {id}",
    ),
    (
        "compliance_obligation",
        ("title",),
        ("active", "suspended"),
        "duplicate_obligation",
        "obligation already recorded as {id}",
    ),
    (
        "defect_finding",
        ("survey_id", "defect_kind", "location_ref"),
        None,
        "duplicate_defect_finding",
        "defect already recorded as {id}",
    ),
    (
        "imagery_delivery",
        ("survey_id", "recipient"),
        None,
        "duplicate_imagery_delivery",
        "delivery already recorded as {id}",
    ),
    (
        "obsolescence_notice",
        ("part_ref", "manufacturer"),
        ("received", "assessed"),
        "duplicate_obsolescence_notice",
        "notice already recorded as {id}",
    ),
    (
        "spare_forecast",
        ("part_ref",),
        ("issued",),
        "duplicate_spare_forecast",
        "issued forecast already recorded as {id}",
    ),
    (
        "supersession",
        ("old_part_ref",),
        ("approved", "effective"),
        "duplicate_supersession",
        "supersession already recorded as {id}",
    ),
    (
        "access_track",
        ("site_id", "name"),
        ("planned", "built", "in_use"),
        "duplicate_access_track",
        "track already recorded as {id}",
    ),
    (
        "laydown_area",
        ("site_id", "name"),
        ("planned", "available", "full"),
        "duplicate_laydown_area",
        "laydown area already recorded as {id}",
    ),
    (
        "traffic_management_plan",
        ("site_id",),
        ("approved",),
        "duplicate_traffic_plan",
        "approved traffic plan already recorded as {id}",
    ),
    (
        "abnormal_load",
        ("load_ref",),
        ("notified", "approved", "moved"),
        "duplicate_abnormal_load",
        "abnormal load already recorded as {id}",
    ),
    (
        "drainage_plan",
        ("site_id",),
        ("approved", "built"),
        "duplicate_drainage_plan",
        "live drainage plan already recorded as {id}",
    ),
    (
        "watercourse_consent",
        ("consent_ref",),
        ("applied", "granted"),
        "duplicate_watercourse_consent",
        "consent already recorded as {id}",
    ),
    (
        "silt_control",
        ("site_id", "kind", "location_ref"),
        ("installed", "inspected", "failed"),
        "duplicate_silt_control",
        "silt control already recorded as {id}",
    ),
    (
        "curtailment_instruction",
        ("instruction_ref",),
        None,
        "duplicate_curtailment_instruction",
        "instruction already recorded as {id}",
    ),
    (
        "export_limit",
        ("site_id",),
        ("active",),
        "duplicate_export_limit",
        "active export limit already recorded as {id}",
    ),
    (
        "ancillary_contract",
        ("site_id", "service"),
        ("active",),
        "duplicate_ancillary_contract",
        "active ancillary contract already recorded as {id}",
    ),
    (
        "module_replacement_programme",
        ("site_id",),
        ("planned", "in_progress"),
        "duplicate_replacement_programme",
        "live replacement programme already recorded as {id}",
    ),
    (
        "yield_uplift_record",
        ("site_id", "measured_from"),
        None,
        "duplicate_yield_uplift",
        "uplift record already recorded as {id}",
    ),
    (
        "lightning_protection",
        ("site_id",),
        ("designed", "installed", "inspected"),
        "duplicate_lightning_protection",
        "live lightning protection already recorded as {id}",
    ),
    (
        "surge_device",
        ("site_id", "location_ref", "device_type"),
        ("installed", "degraded"),
        "duplicate_surge_device",
        "surge device already recorded as {id}",
    ),
)


def _claim_incident_inside_policy(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    policy = store.fetch("insurance_policy", str(row["policy_id"]))
    if policy is None:
        return
    if not (str(policy["starts_on"]) <= str(row["incident_on"]) < str(policy["ends_on"])):
        raise errors.RefusalError(
            "claim_outside_policy_period",
            "claim incident falls outside the policy period",
        )
    if str(row["notified_on"]) < str(row["incident_on"]):
        raise errors.RefusalError(
            "claim_notified_before_incident", "claim was notified before the incident"
        )


def _endorsement_effective_inside_policy(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    policy = store.fetch("insurance_policy", str(row["policy_id"]))
    if policy is None:
        return
    if not (str(policy["starts_on"]) <= str(row["effective_on"]) < str(policy["ends_on"])):
        raise errors.RefusalError(
            "endorsement_outside_policy",
            "endorsement takes effect outside the policy period",
        )


def register(catalog: engine.Catalog) -> None:
    for entity_name, fields, clash_states, code, message in _UNIQUE:
        catalog.unique_on_create(entity_name, fields, clash_states, code, message)
    catalog.on_create("claim_notice", _claim_incident_inside_policy)
    catalog.on_create("policy_endorsement", _endorsement_effective_inside_policy)
    catalog.on_transition(
        "patch_campaign",
        "running",
        catalog.unique_hook(
            "patch_campaign",
            ("site_id",),
            ("running",),
            "campaign_already_running",
            "site already has running patch campaign {id}",
        ),
    )
