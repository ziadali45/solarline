"""Round 8 service command declarations, merged by cli_services."""

from __future__ import annotations

from typing import Any

from solarline import services_gridcode

ROUND8_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "accept-frequency-response": (services_gridcode.accept_frequency_response, ("record_id",)),
    "accept-voltage-dip": (services_gridcode.accept_voltage_dip, ("record_id",)),
    "report-power-quality": (services_gridcode.report_power_quality, ("record_id",)),
    "issue-harmonic-assessment": (services_gridcode.issue_harmonic_assessment, ("record_id",)),
}

ROUND8_PARSER_SPECS: dict[
    str, tuple[str, tuple[str, ...], tuple[str, ...], dict[str, int], tuple[str, ...]]
] = {
    "accept-frequency-response": ("accept frequency response", ("record_id",), (), {}, ()),
    "accept-voltage-dip": ("accept voltage dip", ("record_id",), (), {}, ()),
    "report-power-quality": ("report power quality", ("record_id",), (), {}, ()),
    "issue-harmonic-assessment": ("issue harmonic assessment", ("record_id",), (), {}, ()),
}
