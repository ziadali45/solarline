"""Cyber and firmware operations for connected plant.

Inverters, batteries, chargers and meters run firmware that must
be patched in planned windows, portal and SCADA accounts must be
reviewed before they go stale, and the vendors behind the kit
carry a stated risk tier.  A release states its checksum so the
fleet can prove what it is running.
"""

from __future__ import annotations

from solarline import declarations

FIRMWARE_RELEASE = declarations.seated(
    "engineering",
    name="firmware_release",
    fields=(
        declarations.enum("device_kind", ("inverter", "battery", "charger", "meter")),
        declarations.text("version"),
        declarations.day("released_on"),
        declarations.text("checksum"),
        declarations.boolean("critical"),
    ),
    states=("draft", "approved", "released", "withdrawn"),
    transitions={
        "draft": ("approved", "withdrawn"),
        "approved": ("released", "withdrawn"),
        "released": ("withdrawn",),
        "withdrawn": (),
    },
    readonly_fields=("device_kind", "version", "checksum"),
    summary_fields=("device_kind", "version", "released_on"),
)

PATCH_CAMPAIGN = declarations.seated(
    "engineering",
    name="patch_campaign",
    fields=(
        declarations.ref("release_id", "firmware_release"),
        declarations.ref("site_id", "site"),
        declarations.day("scheduled_on"),
        declarations.integer("window_minutes", minimum=0),
        declarations.integer("devices_total", minimum=0),
        declarations.integer("devices_patched", minimum=0),
    ),
    states=("planned", "running", "completed", "failed", "cancelled"),
    transitions={
        "planned": ("running", "cancelled"),
        "running": ("completed", "failed"),
        "completed": (),
        "failed": (),
        "cancelled": (),
    },
    readonly_fields=("release_id", "site_id", "scheduled_on"),
    summary_fields=("release_id", "site_id", "scheduled_on", "devices_total"),
)

ACCESS_REVIEW = declarations.seated(
    "ops",
    name="access_review",
    fields=(
        declarations.text("system"),
        declarations.ref("reviewer_id", "staff"),
        declarations.day("due_on"),
        declarations.integer("accounts_reviewed", minimum=0),
        declarations.integer("accounts_revoked", minimum=0),
    ),
    states=("scheduled", "in_progress", "completed", "overdue"),
    transitions={
        "scheduled": ("in_progress", "overdue"),
        "in_progress": ("completed", "overdue"),
        "overdue": ("in_progress",),
        "completed": (),
    },
    readonly_fields=("system", "reviewer_id", "due_on"),
    summary_fields=("system", "reviewer_id", "due_on"),
)

VENDOR_RISK_ASSESSMENT = declarations.seated(
    "ops",
    name="vendor_risk_assessment",
    fields=(
        declarations.ref("supplier_id", "supplier"),
        declarations.day("assessed_on"),
        declarations.bp("score_bp"),
        declarations.enum("tier", ("low", "medium", "high", "critical")),
        declarations.day("next_due_on"),
    ),
    states=("draft", "approved", "expired"),
    transitions={
        "draft": ("approved", "expired"),
        "approved": ("expired",),
        "expired": (),
    },
    readonly_fields=("supplier_id", "assessed_on"),
    summary_fields=("supplier_id", "tier", "score_bp", "next_due_on"),
)

ENTITIES = (FIRMWARE_RELEASE, PATCH_CAMPAIGN, ACCESS_REVIEW, VENDOR_RISK_ASSESSMENT)
