"""
Stocktake operations: Cycle counts, variance reviews and obsolescence checks keep stock
truthful.
"""

from __future__ import annotations

from solarline import declarations

CYCLE_COUNT_RECORD = declarations.site_chain(
    "ops",
    "cycle_count_record",
    ("int:lines_counted", "int:lines_planned", "day:counted_on", "text:counter"),
    ("scheduled", "completed", "closed"),
)

VARIANCE_REVIEW_RECORD = declarations.site_chain(
    "finance",
    "variance_review_record",
    ("int:variance_units", "int:variance_limit", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

OBSOLESCENCE_CHECK_RECORD = declarations.site_chain(
    "finance",
    "obsolescence_check_record",
    ("int:lines_checked", "int:lines_obsolete", "day:checked_on", "cents:provision_cents"),
    ("planned", "verified", "closed"),
)

BIN_LOCATION_AUDIT = declarations.site_chain(
    "ops",
    "bin_location_audit",
    ("int:bins_checked", "int:bins_wrong", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

STOCK_ADJUSTMENT_RECORD = declarations.site_chain(
    "finance",
    "stock_adjustment_record",
    ("int:adjustments_done", "int:adjustments_due", "day:due_on", "cents:value_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    CYCLE_COUNT_RECORD,
    VARIANCE_REVIEW_RECORD,
    OBSOLESCENCE_CHECK_RECORD,
    BIN_LOCATION_AUDIT,
    STOCK_ADJUSTMENT_RECORD,
)
