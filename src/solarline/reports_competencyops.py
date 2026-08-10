"""
Competency operations book: Authorisations, refresher training and assessments keep
crews qualified.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def competencyops_book(store: store.Store, as_of: str) -> Book:
    """Competency operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "authorisation_renewals authorisation_renewal_record sum:renewals_done completed",
        "refresher_staff_trained refresher_training_batch sum:staff_trained completed",
        "competency_assessed competency_assessment_record sum:assessed reviewed",
        "permit_holders_checked permit_holder_audit sum:holders_checked reviewed",
        "inductions_done induction_completion_record sum:inductions_done completed",
    )
