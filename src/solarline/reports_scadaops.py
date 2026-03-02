"""
SCADA operations book: Alarms, historian backfills and tag mapping keep plant data
trustworthy.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def scadaops_book(store: store.Store, as_of: str) -> Book:
    """SCADA operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "alarms_triaged_total scada_alarm_triage sum:alarms_triaged completed",
        "historian_records_backfilled historian_data_backfill sum:records_backfilled verified",
        "rtus_polled_total rtu_polling_audit sum:rtus_polled passed",
        "time_sync_checks scada_time_sync_check count validated",
        "tag_mapping_reviews tag_mapping_review count reviewed",
        "latency_probes network_latency_probe count measured",
        "completeness_score_total data_completeness_report sum:completeness_score_bp published",
        "commands_acknowledged_total inverter_control_command sum:commands_acknowledged dispatched",
        "scada_accounts_reviewed scada_access_review sum:accounts_reviewed approved",
        "threshold_changes_total alarm_threshold_tuning sum:threshold_changes authorised",
    )
