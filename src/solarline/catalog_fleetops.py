"""
Fleet operations: Vans carry crews and kit: inspections, fuel, licences and servicing
stay road-legal and costed.
"""

from __future__ import annotations

from solarline import declarations

VEHICLE_INSPECTION = declarations.chain(
    "ops",
    name="vehicle_inspection",
    fields=declarations.field_spec(
        "text:registration",
        "day:inspected_on",
        "int:odometer_km",
        "int:defect_count",
        "day:next_due_on",
    ),
    states=("scheduled", "inspected", "passed", "failed"),
    readonly_fields=("registration", "inspected_on"),
    summary_fields=("registration", "inspected_on", "odometer_km", "defect_count"),
    unique_fields=("registration", "inspected_on"),
)

FUEL_LOG = declarations.chain(
    "ops",
    name="fuel_log",
    fields=declarations.field_spec(
        "text:registration",
        "day:filled_on",
        "int:litres_x10",
        "cents:cost_cents",
        "int:odometer_km",
    ),
    states=("recorded", "checked", "posted"),
    readonly_fields=("registration", "filled_on"),
    summary_fields=("registration", "filled_on", "litres_x10", "cost_cents"),
    unique_fields=("registration", "filled_on", "odometer_km"),
)

DRIVER_LICENCE_CHECK = declarations.chain(
    "ops",
    name="driver_licence_check",
    fields=declarations.field_spec(
        "ref:staff_id:staff", "text:licence_ref", "day:checked_on", "day:expires_on", "int:points"
    ),
    states=("due", "checked", "expired"),
    readonly_fields=("staff_id", "licence_ref"),
    summary_fields=("staff_id", "licence_ref", "checked_on", "expires_on"),
    unique_fields=("staff_id", "licence_ref"),
)

VEHICLE_SERVICE_RECORD = declarations.chain(
    "ops",
    name="vehicle_service_record",
    fields=declarations.field_spec(
        "text:registration",
        "day:serviced_on",
        "int:odometer_km",
        "cents:cost_cents",
        "day:next_due_on",
    ),
    states=("booked", "serviced", "closed"),
    readonly_fields=("registration", "serviced_on"),
    summary_fields=("registration", "serviced_on", "odometer_km", "cost_cents"),
    unique_fields=("registration", "serviced_on"),
)

ENTITIES = (VEHICLE_INSPECTION, FUEL_LOG, DRIVER_LICENCE_CHECK, VEHICLE_SERVICE_RECORD)
