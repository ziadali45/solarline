"""Battery energy-arbitrage arithmetic: spreads, losses, degradation.

Money is integer cents, prices are cents per kilowatt-hour, energy is
integer watt-hours (Wh) and efficiencies or shares are basis points
(bp, 10_000 bp is 100%).  Division truncates toward zero, signed
margins included, so a losing cycle reports its loss rather than a
flattering zero.  A per-unit figure whose denominator is absent --
no discharged energy, no rated capacity -- returns ``None`` instead
of inventing a value.  An efficiency of zero where energy must come
back out is refused, never answered with an infinite charge.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "arbitrage_round_trip_loss_wh",
    "break_even_discharge_price_cents_per_kwh",
    "charge_cost_cents",
    "charge_energy_for_target_discharge_wh",
    "discharge_revenue_cents",
    "discharged_wh",
    "equivalent_full_cycles",
    "gross_margin_cents",
    "margin_per_discharged_kwh_cents",
    "net_margin_cents",
    "price_spread_cents_per_kwh",
    "spread_capture_bp",
    "wear_cost_per_cycle_cents",
]


def price_spread_cents_per_kwh(charge_price_cents: int, discharge_price_cents: int) -> int:
    """Signed gap between selling and buying price; negative is a trap."""
    validation.require_non_negative("charge_price_cents", charge_price_cents)
    validation.require_non_negative("discharge_price_cents", discharge_price_cents)
    return discharge_price_cents - charge_price_cents


def discharged_wh(charged_wh: int, efficiency_bp: int) -> int:
    """Energy that comes back out of a charge, after round-trip loss."""
    validation.require_non_negative("charged_wh", charged_wh)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return charged_wh * efficiency_bp // validation.FULL_BP


def arbitrage_round_trip_loss_wh(charged_wh: int, efficiency_bp: int) -> int:
    """Energy kept by the battery; charged minus discharged, exactly."""
    validation.require_non_negative("charged_wh", charged_wh)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return charged_wh - charged_wh * efficiency_bp // validation.FULL_BP


def charge_cost_cents(charged_wh: int, charge_price_cents: int) -> int:
    """What the charging energy cost, priced per kilowatt-hour."""
    validation.require_non_negative("charged_wh", charged_wh)
    validation.require_non_negative("charge_price_cents", charge_price_cents)
    return charged_wh * charge_price_cents // 1_000


def discharge_revenue_cents(out_wh: int, discharge_price_cents: int) -> int:
    """What the discharged energy earned at the selling price."""
    validation.require_non_negative("out_wh", out_wh)
    validation.require_non_negative("discharge_price_cents", discharge_price_cents)
    whole_kwh, part_wh = divmod(out_wh, 1_000)
    return whole_kwh * discharge_price_cents + (part_wh * discharge_price_cents // 1_000)


def gross_margin_cents(
    charged_wh: int,
    charge_price_cents: int,
    discharge_price_cents: int,
    efficiency_bp: int,
) -> int:
    """Signed margin of one charge-discharge swing before wear and fees."""
    validation.require_non_negative("charged_wh", charged_wh)
    validation.require_non_negative("charge_price_cents", charge_price_cents)
    validation.require_non_negative("discharge_price_cents", discharge_price_cents)
    validation.require_bp("efficiency_bp", efficiency_bp)
    out_wh = charged_wh * efficiency_bp // validation.FULL_BP
    earned = out_wh * discharge_price_cents // 1_000
    spent = charged_wh * charge_price_cents // 1_000
    return earned - spent


def break_even_discharge_price_cents_per_kwh(charge_price_cents: int, efficiency_bp: int) -> int:
    """Selling price that just repays the charge, rounded up, never short."""
    validation.require_non_negative("charge_price_cents", charge_price_cents)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(charge_price_cents * validation.FULL_BP, efficiency_bp)


def charge_energy_for_target_discharge_wh(target_wh: int, efficiency_bp: int) -> int:
    """Charge to take in so a target amount comes back out, rounded up."""
    validation.require_non_negative("target_wh", target_wh)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(target_wh * validation.FULL_BP, efficiency_bp)


def spread_capture_bp(captured_cents: int, available_cents: int) -> int | None:
    """Share of the day's best spread actually captured; unknown if none."""
    return validation.ratio_bp(
        "captured_cents",
        captured_cents,
        "available_cents",
        available_cents,
    )


def equivalent_full_cycles(throughput_wh: int, usable_capacity_wh: int) -> int | None:
    """Whole full cycles hidden in a throughput total; unknown unrated."""
    validation.require_non_negative("throughput_wh", throughput_wh)
    validation.require_non_negative("usable_capacity_wh", usable_capacity_wh)
    if usable_capacity_wh == 0:
        return None
    return throughput_wh // usable_capacity_wh


def wear_cost_per_cycle_cents(replacement_cents: int, lifetime_cycles: int) -> int | None:
    """Replacement cost spread over rated cycles; unknown if unrated."""
    validation.require_non_negative("replacement_cents", replacement_cents)
    validation.require_non_negative("lifetime_cycles", lifetime_cycles)
    if lifetime_cycles == 0:
        return None
    return replacement_cents // lifetime_cycles


def net_margin_cents(
    revenue_cents: int, energy_cost_cents: int, degradation_cents: int, fees_cents: int
) -> int:
    """Signed margin after energy, wear and market fees are all paid."""
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("energy_cost_cents", energy_cost_cents)
    validation.require_non_negative("degradation_cents", degradation_cents)
    validation.require_non_negative("fees_cents", fees_cents)
    return revenue_cents - energy_cost_cents - degradation_cents - fees_cents


def margin_per_discharged_kwh_cents(margin_cents: int, out_wh: int) -> int | None:
    """Signed margin earned per kilowatt-hour sold; unknown if none sold."""
    validation.require_range("margin_cents", margin_cents, -(10**12), 10**12)
    validation.require_non_negative("out_wh", out_wh)
    if out_wh == 0:
        return None
    scaled = margin_cents * 1_000
    if scaled >= 0:
        return scaled // out_wh
    return -((-scaled) // out_wh)
