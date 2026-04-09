"""
Recycling operations book: Module batches, material recovery and waste manifests keep
end-of-life kit accounted.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def recyclingops_book(store: store.Store, as_of: str) -> Book:
    """Recycling operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "modules_recycled module_recycling_batch sum:modules_recycled processed",
        "glass_tonnes glass_recovery_yield sum:tonnes_glass verified",
        "frames_recovered aluminium_frame_recovery sum:frames_recovered completed",
        "drums_shipped hazardous_waste_manifest sum:drums_shipped verified",
        "panels_graded panel_reuse_grading sum:panels_graded graded",
        "contractor_audits recycling_contractor_audit count accepted",
        "cells_shipped battery_recycling_shipment sum:cells_shipped consigned",
        "silicon_trials silicon_recovery_trial count reviewed",
        "eol_provision_cents end_of_life_provision sum:provision_cents accepted",
        "waste_removal_cents decommissioning_waste_plan sum:removal_cents completed",
    )
