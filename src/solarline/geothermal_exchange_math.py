"""Geothermal borehole, heat-pump and ground-loop arithmetic.

Lengths are whole metres, power is watts, energy is watt-hours,
loop flow is litres per minute, temperature swing is deci-degrees
Celsius, money is integer cents and a heating COP is basis points
of unity, so 40_000 bp is a COP of 4.0.  Drilling and flow sizes
round up; signed savings and margins truncate toward zero.  A COP
or margin whose denominator is absent returns ``None``, and a
heating COP below unity -- less heat out than electricity in --
is refused as a contradiction.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "annual_heating_savings_cents",
    "borehole_count",
    "borehole_length_metres",
    "electricity_input_wh",
    "geothermal_payback_years_x10",
    "glycol_volume_litres",
    "ground_heat_wh",
    "ground_share_bp",
    "heat_extraction_w",
    "heat_pump_cop_bp",
    "heating_capacity_margin_bp",
    "loop_flow_litres_per_minute",
    "specific_drilling_cost_cents_per_metre",
]


def borehole_length_metres(peak_load_w: int, extraction_w_per_metre: int) -> int:
    """Total drilled length the ground must offer, rounded up."""
    validation.require_non_negative("peak_load_w", peak_load_w)
    validation.require_positive("extraction_w_per_metre", extraction_w_per_metre)
    return validation.ceil_div(peak_load_w, extraction_w_per_metre)


def borehole_count(total_length_metres: int, depth_metres: int) -> int:
    """Whole boreholes at a stated depth; a part hole still drills."""
    validation.require_non_negative("total_length_metres", total_length_metres)
    validation.require_positive("depth_metres", depth_metres)
    return validation.ceil_div(total_length_metres, depth_metres)


def heat_extraction_w(length_metres: int, w_per_metre: int, utilisation_bp: int) -> int:
    """Ground-side power at the field's expected utilisation."""
    validation.require_non_negative("length_metres", length_metres)
    validation.require_non_negative("w_per_metre", w_per_metre)
    validation.require_bp("utilisation_bp", utilisation_bp)
    return length_metres * w_per_metre * utilisation_bp // validation.FULL_BP


def ground_heat_wh(delivered_wh: int, cop_bp: int) -> int:
    """Heat drawn from the ground: delivered less the electricity.

    A heating COP is modelled between 1.0 and 6.0; outside that
    band the premise, not just the answer, is wrong.
    """
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_range("cop_bp", cop_bp, validation.FULL_BP, 60_000)
    return delivered_wh * (cop_bp - validation.FULL_BP) // cop_bp


def electricity_input_wh(delivered_wh: int, cop_bp: int) -> int:
    """Compressor electricity for a delivered heat, rounded up."""
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_range("cop_bp", cop_bp, validation.FULL_BP, 60_000)
    return validation.ceil_div(delivered_wh * validation.FULL_BP, cop_bp)


def heat_pump_cop_bp(delivered_wh: int, electricity_wh: int) -> int | None:
    """Measured heating COP in bp; unknown with no electricity."""
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_non_negative("electricity_wh", electricity_wh)
    if electricity_wh == 0:
        return None
    if delivered_wh < electricity_wh:
        raise InputError("bad_value", "delivered_wh must not be below electricity_wh")
    return delivered_wh * validation.FULL_BP // electricity_wh


def ground_share_bp(ground_wh: int, delivered_wh: int) -> int | None:
    """Share of delivered heat that came free from the ground."""
    return validation.ratio_bp("ground_wh", ground_wh, "delivered_wh", delivered_wh)


def loop_flow_litres_per_minute(heat_w: int, swing_deci_c: int) -> int:
    """Brine circulation for a heat rate across a temperature swing."""
    validation.require_non_negative("heat_w", heat_w)
    validation.require_positive("swing_deci_c", swing_deci_c)
    return validation.ceil_div(heat_w * 1_000, 6_977 * swing_deci_c)


def glycol_volume_litres(loop_litres: int, glycol_bp: int) -> int:
    """Antifreeze share of the loop fill, truncated to whole litres."""
    validation.require_non_negative("loop_litres", loop_litres)
    validation.require_bp("glycol_bp", glycol_bp)
    return loop_litres * glycol_bp // validation.FULL_BP


def annual_heating_savings_cents(baseline_cents: int, geothermal_cents: int) -> int:
    """Signed yearly saving against the boiler it replaces."""
    validation.require_non_negative("baseline_cents", baseline_cents)
    validation.require_non_negative("geothermal_cents", geothermal_cents)
    return baseline_cents - geothermal_cents


def geothermal_payback_years_x10(
    capital_premium_cents: int, annual_saving_cents: int
) -> int | None:
    """Payback in tenths of a year; unknown if it saves nothing."""
    validation.require_non_negative("capital_premium_cents", capital_premium_cents)
    validation.require_non_negative("annual_saving_cents", annual_saving_cents)
    if annual_saving_cents == 0:
        return None
    return validation.ceil_div(capital_premium_cents * 10, annual_saving_cents)


def specific_drilling_cost_cents_per_metre(cost_cents: int, length_metres: int) -> int | None:
    """Drilling cost intensity; unknown when nothing was drilled."""
    validation.require_non_negative("cost_cents", cost_cents)
    validation.require_non_negative("length_metres", length_metres)
    if length_metres == 0:
        return None
    return cost_cents // length_metres


def heating_capacity_margin_bp(capacity_w: int, peak_load_w: int) -> int | None:
    """Signed headroom over peak load, truncating toward zero."""
    validation.require_non_negative("capacity_w", capacity_w)
    validation.require_non_negative("peak_load_w", peak_load_w)
    if peak_load_w == 0:
        return None
    margin_w = capacity_w - peak_load_w
    if margin_w >= 0:
        return margin_w * validation.FULL_BP // peak_load_w
    return -((-margin_w) * validation.FULL_BP // peak_load_w)
