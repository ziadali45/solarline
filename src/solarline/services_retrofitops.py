"""
Retrofit operations workflows: Optimizer, inverter and storage retrofits lift output
from arrays already in the ground.
"""

from __future__ import annotations

from solarline import workflow

install_optimizer_retrofit_batch = workflow.field_gate(
    "ops.manage optimizer_retrofit_batch scheduled installed optimizers_fitted < "
    "modules_targeted optimizers_fitted_short|optimizers fitted below modules "
    "targeted"
)

verify_inverter_upgrade_record = workflow.field_gate(
    "engineering.manage inverter_upgrade_record planned verified "
    "upgraded_capacity_kw < legacy_capacity_kw upgrade_capacity_short|upgraded "
    "capacity below legacy capacity"
)

complete_bifacial_panel_retrofit = workflow.field_gate(
    "ops.manage bifacial_panel_retrofit scheduled completed "
    "bifacial_panels_fitted < monofacial_panels_removed "
    "bifacial_panels_short|bifacial panels fitted below monofacial panels "
    "removed"
)

commission_tracker_controller_retrofit = workflow.field_gate(
    "ops.manage tracker_controller_retrofit planned commissioned "
    "controllers_replaced < controllers_surveyed "
    "tracker_controllers_short|tracker controllers replaced below controllers "
    "surveyed"
)

validate_monitoring_gateway_retrofit = workflow.field_gate(
    "engineering.manage monitoring_gateway_retrofit planned validated "
    "gateways_online < gateways_installed gateways_offline|monitoring gateways "
    "online below gateways installed"
)

energise_battery_storage_retrofit = workflow.field_gate(
    "commercial.manage battery_storage_retrofit installed energised "
    "storage_kwh_added < storage_kwh_designed storage_retrofit_short|storage "
    "kilowatt hours added below design"
)

rewire_dc_combiner_rewiring = workflow.field_gate(
    "engineering.manage dc_combiner_rewiring open rewired combiners_rewired < "
    "combiners_surveyed combiners_unrewired|combiners rewired below combiners "
    "surveyed"
)

reinforce_roof_rail_reinforcement = workflow.field_gate(
    "ops.manage roof_rail_reinforcement open reinforced rails_strengthened < "
    "rails_assessed rails_unstrengthened|roof rails strengthened below rails "
    "assessed"
)

pass_retrofit_commissioning_test = workflow.field_gate(
    "engineering.manage retrofit_commissioning_test booked passed "
    "commissioning_tests_passed < commissioning_tests_required "
    "commissioning_tests_short|commissioning tests passed below tests required"
)

accept_retrofit_yield_uplift_review = workflow.field_gate(
    "finance.manage retrofit_yield_uplift_review draft accepted yield_uplift_bp "
    "< uplift_forecast_bp yield_uplift_short|retrofit yield uplift below "
    "forecast"
)
