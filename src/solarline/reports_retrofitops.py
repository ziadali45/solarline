"""
Retrofit operations book: Optimizer, inverter and storage retrofits lift output from
arrays already in the ground.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def retrofitops_book(store: store.Store, as_of: str) -> Book:
    """Retrofit operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "optimizers_fitted_total optimizer_retrofit_batch sum:optimizers_fitted installed",
        "upgraded_capacity_kw_total inverter_upgrade_record sum:upgraded_capacity_kw verified",
        "bifacial_panels_fitted_total bifacial_panel_retrofit sum:bifacial_panels_fitted completed",
        "tracker_controllers_replaced tracker_controller_retrofit "
        "sum:controllers_replaced commissioned",
        "gateways_online_total monitoring_gateway_retrofit sum:gateways_online validated",
        "storage_kwh_added_total battery_storage_retrofit sum:storage_kwh_added energised",
        "combiners_rewired_total dc_combiner_rewiring sum:combiners_rewired rewired",
        "rails_strengthened_total roof_rail_reinforcement sum:rails_strengthened reinforced",
        "commissioning_tests_passed_total retrofit_commissioning_test "
        "sum:commissioning_tests_passed passed",
        "retrofit_extra_revenue_cents retrofit_yield_uplift_review "
        "sum:extra_revenue_cents accepted",
    )
