"""Wind operations workflows: Anemometer checks, uplift reviews and storm securing keep
arrays rated for wind."""

from __future__ import annotations

from solarline import workflow

verify_anemometer_check = workflow.field_gate(
    "engineering.manage anemometer_check planned verified reading_error_bp > "
    "error_limit_bp anemometer_error_over|anemometer error above the limit"
)

accept_uplift_review = workflow.field_gate(
    "engineering.manage uplift_review draft accepted resistance_bp < "
    "uplift_demand_bp uplift_resistance_short|uplift resistance below wind "
    "demand"
)

verify_storm_securing = workflow.field_gate(
    "ops.manage storm_securing open verified items_secured < items_required "
    "storm_securing_incomplete|storm items secured below those required"
)

review_wind_damage_survey = workflow.field_gate(
    "ops.manage wind_damage_survey booked reviewed panels_damaged > "
    "panels_checked wind_damage_over|wind damaged panels above panels checked"
)

complete_clamp_replacement = workflow.field_gate(
    "ops.manage clamp_replacement open completed clamps_replaced < clamps_due "
    "clamp_replacement_short|clamps replaced below those due"
)
