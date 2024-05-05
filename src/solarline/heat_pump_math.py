"""Heat pump arithmetic paired with PV, in exact integers.

Money is integer cents, rates are integer basis points where
10000 bp is 100 percent, power is watts and energy is watt-hours.
Coefficient of performance is stated in hundredths, so 350 means
a COP of 3.50, and prices are cents per kilowatt-hour. A share
whose total is absent returns None, signed savings keep their
sign, and out-of-range inputs are refused, never clamped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "aux_heater_share_bp",
    "backup_heat_wh",
    "buffer_tank_wh",
    "cop_x100",
    "degree_day_heat_wh",
    "derated_capacity_w",
    "electricity_for_heat_wh",
    "flow_rate_litres_per_hour_x10",
    "grid_electricity_wh",
    "heat_output_wh",
    "net_heat_after_defrost_wh",
    "pv_array_w_for_load",
    "pv_coverage_bp",
    "running_cost_cents",
    "saving_vs_boiler_cents",
]

_MAX_COP_X100 = 2000
"""A COP above 20 is outside every model this module states."""


def _require_cop(field: str, cop_x100: int) -> None:
    validation.require_range(field, cop_x100, 1, _MAX_COP_X100)


def heat_output_wh(electricity_wh: int, cop_x100: int) -> int:
    """Heat delivered from stated electricity at a stated COP.

    The product floors to whole watt-hours, so a datasheet COP
    never credits the building with heat it did not receive.
    """
    validation.require_non_negative("electricity_wh", electricity_wh)
    _require_cop("cop_x100", cop_x100)
    return electricity_wh * cop_x100 // 100


def electricity_for_heat_wh(heat_wh: int, cop_x100: int) -> int:
    """Electricity needed to deliver stated heat, rounded up.

    Sizing the supply or the PV array against this figure must
    not come up short, so the division rounds up where the
    heat-output direction floors.
    """
    validation.require_non_negative("heat_wh", heat_wh)
    _require_cop("cop_x100", cop_x100)
    return validation.ceil_div(heat_wh * 100, cop_x100)


def cop_x100(heat_wh: int, electricity_wh: int) -> int | None:
    """Measured COP in hundredths from metered heat and electricity.

    Heat below the electricity consumed reports below 100, as it
    should during defrost-heavy operation. With no electricity
    metered there is no denominator and the COP is unknown.
    """
    validation.require_non_negative("heat_wh", heat_wh)
    validation.require_non_negative("electricity_wh", electricity_wh)
    if electricity_wh == 0:
        return None
    return heat_wh * 100 // electricity_wh


def degree_day_heat_wh(heat_loss_w_per_degree: int, degree_days: int) -> int:
    """Seasonal heat demand from building loss and degree-days.

    Heat loss per degree times degree-days times 24 hours is
    the standard first estimate a contractor sizes against
    before a room-by-room survey replaces it.
    """
    validation.require_positive("heat_loss_w_per_degree", heat_loss_w_per_degree)
    validation.require_non_negative("degree_days", degree_days)
    return heat_loss_w_per_degree * degree_days * 24


def pv_coverage_bp(pv_used_wh: int, electricity_wh: int) -> int | None:
    """Share of heat pump electricity the PV array supplied.

    Crediting more PV energy than the pump consumed is a
    contradiction; with no consumption recorded the coverage
    is unknown and returns None.
    """
    return validation.ratio_bp("pv_used_wh", pv_used_wh, "electricity_wh", electricity_wh)


def grid_electricity_wh(electricity_wh: int, pv_used_wh: int) -> int:
    """Grid electricity still needed after the PV contribution.

    PV energy above total consumption cannot have run the pump,
    so it is refused instead of producing negative import.
    """
    validation.require_non_negative("electricity_wh", electricity_wh)
    validation.require_non_negative("pv_used_wh", pv_used_wh)
    if pv_used_wh > electricity_wh:
        raise InputError("bad_value", "pv_used_wh must not exceed electricity_wh")
    return electricity_wh - pv_used_wh


def running_cost_cents(electricity_wh: int, price_cents_per_kwh: int) -> int:
    """Cost of the electricity a heat pump consumed, in cents.

    Priced per kilowatt-hour and floored once, matching the
    metered-energy line of a utility bill.
    """
    validation.require_non_negative("electricity_wh", electricity_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return electricity_wh * price_cents_per_kwh // 1000


def saving_vs_boiler_cents(
    heat_wh: int,
    scop_x100: int,
    electricity_price_cents_per_kwh: int,
    boiler_efficiency_bp: int,
    gas_price_cents_per_kwh: int,
) -> int:
    """Saving against a gas boiler delivering the same heat, signed.

    Electricity for the heat pump and gas for the boiler both
    round up to whole watt-hours before pricing, and each cost
    floors to cents. A negative result means the boiler was
    cheaper at the stated prices, and stays visible.
    """
    validation.require_non_negative("heat_wh", heat_wh)
    _require_cop("scop_x100", scop_x100)
    validation.require_non_negative(
        "electricity_price_cents_per_kwh", electricity_price_cents_per_kwh
    )
    validation.require_range("boiler_efficiency_bp", boiler_efficiency_bp, 1, validation.FULL_BP)
    validation.require_non_negative("gas_price_cents_per_kwh", gas_price_cents_per_kwh)
    electricity_wh = validation.ceil_div(heat_wh * 100, scop_x100)
    gas_wh = validation.ceil_div(heat_wh * validation.FULL_BP, boiler_efficiency_bp)
    electricity_cost = electricity_wh * electricity_price_cents_per_kwh // 1000
    gas_cost = gas_wh * gas_price_cents_per_kwh // 1000
    return gas_cost - electricity_cost


def backup_heat_wh(heat_load_w: int, heat_pump_w: int, hours: int) -> int:
    """Auxiliary heat needed where pump capacity falls short.

    Only the shortfall below the building load counts; a pump
    that covers the load needs genuinely zero backup, which is
    a result of the sizing, not a clamp on bad input.
    """
    validation.require_non_negative("heat_load_w", heat_load_w)
    validation.require_non_negative("heat_pump_w", heat_pump_w)
    validation.require_positive("hours", hours)
    if heat_pump_w >= heat_load_w:
        return 0
    return (heat_load_w - heat_pump_w) * hours


def derated_capacity_w(
    rated_w: int,
    rated_temp_c: int,
    design_temp_c: int,
    loss_bp_per_degree: int,
) -> int:
    """Capacity at design temperature under a linear derate model.

    Each degree below the rating point removes the stated share
    of rated capacity. A design point warmer than the rating is
    outside this derate-only model, and a derate that wipes out
    capacity entirely means the model, not the pump, has broken.
    """
    validation.require_positive("rated_w", rated_w)
    validation.require_range("rated_temp_c", rated_temp_c, -50, 60)
    validation.require_range("design_temp_c", design_temp_c, -50, 60)
    validation.require_bp("loss_bp_per_degree", loss_bp_per_degree)
    if design_temp_c > rated_temp_c:
        raise InputError("bad_value", "design_temp_c must not exceed rated_temp_c")
    factor_bp = validation.FULL_BP - (rated_temp_c - design_temp_c) * loss_bp_per_degree
    if factor_bp <= 0:
        raise InputError("bad_value", "derate removes all rated capacity")
    return rated_w * factor_bp // validation.FULL_BP


def net_heat_after_defrost_wh(gross_heat_wh: int, defrost_bp: int) -> int:
    """Heat left after the share spent melting ice off the coil.

    The defrost share floors before it is subtracted, so net
    heat is never understated by rounding the penalty up.
    """
    validation.require_non_negative("gross_heat_wh", gross_heat_wh)
    validation.require_bp("defrost_bp", defrost_bp)
    penalty_wh = gross_heat_wh * defrost_bp // validation.FULL_BP
    return gross_heat_wh - penalty_wh


def buffer_tank_wh(litres: int, delta_t_deci_c: int) -> int:
    """Heat a water buffer stores across a temperature swing.

    The model premise is 1163 milliwatt-hours per litre-degree,
    stated here so the constant is auditable rather than buried.
    Temperature swing is in tenths of a degree and must be
    positive: a tank with no swing stores nothing to size on.
    """
    validation.require_positive("litres", litres)
    validation.require_positive("delta_t_deci_c", delta_t_deci_c)
    return litres * delta_t_deci_c * 1163 // 10000


def flow_rate_litres_per_hour_x10(heat_w: int, delta_t_deci_c: int) -> int:
    """Circulator flow for stated heat and temperature drop.

    Uses the same 1163 milliwatt-hours per litre-degree premise
    as the buffer model, reported in tenths of a litre per hour
    so small domestic circuits keep a meaningful figure.
    """
    validation.require_non_negative("heat_w", heat_w)
    validation.require_positive("delta_t_deci_c", delta_t_deci_c)
    return heat_w * 100000 // (1163 * delta_t_deci_c)


def pv_array_w_for_load(annual_electricity_wh: int, specific_yield_wh_per_w: int) -> int:
    """PV watts whose annual yield covers the pump's electricity.

    The array rounds up: rounding down would leave the load
    short of the coverage the quote promised. Zero specific
    yield is not a site and is refused.
    """
    validation.require_non_negative("annual_electricity_wh", annual_electricity_wh)
    validation.require_positive("specific_yield_wh_per_w", specific_yield_wh_per_w)
    return validation.ceil_div(annual_electricity_wh, specific_yield_wh_per_w)


def aux_heater_share_bp(aux_heat_wh: int, total_heat_wh: int) -> int | None:
    """Share of delivered heat that came from auxiliary heating.

    A high share exposes an undersized pump hiding behind its
    backup element. Auxiliary heat above total heat contradicts
    the metering; no total heat leaves the share unknown.
    """
    return validation.ratio_bp("aux_heat_wh", aux_heat_wh, "total_heat_wh", total_heat_wh)
