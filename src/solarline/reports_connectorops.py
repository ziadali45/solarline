"""
Connector operations book: Connector torque checks, mating audits and replacement
batches keep joints cool.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def connectorops_book(store: store.Store, as_of: str) -> Book:
    """Connector operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "connectors_checked connector_torque_check sum:connectors_checked passed",
        "pairs_audited mating_audit_record sum:pairs_audited reviewed",
        "connector_cost_cents connector_replacement_batch sum:cost_cents completed",
        "contact_resistance_uohm contact_resistance_survey sum:resistance_uohm reviewed",
        "crimps_tested crimp_quality_check sum:crimps_tested passed",
    )
