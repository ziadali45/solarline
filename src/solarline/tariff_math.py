"""Tariff arithmetic: import, export, standing and demand charges.

Money is integer cents and energy integer watt-hours; prices are
cents per kilowatt-hour, so a charge is ``wh * price // 1000`` with
the sub-cent remainder truncated toward zero, never rounded up in
either party's favour.  Signed results are kept signed where the
domain is signed: a net-metering credit and an arbitrage loss are
real answers, not errors.  Shares whose denominator is absent return
``None`` (unknown) instead of inventing a zero.  A self-consumption
saving assumes importing costs at least as much as exporting earns;
when that premise fails the caller is told, not quietly given a
negative saving under a positive name.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError


def _energy_value_cents(energy_wh: int, price_cents_per_kwh: int) -> int:
    """Cents for a quantity of energy at a per-kilowatt-hour price."""
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return energy_wh * price_cents_per_kwh // 1000


def import_cost_cents(import_wh: int, price_cents_per_kwh: int) -> int:
    """What grid energy drawn into the premises costs."""
    validation.require_non_negative("import_wh", import_wh)
    validation.require_non_negative("import_price_cents_per_kwh", price_cents_per_kwh)
    return _energy_value_cents(import_wh, price_cents_per_kwh)


def feed_in_revenue_cents(export_wh: int, rate_cents_per_kwh: int) -> int:
    """What exported solar energy earns under the feed-in rate."""
    validation.require_non_negative("export_wh", export_wh)
    validation.require_non_negative("feed_in_rate_cents_per_kwh", rate_cents_per_kwh)
    return _energy_value_cents(export_wh, rate_cents_per_kwh)


def self_consumption_saving_cents(
    self_consumed_wh: int, import_price_cents_per_kwh: int, export_rate_cents_per_kwh: int
) -> int:
    """Gain from using solar on site instead of exporting it cheaply."""
    validation.require_non_negative("self_consumed_wh", self_consumed_wh)
    validation.require_non_negative("import_price_cents_per_kwh", import_price_cents_per_kwh)
    validation.require_non_negative("export_rate_cents_per_kwh", export_rate_cents_per_kwh)
    if export_rate_cents_per_kwh > import_price_cents_per_kwh:
        raise InputError("bad_value", "export rate exceeds import price; no saving premise")
    spread = import_price_cents_per_kwh - export_rate_cents_per_kwh
    return self_consumed_wh * spread // 1000


def net_metering_balance_wh(import_wh: int, export_wh: int) -> int:
    """Signed meter position: positive owes, negative is in credit."""
    validation.require_non_negative("import_wh", import_wh)
    validation.require_non_negative("export_wh", export_wh)
    return import_wh - export_wh


def net_metering_cost_cents(import_wh: int, export_wh: int, price_cents_per_kwh: int) -> int:
    """Bill or credit when import and export net at a single price."""
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    balance = net_metering_balance_wh(import_wh, export_wh)
    if balance >= 0:
        return balance * price_cents_per_kwh // 1000
    return -((-balance) * price_cents_per_kwh // 1000)


def time_of_use_weighted_price_cents_per_kwh(
    peak_wh: int,
    peak_price_cents_per_kwh: int,
    offpeak_wh: int,
    offpeak_price_cents_per_kwh: int,
) -> int | None:
    """Blended price actually paid across peak and off-peak energy."""
    validation.require_non_negative("peak_wh", peak_wh)
    validation.require_non_negative("peak_price_cents_per_kwh", peak_price_cents_per_kwh)
    validation.require_non_negative("offpeak_wh", offpeak_wh)
    validation.require_non_negative("offpeak_price_cents_per_kwh", offpeak_price_cents_per_kwh)
    total_wh = peak_wh + offpeak_wh
    if total_wh == 0:
        return None
    weighted = peak_wh * peak_price_cents_per_kwh + offpeak_wh * offpeak_price_cents_per_kwh
    return weighted // total_wh


def demand_charge_cents(peak_demand_w: int, rate_cents_per_kw: int) -> int:
    """Charge for the highest draw, priced per kilowatt of peak."""
    validation.require_non_negative("peak_demand_w", peak_demand_w)
    validation.require_non_negative("rate_cents_per_kw", rate_cents_per_kw)
    return peak_demand_w * rate_cents_per_kw // 1000


def standing_charge_for_period_cents(
    monthly_cents: int, days_in_period: int, days_in_month: int
) -> int:
    """Fixed charge prorated to the days a billing period covers."""
    validation.require_non_negative("monthly_cents", monthly_cents)
    validation.require_positive("days_in_period", days_in_period)
    if not 28 <= days_in_month <= 31:
        raise InputError("bad_value", "days_in_month must be between 28 and 31")
    return monthly_cents * days_in_period // days_in_month


def curtailed_export_wh(potential_export_wh: int, export_limit_wh: int) -> int:
    """Solar energy an export cap forces the inverter to throw away."""
    validation.require_non_negative("potential_export_wh", potential_export_wh)
    validation.require_non_negative("export_limit_wh", export_limit_wh)
    if potential_export_wh <= export_limit_wh:
        return 0
    return potential_export_wh - export_limit_wh


def export_limit_curtailment_value_cents(curtailed_wh: int, rate_cents_per_kwh: int) -> int:
    """Feed-in revenue lost to energy the export cap curtailed."""
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("feed_in_rate_cents_per_kwh", rate_cents_per_kwh)
    return _energy_value_cents(curtailed_wh, rate_cents_per_kwh)


def battery_arbitrage_margin_cents_per_cycle(
    capacity_wh: int,
    charge_price_cents_per_kwh: int,
    discharge_price_cents_per_kwh: int,
    round_trip_efficiency_bp: int,
) -> int:
    """Profit or loss from one buy-low, sell-high battery cycle."""
    validation.require_positive("capacity_wh", capacity_wh)
    validation.require_non_negative("charge_price_cents_per_kwh", charge_price_cents_per_kwh)
    validation.require_non_negative("discharge_price_cents_per_kwh", discharge_price_cents_per_kwh)
    if not 1 <= round_trip_efficiency_bp <= 10000:
        raise InputError("bad_value", "round_trip_efficiency_bp must be between 1 and 10000")
    discharged_wh = capacity_wh * round_trip_efficiency_bp // 10000
    earned = discharged_wh * discharge_price_cents_per_kwh // 1000
    spent = capacity_wh * charge_price_cents_per_kwh // 1000
    return earned - spent


def tariff_escalation_year_price_cents(
    base_price_cents_per_kwh: int, escalation_bp: int, year: int
) -> int:
    """Unit price in a later contract year under compounding uplift."""
    validation.require_non_negative("base_price_cents_per_kwh", base_price_cents_per_kwh)
    validation.require_bp("escalation_bp", escalation_bp)
    validation.require_positive("year", year)
    price = base_price_cents_per_kwh
    for _ in range(year - 1):
        price = price * (10000 + escalation_bp) // 10000
    return price


def bill_comparison_saving_bp(old_bill_cents: int, new_bill_cents: int) -> int | None:
    """Share saved against a previous bill; unknown if it was zero."""
    validation.require_non_negative("old_bill_cents", old_bill_cents)
    validation.require_non_negative("new_bill_cents", new_bill_cents)
    if old_bill_cents == 0:
        return None
    difference = old_bill_cents - new_bill_cents
    if difference >= 0:
        return difference * 10000 // old_bill_cents
    return -((-difference) * 10000 // old_bill_cents)


def minimum_bill_floor_cents(computed_cents: int, minimum_cents: int) -> int:
    """Bill after the supplier's minimum charge is applied."""
    validation.require_non_negative("minimum_cents", minimum_cents)
    if computed_cents >= minimum_cents:
        return computed_cents
    return minimum_cents


def total_bill_cents(
    import_wh: int,
    import_price_cents_per_kwh: int,
    export_wh: int,
    export_rate_cents_per_kwh: int,
    standing_cents: int,
    minimum_cents: int,
) -> int:
    """Whole period bill: import, export credit, standing, floor."""
    validation.require_non_negative("standing_cents", standing_cents)
    computed = (
        import_cost_cents(import_wh, import_price_cents_per_kwh)
        - feed_in_revenue_cents(export_wh, export_rate_cents_per_kwh)
        + standing_cents
    )
    return minimum_bill_floor_cents(computed, minimum_cents)


def _share_of_generation_bp(part_wh: int, generation_wh: int, part_field: str) -> int | None:
    """A part's share of generation; unknown when nothing generated."""
    validation.require_non_negative(part_field, part_wh)
    validation.require_non_negative("generation_wh", generation_wh)
    if part_wh > generation_wh:
        raise InputError("bad_value", f"{part_field} exceeds generation_wh")
    if generation_wh == 0:
        return None
    return part_wh * 10000 // generation_wh


def self_consumption_rate_bp(self_consumed_wh: int, generation_wh: int) -> int | None:
    """Share of solar generation used behind the meter."""
    return _share_of_generation_bp(self_consumed_wh, generation_wh, "self_consumed_wh")


def export_share_bp(export_wh: int, generation_wh: int) -> int | None:
    """Share of solar generation sent out to the grid."""
    return _share_of_generation_bp(export_wh, generation_wh, "export_wh")
