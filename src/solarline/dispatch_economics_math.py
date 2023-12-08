"""Battery dispatch economics in exact integer units.

Money is integer cents, prices are cents per kilowatt-hour or per
kilowatt as each name states, energy is watt-hours (Wh), power is
watts (W), shares are basis points (bp, 10_000 bp is 100%) and
periods are whole days or years.  Margins stay signed -- a losing
dispatch, a risen peak and an overpriced reserve all report
negative, never a clamped zero.  A rate whose denominator is
absent returns ``None``; impossible combinations are refused.
Market clearing and bidding belong to the dispatch layer.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import (
    ceil_div,
    require_bp,
    require_non_negative,
    require_positive,
    require_range,
)

__all__ = [
    "ancillary_service_stacking_cents",
    "arbitrage_margin_cents",
    "battery_wear_reserve_cents",
    "capacity_accreditation_value_cents",
    "degradation_cost_per_cycle_cents",
    "demand_charge_saving_cents",
    "dispatch_efficiency_net_bp",
    "dispatch_forecast_error_cost_cents",
    "opportunity_cost_of_reserve_cents",
    "peak_shaving_value_cents",
    "price_spread_capture_bp",
    "reserve_market_revenue_cents",
]

_FULL_BP = 10_000
_WH_PER_KWH = 1_000
_W_PER_KW = 1_000
# Spreads beyond this per kWh describe a broken price feed, not a market.
_MAX_SPREAD_CENTS_PER_KWH = 100_000


def arbitrage_margin_cents(
    charge_wh: int,
    discharge_wh: int,
    charge_price_cents_per_kwh: int,
    discharge_price_cents_per_kwh: int,
) -> int:
    """Signed margin from buying energy and selling it back later. Discharge revenue less the
    charge bill, on the energy actually moved; discharging more than was charged is refused, and
    a losing round trip reports negative."""
    require_non_negative("charge_wh", charge_wh)
    require_non_negative("discharge_wh", discharge_wh)
    require_non_negative("charge_price_cents_per_kwh", charge_price_cents_per_kwh)
    require_non_negative("discharge_price_cents_per_kwh", discharge_price_cents_per_kwh)
    if discharge_wh > charge_wh:
        raise InputError("bad_value", "discharge_wh must not exceed charge_wh")
    revenue = discharge_wh * discharge_price_cents_per_kwh // _WH_PER_KWH
    cost = charge_wh * charge_price_cents_per_kwh // _WH_PER_KWH
    return revenue - cost


def peak_shaving_value_cents(
    shaved_w: int, demand_charge_cents_per_kw: int, billing_periods: int
) -> int:
    """Value of a sustained peak reduction over billing periods. The shaved kilowatts are paid
    the demand charge once per period the shaving is held, so periods multiply, not days."""
    require_non_negative("shaved_w", shaved_w)
    require_positive("demand_charge_cents_per_kw", demand_charge_cents_per_kw)
    require_positive("billing_periods", billing_periods)
    return shaved_w * demand_charge_cents_per_kw * billing_periods // _W_PER_KW


def demand_charge_saving_cents(
    baseline_peak_w: int, new_peak_w: int, demand_charge_cents_per_kw: int
) -> int:
    """Signed demand-charge saving from moving the billing peak. Positive when the peak fell; a
    dispatch that raised the peak reports the extra charge as a negative saving."""
    require_non_negative("baseline_peak_w", baseline_peak_w)
    require_non_negative("new_peak_w", new_peak_w)
    require_positive("demand_charge_cents_per_kw", demand_charge_cents_per_kw)
    return (baseline_peak_w - new_peak_w) * demand_charge_cents_per_kw // _W_PER_KW


def reserve_market_revenue_cents(
    reserve_w: int, price_cents_per_kw_day: int, days: int, availability_bp: int
) -> int:
    """Reserve revenue scaled by how available the capacity was. Capacity held for reserve is
    paid per kilowatt-day, but only for the share of the period it was actually available."""
    require_non_negative("reserve_w", reserve_w)
    require_non_negative("price_cents_per_kw_day", price_cents_per_kw_day)
    require_positive("days", days)
    require_bp("availability_bp", availability_bp)
    gross = reserve_w * price_cents_per_kw_day * days
    return gross * availability_bp // (_W_PER_KW * _FULL_BP)


def degradation_cost_per_cycle_cents(
    replacement_cost_cents: int, lifetime_cycles: int, cycle_depth_bp: int
) -> int:
    """Wear cost of one cycle at the given depth of discharge. Replacement cost spread over
    lifetime full cycles, scaled by depth and rounded up so wear is never understated to zero."""
    require_positive("replacement_cost_cents", replacement_cost_cents)
    require_positive("lifetime_cycles", lifetime_cycles)
    require_bp("cycle_depth_bp", cycle_depth_bp)
    return ceil_div(replacement_cost_cents * cycle_depth_bp, lifetime_cycles * _FULL_BP)


def dispatch_efficiency_net_bp(
    charged_wh: int, discharged_wh: int, auxiliary_wh: int
) -> int | None:
    """Net round-trip efficiency after auxiliary loads, in bp. Auxiliary consumption comes off
    the discharge before the ratio, so a hungry cooling plant can push the result negative;
    nothing charged and nothing moved is unknown, not perfect."""
    require_non_negative("charged_wh", charged_wh)
    require_non_negative("discharged_wh", discharged_wh)
    require_non_negative("auxiliary_wh", auxiliary_wh)
    if discharged_wh > charged_wh:
        raise InputError("bad_value", "discharged_wh must not exceed charged_wh")
    if charged_wh == 0:
        if auxiliary_wh > 0:
            raise InputError("bad_value", "auxiliary_wh given without charged_wh")
        return None
    return (discharged_wh - auxiliary_wh) * _FULL_BP // charged_wh


def price_spread_capture_bp(
    realised_spread_cents_per_kwh: int, available_spread_cents_per_kwh: int
) -> int | None:
    """Signed share of the available price spread actually captured. Capturing more than the
    market offered is refused; a negative realised spread means dispatch traded the wrong way
    round."""
    require_range(
        "realised_spread_cents_per_kwh",
        realised_spread_cents_per_kwh,
        -_MAX_SPREAD_CENTS_PER_KWH,
        _MAX_SPREAD_CENTS_PER_KWH,
    )
    require_non_negative("available_spread_cents_per_kwh", available_spread_cents_per_kwh)
    if realised_spread_cents_per_kwh > available_spread_cents_per_kwh:
        raise InputError("bad_value", "realised spread must not exceed available spread")
    if available_spread_cents_per_kwh == 0:
        return None
    return realised_spread_cents_per_kwh * _FULL_BP // available_spread_cents_per_kwh


def ancillary_service_stacking_cents(
    frequency_response_cents: int,
    voltage_support_cents: int,
    reserve_cents: int,
    penalty_cents: int,
) -> int:
    """Signed net from stacking ancillary services on one battery. Service revenues add, but
    penalties for under-delivery come off the same stack before the total is called income."""
    require_non_negative("frequency_response_cents", frequency_response_cents)
    require_non_negative("voltage_support_cents", voltage_support_cents)
    require_non_negative("reserve_cents", reserve_cents)
    require_non_negative("penalty_cents", penalty_cents)
    stacked = frequency_response_cents + voltage_support_cents + reserve_cents
    return stacked - penalty_cents


def battery_wear_reserve_cents(throughput_wh: int, wear_cents_per_kwh: int, reserve_bp: int) -> int:
    """Cash to set aside against wear from energy throughput. Only the reserved share of the
    wear cost is provisioned, and the provision rounds up so it never falls a cent short."""
    require_non_negative("throughput_wh", throughput_wh)
    require_positive("wear_cents_per_kwh", wear_cents_per_kwh)
    require_bp("reserve_bp", reserve_bp)
    return ceil_div(
        throughput_wh * wear_cents_per_kwh * reserve_bp,
        _WH_PER_KWH * _FULL_BP,
    )


def opportunity_cost_of_reserve_cents(
    reserve_wh: int, arbitrage_margin_cents_per_kwh: int, reserve_payment_cents: int
) -> int:
    """Signed cost of holding energy for reserve instead of trading. Forgone arbitrage margin
    less the reserve payment received; negative means the reserve payment beat the trade it
    replaced."""
    require_non_negative("reserve_wh", reserve_wh)
    require_range(
        "arbitrage_margin_cents_per_kwh",
        arbitrage_margin_cents_per_kwh,
        -_MAX_SPREAD_CENTS_PER_KWH,
        _MAX_SPREAD_CENTS_PER_KWH,
    )
    require_non_negative("reserve_payment_cents", reserve_payment_cents)
    forgone = reserve_wh * arbitrage_margin_cents_per_kwh // _WH_PER_KWH
    return forgone - reserve_payment_cents


def dispatch_forecast_error_cost_cents(
    forecast_wh: int, actual_wh: int, imbalance_price_cents_per_kwh: int
) -> int:
    """Imbalance cost of the gap between forecast and actual energy. The market charges for the
    size of the miss either way, so the cost is on the absolute gap while its direction stays in
    the forecast report, not hidden inside a signed cost."""
    require_non_negative("forecast_wh", forecast_wh)
    require_non_negative("actual_wh", actual_wh)
    require_non_negative("imbalance_price_cents_per_kwh", imbalance_price_cents_per_kwh)
    return abs(forecast_wh - actual_wh) * imbalance_price_cents_per_kwh // _WH_PER_KWH


def capacity_accreditation_value_cents(
    nameplate_w: int,
    accreditation_bp: int,
    price_cents_per_kw_year: int,
    years: int,
) -> int:
    """Value of accredited capacity over a contract term in years. Only the accredited share of
    nameplate earns the capacity price; the rest is steel the market does not pay for."""
    require_non_negative("nameplate_w", nameplate_w)
    require_bp("accreditation_bp", accreditation_bp)
    require_non_negative("price_cents_per_kw_year", price_cents_per_kw_year)
    require_positive("years", years)
    accredited = nameplate_w * accreditation_bp * price_cents_per_kw_year * years
    return accredited // (_W_PER_KW * _FULL_BP)
