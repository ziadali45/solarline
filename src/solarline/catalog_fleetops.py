"""
Fleet operations: Vans carry crews and kit: inspections, fuel, licences and servicing
stay road-legal and costed.
"""

from __future__ import annotations

from solarline import declarations

VEHICLE_INSPECTION = declarations.chain(
    "ops",
    name="vehicle_inspection",
    fields=(
        declarations.text("registration"),
        declarations.day("inspected_on"),
        declarations.integer("odometer_km", minimum=0),
        declarations.integer("defect_count", minimum=0),
        declarations.day("next_due_on"),
    ),
    states=("scheduled", "inspected", "passed", "failed"),
    readonly_fields=("registration", "inspected_on"),
    summary_fields=("registration", "inspected_on", "odometer_km", "defect_count"),
    unique_fields=("registration", "inspected_on"),
)

FUEL_LOG = declarations.chain(
    "ops",
    name="fuel_log",
    fields=(
        declarations.text("registration"),
        declarations.day("filled_on"),
        declarations.integer("litres_x10", minimum=0),
        declarations.cents("cost_cents", minimum=0),
        declarations.integer("odometer_km", minimum=0),
    ),
    states=("recorded", "checked", "posted"),
    readonly_fields=("registration", "filled_on"),
    summary_fields=("registration", "filled_on", "litres_x10", "cost_cents"),
    unique_fields=("registration", "filled_on", "odometer_km"),
)

DRIVER_LICENCE_CHECK = declarations.chain(
    "ops",
    name="driver_licence_check",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.text("licence_ref"),
        declarations.day("checked_on"),
        declarations.day("expires_on"),
        declarations.integer("points", minimum=0),
    ),
    states=("due", "checked", "expired"),
    readonly_fields=("staff_id", "licence_ref"),
    summary_fields=("staff_id", "licence_ref", "checked_on", "expires_on"),
    unique_fields=("staff_id", "licence_ref"),
)

VEHICLE_SERVICE_RECORD = declarations.chain(
    "ops",
    name="vehicle_service_record",
    fields=(
        declarations.text("registration"),
        declarations.day("serviced_on"),
        declarations.integer("odometer_km", minimum=0),
        declarations.cents("cost_cents", minimum=0),
        declarations.day("next_due_on"),
    ),
    states=("booked", "serviced", "closed"),
    readonly_fields=("registration", "serviced_on"),
    summary_fields=("registration", "serviced_on", "odometer_km", "cost_cents"),
    unique_fields=("registration", "serviced_on"),
)

ENTITIES = (VEHICLE_INSPECTION, FUEL_LOG, DRIVER_LICENCE_CHECK, VEHICLE_SERVICE_RECORD)
