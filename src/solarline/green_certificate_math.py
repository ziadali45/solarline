"""Green-certificate arithmetic: issuance, surrender, banking, penalties.

One certificate stands for one megawatt-hour (1_000_000 Wh) of
eligible generation.  Energy is integer watt-hours, money integer
cents, certificate counts are whole certificates and obligation or
expiry shares are basis points (bp, 10_000 bp is 100%).  Only whole
megawatt-hours mint a certificate; the residue carries toward the
next one.  Division truncates toward zero, signed net positions
included.  Coverage may exceed 100% and is reported as such, while
a rate with no obligation behind it returns ``None``.  Surrendering
more certificates than are held is refused, never clamped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "average_certificate_price_cents",
    "banked_surplus_certificates",
    "certificate_coverage_bp",
    "certificate_revenue_cents",
    "certificate_shortfall",
    "certificate_shortfall_penalty_cents",
    "certificates_issued",
    "certificates_to_buy",
    "compliance_rate_bp",
    "expiry_loss_certificates",
    "net_certificate_position_cents",
    "residual_wh_toward_next_certificate",
    "surrender_obligation_certificates",
    "surviving_banked_certificates",
]

_WH_PER_CERTIFICATE = 1_000_000


def certificates_issued(generated_wh: int) -> int:
    """Whole certificates minted by eligible generation."""
    validation.require_non_negative("generated_wh", generated_wh)
    return generated_wh // _WH_PER_CERTIFICATE


def residual_wh_toward_next_certificate(generated_wh: int) -> int:
    """Generation left over, carried toward the next certificate."""
    validation.require_non_negative("generated_wh", generated_wh)
    return generated_wh % _WH_PER_CERTIFICATE


def surrender_obligation_certificates(consumption_wh: int, obligation_bp: int) -> int:
    """Certificates to surrender against consumption, rounded up."""
    validation.require_non_negative("consumption_wh", consumption_wh)
    validation.require_bp("obligation_bp", obligation_bp)
    return validation.ceil_div(
        consumption_wh * obligation_bp, validation.FULL_BP * _WH_PER_CERTIFICATE
    )


def certificate_shortfall(required: int, held: int) -> int:
    """Certificates still missing; a surplus is a shortfall of zero."""
    validation.require_non_negative("required", required)
    validation.require_non_negative("held", held)
    return max(0, required - held)


def banked_surplus_certificates(held: int, surrendered: int) -> int:
    """Certificates left to bank after surrender; over-surrender refused."""
    validation.require_non_negative("held", held)
    validation.require_non_negative("surrendered", surrendered)
    if surrendered > held:
        raise InputError("bad_value", "surrendered must not exceed held")
    return held - surrendered


def certificates_to_buy(required: int, held: int, banked: int) -> int:
    """Certificates to purchase once holdings and banked stock are used."""
    validation.require_non_negative("required", required)
    validation.require_non_negative("held", held)
    validation.require_non_negative("banked", banked)
    return max(0, required - held - banked)


def certificate_shortfall_penalty_cents(
    shortfall: int, penalty_cents: int, multiplier_bp: int
) -> int:
    """Penalty for an uncovered shortfall, at the scheme multiplier."""
    validation.require_non_negative("shortfall", shortfall)
    validation.require_non_negative("penalty_cents", penalty_cents)
    validation.require_bp("multiplier_bp", multiplier_bp, maximum=20_000)
    raw = shortfall * penalty_cents
    return raw * multiplier_bp // validation.FULL_BP


def compliance_rate_bp(surrendered: int, required: int) -> int | None:
    """Share of the obligation actually surrendered on time."""
    return validation.ratio_bp(
        "surrendered",
        surrendered,
        "required",
        required,
    )


def certificate_coverage_bp(held: int, required: int) -> int | None:
    """Holdings against the obligation; over 100% is a banked surplus."""
    validation.require_non_negative("held", held)
    validation.require_non_negative("required", required)
    if required == 0:
        return None
    return held * validation.FULL_BP // required


def certificate_revenue_cents(sold: int, price_cents: int) -> int:
    """Sale proceeds for certificates sold into the market."""
    validation.require_non_negative("sold", sold)
    validation.require_non_negative("price_cents", price_cents)
    return sold * price_cents


def expiry_loss_certificates(banked: int, expiry_bp: int) -> int:
    """Banked certificates lapsing unused at the vintage deadline."""
    validation.require_non_negative("banked", banked)
    validation.require_bp("expiry_bp", expiry_bp)
    return banked * expiry_bp // validation.FULL_BP


def surviving_banked_certificates(banked: int, expiry_bp: int) -> int:
    """Banked stock still valid after expiry takes its share."""
    validation.require_non_negative("banked", banked)
    validation.require_bp("expiry_bp", expiry_bp)
    return banked - banked * expiry_bp // validation.FULL_BP


def net_certificate_position_cents(
    revenue_cents: int, penalty_cents: int, purchase_cost_cents: int
) -> int:
    """Signed certificate result after penalties and purchases."""
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("penalty_cents", penalty_cents)
    validation.require_non_negative("purchase_cost_cents", purchase_cost_cents)
    return revenue_cents - penalty_cents - purchase_cost_cents


def average_certificate_price_cents(total_spend_cents: int, certificates: int) -> int | None:
    """Average price paid per certificate; unknown if none were bought."""
    validation.require_non_negative("total_spend_cents", total_spend_cents)
    validation.require_non_negative("certificates", certificates)
    if certificates == 0:
        return None
    return total_spend_cents // certificates
