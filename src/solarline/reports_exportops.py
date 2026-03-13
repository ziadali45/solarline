"""
Export operations book: Export metering, curtailment instructions and grid compliance
keep export lawful.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def exportops_book(store: store.Store, as_of: str) -> Book:
    """Export operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "export_kwh_total export_meter_reading sum:export_kwh recorded",
        "instructions_followed_total curtailment_instruction_log "
        "sum:instructions_followed acknowledged",
        "grid_compliance_certificates grid_compliance_certificate count certified",
        "reactive_kvar_dispatched reactive_power_dispatch sum:reactive_kvar dispatched",
        "frequency_response_events frequency_response_event count reviewed",
        "peak_export_kw_total export_limit_breach_review sum:peak_export_kw investigated",
        "connection_clauses_agreed connection_agreement_renewal sum:clauses_agreed approved",
        "outage_notices_sent outage_notification_dispatch sum:notices_sent sent",
        "ramp_assessments ramp_rate_assessment count passed",
        "power_quality_surveys power_quality_survey count verified",
    )
