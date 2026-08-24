"""
Access operations book: Track repairs, gate maintenance and bridge inspections keep
access safe.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def accessops_book(store: store.Store, as_of: str) -> Book:
    """Access operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "track_metres_repaired track_repair_record sum:metres_repaired completed",
        "gates_serviced gate_maintenance_record sum:gates_serviced completed",
        "bridges_checked bridge_inspection_record sum:bridges_checked passed",
        "signs_checked wayfinding_sign_audit sum:signs_checked reviewed",
        "gritting_routes winter_gritting_round sum:routes_gritted completed",
    )
