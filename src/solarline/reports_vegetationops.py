"""
Vegetation operations book: Mowing, grazing and shading surveys keep growth clear of the
arrays.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def vegetationops_book(store: store.Store, as_of: str) -> Book:
    """Vegetation operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "mowing_hectares array_mowing_round sum:hectares_mown completed",
        "grazing_ewes sheep_grazing_rotation sum:ewes_grazing confirmed",
        "herbicide_litres herbicide_application_record sum:litres_applied recorded",
        "vegetation_shading_loss vegetation_shading_survey sum:shading_loss_bp reviewed",
        "firebreak_metres_cleared firebreak_clearance sum:firebreak_metres verified",
        "invasive_plants_treated invasive_species_treatment sum:plants_treated eradicated",
        "hedge_metres_trimmed_total hedgerow_trimming sum:hedge_metres_trimmed completed",
        "canopy_assessments tree_canopy_assessment count passed",
        "ground_cover_bp ground_cover_sowing sum:cover_established_bp accepted",
        "gullies_repaired_total erosion_control_works sum:gullies_repaired certified",
    )
