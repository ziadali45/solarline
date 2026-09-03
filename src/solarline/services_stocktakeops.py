"""
Stocktake operations workflows: Cycle counts, variance reviews and obsolescence checks
keep stock truthful.
"""

from __future__ import annotations

from solarline import workflow

complete_cycle_count_record = workflow.field_gate(
    "ops.manage cycle_count_record scheduled completed lines_counted < "
    "lines_planned cycle_count_short|lines counted below lines planned"
)

accept_variance_review_record = workflow.field_gate(
    "finance.manage variance_review_record draft accepted variance_units > "
    "variance_limit variance_over_limit|stock variance above review limit"
)

verify_obsolescence_check_record = workflow.field_gate(
    "finance.manage obsolescence_check_record planned verified lines_obsolete > "
    "lines_checked obsolete_lines_over|obsolete lines above lines checked"
)

review_bin_location_audit = workflow.field_gate(
    "ops.manage bin_location_audit booked reviewed bins_wrong > bins_checked "
    "wrong_bins_over|wrong bins above bins checked"
)

complete_stock_adjustment_record = workflow.field_gate(
    "finance.manage stock_adjustment_record open completed adjustments_done < "
    "adjustments_due stock_adjustment_short|adjustments done below adjustments "
    "due"
)
