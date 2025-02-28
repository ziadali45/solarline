"""Round-seven cross-record invariants, re-read in the write lock.

One live lease per parcel at a site, one open rent review per
lease, and an easement kind held once per beneficiary at a site:
the duplicates that would double-count rent or corridor rights.
"""

from __future__ import annotations

from solarline import declarations, engine, errors, store


def _single_live_lease_per_parcel(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM land_lease WHERE site_id = ? AND parcel_ref = ? "
        "AND state IN ('draft', 'active', 'break_served') AND id != ? LIMIT 1",
        (row["site_id"], row["parcel_ref"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_live_lease",
            f"parcel already held by live lease {clash['id']}",
        )


def _single_open_review_per_lease(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM rent_review WHERE lease_id = ? "
        "AND state IN ('scheduled', 'proposed', 'agreed') AND id != ? LIMIT 1",
        (row["lease_id"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_open_review",
            f"lease already has open rent review {clash['id']}",
        )


def _easement_kind_once_per_beneficiary(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM easement WHERE site_id = ? AND beneficiary = ? "
        "AND kind = ? AND state != 'lapsed' AND id != ? LIMIT 1",
        (row["site_id"], row["beneficiary"], row["kind"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_easement",
            f"beneficiary already holds a {row['kind']} easement {clash['id']}",
        )


def _policy_number_once_per_insurer(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM insurance_policy WHERE insurer = ? AND policy_number = ? "
        "AND state IN ('draft', 'active') AND id != ? LIMIT 1",
        (row["insurer"], row["policy_number"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_policy_number",
            f"insurer already holds live policy {clash['id']} with this number",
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


def _release_version_once_per_kind(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM firmware_release WHERE device_kind = ? AND version = ? "
        "AND state != 'withdrawn' AND id != ? LIMIT 1",
        (row["device_kind"], row["version"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_firmware_version",
            f"version already recorded as release {clash['id']}",
        )


def _single_running_campaign_per_site(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM patch_campaign WHERE site_id = ? AND state = 'running' AND id != ? LIMIT 1",
        (row["site_id"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "campaign_already_running",
            f"site already has running patch campaign {clash['id']}",
        )


def _subcontractor_once_per_trade(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM subcontractor WHERE name = ? AND trade = ? "
        "AND state != 'offboarded' AND id != ? LIMIT 1",
        (row["name"], row["trade"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_subcontractor",
            f"subcontractor already recorded as {clash['id']}",
        )


def _timesheet_once_per_staff_week(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM timesheet WHERE staff_id = ? AND week_starting = ? "
        "AND state != 'rejected' AND id != ? LIMIT 1",
        (row["staff_id"], row["week_starting"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_timesheet",
            f"staff already has timesheet {clash['id']} for this week",
        )


def _vehicle_registration_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM vehicle WHERE registration = ? AND state != 'retired' AND id != ? LIMIT 1",
        (row["registration"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_vehicle", f"registration already recorded as {clash['id']}"
        )


def _tool_serial_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM tool_asset WHERE serial = ? AND state != 'retired' AND id != ? LIMIT 1",
        (row["serial"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_tool_serial", f"serial already recorded as {clash['id']}"
        )


def _lab_sample_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM lab_test WHERE sample_ref = ? AND id != ? LIMIT 1",
        (row["sample_ref"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_lab_sample", f"sample already recorded as {clash['id']}"
        )


def _habitat_survey_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM habitat_survey WHERE site_id = ? AND habitat_kind = ? "
        "AND surveyed_on = ? AND id != ? LIMIT 1",
        (row["site_id"], row["habitat_kind"], row["surveyed_on"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_habitat_survey", f"survey already recorded as {clash['id']}"
        )


def _biodiversity_action_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM biodiversity_action WHERE site_id = ? "
        "AND action_kind = ? AND due_on = ? AND state != 'completed' "
        "AND id != ? LIMIT 1",
        (row["site_id"], row["action_kind"], row["due_on"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_biodiversity_action",
            f"action already recorded as {clash['id']}",
        )


def _waste_note_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM waste_transfer_note WHERE note_ref = ? AND id != ? LIMIT 1",
        (row["note_ref"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError("duplicate_waste_note", f"note already recorded as {clash['id']}")


def _single_live_decommissioning(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM decommissioning_plan WHERE site_id = ? "
        "AND state != 'completed' AND id != ? LIMIT 1",
        (row["site_id"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_decommissioning_plan",
            f"live plan already recorded as {clash['id']}",
        )


def _audit_programme_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM audit_programme WHERE standard = ? AND year = ? "
        "AND state != 'cancelled' AND id != ? LIMIT 1",
        (row["standard"], row["year"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_audit_programme", f"programme already recorded as {clash['id']}"
        )


def _obligation_title_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM compliance_obligation WHERE title = ? "
        "AND state != 'retired' AND id != ? LIMIT 1",
        (row["title"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_obligation", f"obligation already recorded as {clash['id']}"
        )


def _defect_location_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM defect_finding WHERE survey_id = ? "
        "AND defect_kind = ? AND location_ref = ? AND id != ? LIMIT 1",
        (row["survey_id"], row["defect_kind"], row["location_ref"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_defect_finding", f"defect already recorded as {clash['id']}"
        )


def _imagery_delivery_once(
    store: store.Store, entity: declarations.Entity, row: store.Row, actor: str
) -> None:
    clash = store.query_one(
        "SELECT id FROM imagery_delivery WHERE survey_id = ? AND recipient = ? AND id != ? LIMIT 1",
        (row["survey_id"], row["recipient"], row["id"]),
    )
    if clash is not None:
        raise errors.RefusalError(
            "duplicate_imagery_delivery",
            f"delivery already recorded as {clash['id']}",
        )


def register(catalog: engine.Catalog) -> None:
    catalog.on_create("land_lease", _single_live_lease_per_parcel)
    catalog.on_create("rent_review", _single_open_review_per_lease)
    catalog.on_create("easement", _easement_kind_once_per_beneficiary)
    catalog.on_create("insurance_policy", _policy_number_once_per_insurer)
    catalog.on_create("claim_notice", _claim_incident_inside_policy)
    catalog.on_create("policy_endorsement", _endorsement_effective_inside_policy)
    catalog.on_create("firmware_release", _release_version_once_per_kind)
    catalog.on_transition("patch_campaign", "running", _single_running_campaign_per_site)
    catalog.on_create("subcontractor", _subcontractor_once_per_trade)
    catalog.on_create("timesheet", _timesheet_once_per_staff_week)
    catalog.on_create("vehicle", _vehicle_registration_once)
    catalog.on_create("tool_asset", _tool_serial_once)
    catalog.on_create("lab_test", _lab_sample_once)
    catalog.on_create("habitat_survey", _habitat_survey_once)
    catalog.on_create("biodiversity_action", _biodiversity_action_once)
    catalog.on_create("waste_transfer_note", _waste_note_once)
    catalog.on_create("decommissioning_plan", _single_live_decommissioning)
    catalog.on_create("audit_programme", _audit_programme_once)
    catalog.on_create("compliance_obligation", _obligation_title_once)
    catalog.on_create("defect_finding", _defect_location_once)
    catalog.on_create("imagery_delivery", _imagery_delivery_once)
