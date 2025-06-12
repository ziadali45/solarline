"""Quality assurance: calibration, lab tests and structural sign-off.

Torque wrenches and multimeters drift, soil resistivity decides
earthing design, and a roof either carries the array or it does
not.  Certificates state their due day, lab results state the
measured value with its unit, and a tool past calibration cannot
be checked out to site.
"""

from __future__ import annotations

from solarline import declarations

CALIBRATION_CERTIFICATE = declarations.seated(
    "engineering",
    name="calibration_certificate",
    fields=(
        declarations.text("instrument"),
        declarations.text("serial"),
        declarations.day("calibrated_on"),
        declarations.day("due_on"),
        declarations.text("lab"),
        declarations.enum("result", ("pass", "adjust", "fail")),
    ),
    states=("issued", "expired", "withdrawn"),
    transitions={
        "issued": ("expired", "withdrawn"),
        "expired": (),
        "withdrawn": (),
    },
    readonly_fields=("instrument", "serial", "calibrated_on"),
    summary_fields=("instrument", "serial", "due_on", "result"),
)

LAB_TEST = declarations.seated(
    "engineering",
    name="lab_test",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("sample_ref"),
        declarations.enum(
            "test_kind",
            ("soil_resistivity", "module_flash", "el_imaging", "water_quality"),
        ),
        declarations.day("tested_on"),
        declarations.integer("measured_value", minimum=0),
        declarations.text("unit"),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("requested", "received", "reported"),
    transitions={
        "requested": ("received",),
        "received": ("reported",),
        "reported": (),
    },
    readonly_fields=("site_id", "sample_ref", "test_kind"),
    summary_fields=("site_id", "sample_ref", "test_kind", "verdict"),
)

STRUCTURAL_ASSESSMENT = declarations.seated(
    "engineering",
    name="structural_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("structure_kind", ("roof", "ground_mount", "carport")),
        declarations.day("assessed_on"),
        declarations.integer("design_load_pa", minimum=0),
        declarations.bp("reserve_bp"),
        declarations.enum("verdict", ("pass", "marginal", "fail")),
    ),
    states=("commissioned", "in_progress", "issued"),
    transitions={
        "commissioned": ("in_progress",),
        "in_progress": ("issued",),
        "issued": (),
    },
    readonly_fields=("site_id", "structure_kind", "assessed_on"),
    summary_fields=("site_id", "structure_kind", "verdict", "reserve_bp"),
)

TOOL_ASSET = declarations.seated(
    "ops",
    name="tool_asset",
    fields=(
        declarations.text("name"),
        declarations.text("serial"),
        declarations.enum("category", ("torque", "crimp", "multimeter", "thermal_camera")),
        declarations.day("calibration_due_on"),
        declarations.text("location"),
    ),
    states=("available", "checked_out", "in_calibration", "retired"),
    transitions={
        "available": ("checked_out", "in_calibration", "retired"),
        "checked_out": ("available", "in_calibration"),
        "in_calibration": ("available", "retired"),
        "retired": (),
    },
    readonly_fields=("name", "serial", "category"),
    summary_fields=("name", "serial", "category", "calibration_due_on"),
)

ENTITIES = (CALIBRATION_CERTIFICATE, LAB_TEST, STRUCTURAL_ASSESSMENT, TOOL_ASSET)
