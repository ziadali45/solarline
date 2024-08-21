"""Peer-to-peer energy-trading arithmetic: matching, fees, settlement.

Energy is integer watt-hours (Wh), money integer cents, prices cents
per kilowatt-hour and fees or shares basis points (bp, 10_000 bp is
100%).  Division truncates toward zero, signed savings included, so
a trade worse than the grid alternative says so.  An average price
with no matched volume returns ``None``.  A matched volume larger
than either side offered is a contradiction and is refused; the
platform fee is split between seller and buyer exactly, with the
buyer carrying any remainder cent so the split always reconciles.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "average_trade_price_cents_per_kwh",
    "buyer_fee_cents",
    "buyer_saving_vs_grid_cents",
    "buyer_total_cents",
    "match_rate_bp",
    "matched_volume_wh",
    "participant_settlement_balance_cents",
    "platform_fee_cents",
    "seller_fee_cents",
    "seller_premium_vs_export_cents",
    "seller_proceeds_cents",
    "trade_value_cents",
    "unmatched_demand_wh",
    "unmatched_offer_wh",
]


def matched_volume_wh(offer_wh: int, demand_wh: int) -> int:
    """Volume both sides agreed on: the smaller of offer and demand."""
    validation.require_non_negative("offer_wh", offer_wh)
    validation.require_non_negative("demand_wh", demand_wh)
    return min(offer_wh, demand_wh)


def unmatched_offer_wh(offer_wh: int, matched_wh: int) -> int:
    """Offered energy no buyer took; matched beyond the offer is refused."""
    validation.require_non_negative("offer_wh", offer_wh)
    validation.require_non_negative("matched_wh", matched_wh)
    if matched_wh > offer_wh:
        raise InputError("bad_value", "matched_wh must not exceed offer_wh")
    return offer_wh - matched_wh


def unmatched_demand_wh(demand_wh: int, matched_wh: int) -> int:
    """Buyer demand no seller covered, to be met from the grid instead."""
    validation.require_non_negative("demand_wh", demand_wh)
    validation.require_non_negative("matched_wh", matched_wh)
    if matched_wh > demand_wh:
        raise InputError("bad_value", "matched_wh must not exceed demand_wh")
    return demand_wh - matched_wh


def match_rate_bp(matched_wh: int, offered_wh: int) -> int | None:
    """Share of offered energy that found a buyer; unknown if none offered."""
    return validation.ratio_bp("matched_wh", matched_wh, "offered_wh", offered_wh)


def trade_value_cents(matched_wh: int, price_cents: int) -> int:
    """Gross value of a matched trade at the agreed price."""
    validation.require_non_negative("matched_wh", matched_wh)
    validation.require_non_negative("price_cents", price_cents)
    return matched_wh * price_cents // 1_000


def platform_fee_cents(value_cents: int, fee_bp: int) -> int:
    """Platform's cut of a trade's gross value."""
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("fee_bp", fee_bp)
    return value_cents * fee_bp // validation.FULL_BP


def seller_fee_cents(value_cents: int, fee_bp: int, seller_share_bp: int) -> int:
    """Seller's portion of the platform fee, by the stated split."""
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_bp("seller_share_bp", seller_share_bp)
    fee = value_cents * fee_bp // validation.FULL_BP
    return fee * seller_share_bp // validation.FULL_BP


def buyer_fee_cents(value_cents: int, fee_bp: int, seller_share_bp: int) -> int:
    """Buyer's portion of the fee; carries the remainder so parts reconcile."""
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_bp("seller_share_bp", seller_share_bp)
    fee = value_cents * fee_bp // validation.FULL_BP
    return fee - fee * seller_share_bp // validation.FULL_BP


def seller_proceeds_cents(value_cents: int, fee_bp: int, seller_share_bp: int) -> int:
    """What the seller banks: gross value less their share of the fee."""
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_bp("seller_share_bp", seller_share_bp)
    fee = value_cents * fee_bp // validation.FULL_BP
    return value_cents - fee * seller_share_bp // validation.FULL_BP


def buyer_total_cents(value_cents: int, fee_bp: int, seller_share_bp: int) -> int:
    """What the buyer pays: gross value plus their share of the fee."""
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_bp("seller_share_bp", seller_share_bp)
    fee = value_cents * fee_bp // validation.FULL_BP
    return value_cents + (fee - fee * seller_share_bp // validation.FULL_BP)


def buyer_saving_vs_grid_cents(
    matched_wh: int, grid_price_cents: int, trade_price_cents: int
) -> int:
    """Signed saving against buying the same energy from the grid."""
    validation.require_non_negative("matched_wh", matched_wh)
    validation.require_non_negative("grid_price_cents", grid_price_cents)
    validation.require_non_negative("trade_price_cents", trade_price_cents)
    gap = grid_price_cents - trade_price_cents
    product = matched_wh * gap
    if product >= 0:
        return product // 1_000
    return -((-product) // 1_000)


def seller_premium_vs_export_cents(
    matched_wh: int, trade_price_cents: int, export_price_cents: int
) -> int:
    """Signed premium over exporting the same energy to the grid."""
    validation.require_non_negative("matched_wh", matched_wh)
    validation.require_non_negative("trade_price_cents", trade_price_cents)
    validation.require_non_negative("export_price_cents", export_price_cents)
    gap = trade_price_cents - export_price_cents
    product = matched_wh * gap
    if product >= 0:
        return product // 1_000
    return -((-product) // 1_000)


def participant_settlement_balance_cents(credits_cents: int, debits_cents: int) -> int:
    """Signed settlement balance for a participant over a period."""
    validation.require_non_negative("credits_cents", credits_cents)
    validation.require_non_negative("debits_cents", debits_cents)
    return credits_cents - debits_cents


def average_trade_price_cents_per_kwh(total_value_cents: int, matched_wh: int) -> int | None:
    """Volume-weighted average trade price; unknown with no volume."""
    validation.require_non_negative("total_value_cents", total_value_cents)
    validation.require_non_negative("matched_wh", matched_wh)
    if matched_wh == 0:
        return None
    return total_value_cents * 1_000 // matched_wh
