"""Water and drainage: flood risk, attenuation, consents, silt.

Panels change runoff.  Flood assessments state the design event,
drainage plans state attenuation volume against the calculated
requirement, watercourse consents name their expiry, and silt
controls are inspected before they fail into the ditch.
"""

from __future__ import annotations

from solarline import declarations

FLOOD_RISK_ASSESSMENT = declarations.seated(
    "engineering",
    name="flood_risk_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("assessed_on"),
        declarations.integer("design_event_years", minimum=1),
        declarations.integer("peak_depth_mm", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("commissioned", "in_progress", "issued"),
    transitions={
        "commissioned": ("in_progress",),
        "in_progress": ("issued",),
        "issued": (),
    },
    readonly_fields=("site_id", "assessed_on"),
    summary_fields=("site_id", "design_event_years", "peak_depth_mm", "verdict"),
)

DRAINAGE_PLAN = declarations.seated(
    "engineering",
    name="drainage_plan",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("impermeable_area_m2", minimum=0),
        declarations.integer("design_rainfall_mm", minimum=0),
        declarations.integer("attenuation_m3", minimum=0),
        declarations.integer("discharge_limit_lps", minimum=0),
    ),
    states=("draft", "approved", "built", "superseded"),
    transitions={
        "draft": ("approved",),
        "approved": ("built", "superseded"),
        "built": ("superseded",),
        "superseded": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "impermeable_area_m2", "attenuation_m3"),
)

WATERCOURSE_CONSENT = declarations.seated(
    "engineering",
    name="watercourse_consent",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("watercourse"),
        declarations.text("consent_ref"),
        declarations.day("granted_on"),
        declarations.day("expires_on"),
    ),
    states=("applied", "granted", "expired", "refused"),
    transitions={
        "applied": ("granted", "refused"),
        "granted": ("expired",),
        "expired": (),
        "refused": (),
    },
    readonly_fields=("site_id", "watercourse", "consent_ref"),
    summary_fields=("site_id", "watercourse", "consent_ref", "expires_on"),
)

SILT_CONTROL = declarations.seated(
    "ops",
    name="silt_control",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("kind", ("silt_fence", "check_dam", "settlement_pond", "bund")),
        declarations.text("location_ref"),
        declarations.day("installed_on"),
        declarations.day("inspection_due_on"),
    ),
    states=("installed", "inspected", "failed", "removed"),
    transitions={
        "installed": ("inspected", "failed", "removed"),
        "inspected": ("failed", "removed"),
        "failed": ("installed", "removed"),
        "removed": (),
    },
    readonly_fields=("site_id", "kind", "location_ref"),
    summary_fields=("site_id", "kind", "location_ref", "inspection_due_on"),
)

WATER_QUALITY_SAMPLE = declarations.seated(
    "engineering",
    name="water_quality_sample",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("sampled_on"),
        declarations.integer("turbidity_ntu_x10", minimum=0),
        declarations.integer("ph_x100", minimum=0),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("taken", "analysed", "reported"),
    transitions={
        "taken": ("analysed",),
        "analysed": ("reported",),
        "reported": (),
    },
    readonly_fields=("site_id", "sampled_on"),
    summary_fields=("site_id", "sampled_on", "turbidity_ntu_x10", "verdict"),
)

ENTITIES = (
    FLOOD_RISK_ASSESSMENT,
    DRAINAGE_PLAN,
    WATERCOURSE_CONSENT,
    SILT_CONTROL,
    WATER_QUALITY_SAMPLE,
)
