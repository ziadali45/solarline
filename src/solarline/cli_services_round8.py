"""Round 8 service command declarations, merged by cli_services."""

from __future__ import annotations

from typing import Any

from solarline import services_fire, services_gridcode, services_roofing, services_trading

ROUND8_CALLS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "activate-ppa": (services_trading.activate_ppa, ("record_id",)),
    "settle-imbalance": (services_trading.settle_imbalance, ("record_id",)),
    "issue-guarantee-of-origin": (services_trading.issue_guarantee_of_origin, ("record_id",)),
    "submit-capacity-bid": (services_trading.submit_capacity_bid, ("record_id",)),
    "issue-fire-assessment": (services_fire.issue_fire_assessment, ("record_id",)),
    "pass-dc-isolator": (services_fire.pass_dc_isolator, ("record_id",)),
    "approve-runaway-plan": (services_fire.approve_runaway_plan, ("record_id",)),
    "close-fire-break": (services_fire.close_fire_break, ("record_id",)),
    "issue-roof-survey": (services_roofing.issue_roof_survey, ("record_id",)),
    "approve-roof-load": (services_roofing.approve_roof_load, ("record_id",)),
    "seal-penetrations": (services_roofing.seal_penetrations, ("record_id",)),
    "close-membrane-inspection": (services_roofing.close_membrane_inspection, ("record_id",)),
    "accept-frequency-response": (services_gridcode.accept_frequency_response, ("record_id",)),
    "accept-voltage-dip": (services_gridcode.accept_voltage_dip, ("record_id",)),
    "report-power-quality": (services_gridcode.report_power_quality, ("record_id",)),
    "issue-harmonic-assessment": (services_gridcode.issue_harmonic_assessment, ("record_id",)),
}

ROUND8_PARSER_SPECS: dict[
    str, tuple[str, tuple[str, ...], tuple[str, ...], dict[str, int], tuple[str, ...]]
] = {
    "activate-ppa": ("activate ppa", ("record_id",), (), {}, ()),
    "settle-imbalance": ("settle imbalance", ("record_id",), (), {}, ()),
    "issue-guarantee-of-origin": ("issue guarantee of origin", ("record_id",), (), {}, ()),
    "submit-capacity-bid": ("submit capacity bid", ("record_id",), (), {}, ()),
    "issue-fire-assessment": ("issue fire assessment", ("record_id",), (), {}, ()),
    "pass-dc-isolator": ("pass dc isolator", ("record_id",), (), {}, ()),
    "approve-runaway-plan": ("approve runaway plan", ("record_id",), (), {}, ()),
    "close-fire-break": ("close fire break", ("record_id",), (), {}, ()),
    "issue-roof-survey": ("issue roof survey", ("record_id",), (), {}, ()),
    "approve-roof-load": ("approve roof load", ("record_id",), (), {}, ()),
    "seal-penetrations": ("seal penetrations", ("record_id",), (), {}, ()),
    "close-membrane-inspection": ("close membrane inspection", ("record_id",), (), {}, ()),
    "accept-frequency-response": ("accept frequency response", ("record_id",), (), {}, ()),
    "accept-voltage-dip": ("accept voltage dip", ("record_id",), (), {}, ()),
    "report-power-quality": ("report power quality", ("record_id",), (), {}, ()),
    "issue-harmonic-assessment": ("issue harmonic assessment", ("record_id",), (), {}, ()),
}
