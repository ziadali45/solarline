"""EV charging arithmetic for solar contractors in exact integers.

Money is integer cents, rates are integer basis points where
10000 bp is 100 percent, power is watts and energy is watt-hours.
Prices are cents per kilowatt-hour, so priced energy divides
watt-hours by 1000 with the floor stated in each model. A share
whose total is absent returns None, signed headroom and savings
keep their sign, and out-of-range inputs are refused, never
clamped, zeroed or skipped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "avoided_cost_cents",
    "charge_minutes_needed",
    "cost_per_100km_cents",
    "grid_energy_wh",
    "load_managed_power_w",
    "max_chargers",
    "panel_headroom_w",
    "payback_sessions",
    "range_km_x10",
    "required_charger_w",
    "session_cost_cents",
    "session_energy_wh",
    "soc_gain_bp",
    "solar_share_bp",
    "utilisation_bp",
]


def session_energy_wh(charger_w: int, minutes: int, efficiency_bp: int) -> int:
    """Energy delivered into the vehicle during one charging session.

    Gross energy drawn from the supply floors first, then the
    charger efficiency share floors again, so delivered energy is
    never overstated against what the meter recorded.
    """
    validation.require_positive("charger_w", charger_w)
    validation.require_non_negative("minutes", minutes)
    validation.require_bp("efficiency_bp", efficiency_bp)
    gross_wh = charger_w * minutes // 60
    return gross_wh * efficiency_bp // validation.FULL_BP


def charge_minutes_needed(energy_wh: int, charger_w: int, efficiency_bp: int) -> int:
    """Whole minutes to deliver stated energy, rounded up.

    Efficiency divides the charger's nameplate watts before time
    is worked out, and the final minute is counted whole because
    a vehicle is not ready part-way through it. Zero efficiency
    can never deliver energy and is refused.
    """
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_positive("charger_w", charger_w)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(energy_wh * 60 * validation.FULL_BP, charger_w * efficiency_bp)


def session_cost_cents(energy_wh: int, price_cents_per_kwh: int, session_fee_cents: int) -> int:
    """What one session costs: metered energy plus a fixed fee.

    The energy charge floors to whole cents before the session
    fee joins it, matching an invoice that prices kilowatt-hours
    first and then adds the connection charge.
    """
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    validation.require_non_negative("session_fee_cents", session_fee_cents)
    return energy_wh * price_cents_per_kwh // 1000 + session_fee_cents


def cost_per_100km_cents(consumption_wh_per_km: int, price_cents_per_kwh: int) -> int:
    """Driving cost per 100 km at a stated consumption and price.

    Consumption times 100 km is the energy for the distance; it
    is priced per kilowatt-hour and floored once, so the figure
    compares fairly with a fuel cost quoted per 100 km.
    """
    validation.require_positive("consumption_wh_per_km", consumption_wh_per_km)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return consumption_wh_per_km * 100 * price_cents_per_kwh // 1000


def range_km_x10(energy_wh: int, consumption_wh_per_km: int) -> int:
    """Range from stored energy, in tenths of a kilometre.

    Tenths keep short top-up charges visible without fractions.
    Zero consumption is not a vehicle and is refused rather than
    reporting an unbounded range.
    """
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_positive("consumption_wh_per_km", consumption_wh_per_km)
    return energy_wh * 10 // consumption_wh_per_km


def required_charger_w(energy_wh: int, minutes: int, efficiency_bp: int) -> int:
    """Nameplate watts needed to deliver energy inside a dwell time.

    The answer rounds up: a charger one watt short of the exact
    requirement misses the departure time it was sized for. A
    zero dwell or zero efficiency cannot be sized and is refused.
    """
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_positive("minutes", minutes)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(energy_wh * 60 * validation.FULL_BP, minutes * efficiency_bp)


def panel_headroom_w(supply_w: int, existing_load_w: int, charger_w: int) -> int:
    """Spare panel capacity after existing load and a new charger.

    The result is signed: a negative figure is the overload a
    panel upgrade or load management must remove, and hiding it
    behind zero would understate the work being quoted.
    """
    validation.require_non_negative("supply_w", supply_w)
    validation.require_non_negative("existing_load_w", existing_load_w)
    validation.require_non_negative("charger_w", charger_w)
    return supply_w - existing_load_w - charger_w


def max_chargers(supply_w: int, existing_load_w: int, charger_w: int, diversity_bp: int) -> int:
    """Chargers a supply can carry at a stated diversity factor.

    Diversity credits the fact that not every vehicle charges at
    full power at once; the diversified draw per charger rounds
    up before dividing the spare capacity. Existing load already
    beyond the supply is a contradiction, not a negative count.
    """
    validation.require_non_negative("supply_w", supply_w)
    validation.require_non_negative("existing_load_w", existing_load_w)
    validation.require_positive("charger_w", charger_w)
    validation.require_range("diversity_bp", diversity_bp, 1, validation.FULL_BP)
    if existing_load_w > supply_w:
        raise InputError("bad_value", "existing_load_w must not exceed supply_w")
    diversified_w = validation.ceil_div(charger_w * diversity_bp, validation.FULL_BP)
    return (supply_w - existing_load_w) // diversified_w


def load_managed_power_w(charger_count: int, charger_w: int, cap_w: int) -> int:
    """Combined draw of a charger group under a management cap.

    The group draws its full nameplate total or the cap,
    whichever is smaller; the cap is a genuine control limit the
    load manager enforces, not a clamp on bad input.
    """
    validation.require_non_negative("charger_count", charger_count)
    validation.require_positive("charger_w", charger_w)
    validation.require_non_negative("cap_w", cap_w)
    return min(charger_count * charger_w, cap_w)


def solar_share_bp(solar_wh: int, session_wh: int) -> int | None:
    """Share of a session's energy that came from the PV array.

    With no session energy recorded the share is unknown and
    returns None; crediting more solar energy than the session
    used is a contradiction and is refused.
    """
    return validation.ratio_bp("solar_wh", solar_wh, "session_wh", session_wh)


def grid_energy_wh(session_wh: int, solar_wh: int) -> int:
    """Grid energy a session still needed after solar contribution.

    Solar energy above the session total cannot have gone into
    the vehicle, so it is refused instead of producing a
    negative import figure.
    """
    validation.require_non_negative("session_wh", session_wh)
    validation.require_non_negative("solar_wh", solar_wh)
    if solar_wh > session_wh:
        raise InputError("bad_value", "solar_wh must not exceed session_wh")
    return session_wh - solar_wh


def avoided_cost_cents(
    solar_wh: int, grid_price_cents_per_kwh: int, export_price_cents_per_kwh: int
) -> int:
    """Saving from charging on solar instead of exporting it, signed.

    Each solar kilowatt-hour avoids the grid price but gives up
    the export price. When export pays more than import, the
    result is honestly negative: diverting energy into the car
    lost money against selling it.
    """
    validation.require_non_negative("solar_wh", solar_wh)
    validation.require_non_negative("grid_price_cents_per_kwh", grid_price_cents_per_kwh)
    validation.require_non_negative("export_price_cents_per_kwh", export_price_cents_per_kwh)
    spread = grid_price_cents_per_kwh - export_price_cents_per_kwh
    return solar_wh * spread // 1000


def utilisation_bp(delivered_wh: int, charger_w: int, hours: int) -> int | None:
    """How fully a charger was used over a period, in basis points.

    Delivered energy against nameplate-times-hours shows whether
    another charger would earn anything. Delivering beyond that
    ceiling contradicts the inputs; an unrated charger leaves
    utilisation unknown.
    """
    validation.require_non_negative("charger_w", charger_w)
    validation.require_positive("hours", hours)
    ceiling_wh = charger_w * hours
    return validation.ratio_bp("delivered_wh", delivered_wh, "ceiling_wh", ceiling_wh)


def payback_sessions(install_cost_cents: int, saving_per_session_cents: int) -> int | None:
    """Sessions until per-session savings repay the installation.

    The count rounds up because payback lands during a session,
    not before it. A session that saves nothing never repays
    the installation, so the answer is unknown, not infinite.
    """
    validation.require_non_negative("install_cost_cents", install_cost_cents)
    validation.require_non_negative("saving_per_session_cents", saving_per_session_cents)
    if saving_per_session_cents == 0:
        return None
    return validation.ceil_div(install_cost_cents, saving_per_session_cents)


def soc_gain_bp(energy_wh: int, battery_wh: int) -> int | None:
    """State-of-charge gain from delivered energy, in basis points.

    Energy beyond the battery's capacity cannot have been stored
    and is refused; an unrecorded battery size leaves the gain
    unknown rather than reporting a fabricated zero.
    """
    return validation.ratio_bp("energy_wh", energy_wh, "battery_wh", battery_wh)
