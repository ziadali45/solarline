"""Boundary parsing: raw caller strings become exact typed values.

Money is integer cents, rates are integer basis points, power is integer
watts and energy integer watt-hours. Fractional cents are refused, never
rounded; out-of-range values are refused, never clamped.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal, InvalidOperation

from solarline import errors

FULL_BP = 10_000
"""One hundred percent in basis points; the single home for the scale."""

_CODE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_INT_RE = re.compile(r"^-?\d+$")


def parse_code(field: str, raw: str) -> str:
    """Record identifiers: short, shell-safe, no whitespace."""
    if not _CODE_RE.match(raw):
        raise errors.bad_value(field, "must be 1-64 chars of letters, digits, '.', '_' or '-'")
    return raw


def parse_text(field: str, raw: str) -> str:
    text = raw.strip()
    if not text:
        raise errors.bad_value(field, "must not be blank")
    return text


def parse_int(field: str, raw: str) -> int:
    if not _INT_RE.match(raw.strip()):
        raise errors.bad_value(field, "must be a whole number")
    return int(raw)


def parse_cents(field: str, raw: str) -> int:
    """Decimal dollars to integer cents; fractional cents refused."""
    try:
        amount = Decimal(raw.strip())
    except InvalidOperation:
        raise errors.bad_value(field, "must be a decimal amount") from None
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise errors.bad_value(field, "fractional cents are not accepted")
    return int(cents)


def format_cents(cents: int) -> str:
    """Integer cents to decimal string without float round-tripping."""
    sign = "-" if cents < 0 else ""
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}{whole}.{fraction:02d}"


def parse_bp(field: str, raw: str) -> int:
    """Basis points: 10000 bp is 100 percent."""
    value = parse_int(field, raw)
    if not 0 <= value <= FULL_BP:
        raise errors.bad_value(field, "basis points must be between 0 and 10000")
    return value


def parse_date(field: str, raw: str) -> str:
    """ISO calendar date, stored verbatim once proven real."""
    try:
        parsed = date.fromisoformat(raw.strip())
    except ValueError:
        raise errors.InputError("bad_date", f"{field}: not an ISO date: {raw!r}") from None
    return parsed.isoformat()


def stored_date(value: str) -> date:
    """Dates read back from storage were validated on the way in."""
    return date.fromisoformat(value)


def parse_bool(field: str, raw: str) -> bool:
    lowered = raw.strip().lower()
    if lowered in ("true", "yes", "1"):
        return True
    if lowered in ("false", "no", "0"):
        return False
    raise errors.bad_value(field, "must be true or false")


def escape_like(raw: str) -> str:
    """Escape LIKE wildcards so caller text matches literally."""
    return raw.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def check_range(field: str, value: int, minimum: int | None, maximum: int | None) -> int:
    if minimum is not None and value < minimum:
        raise errors.bad_value(field, f"must be at least {minimum}")
    if maximum is not None and value > maximum:
        raise errors.bad_value(field, f"must be at most {maximum}")
    return value


def require_non_negative(field: str, value: int) -> int:
    if value < 0:
        raise errors.InputError(f"negative_{field}", f"{field} must not be negative")
    return value


def require_positive(field: str, value: int) -> int:
    if value <= 0:
        raise errors.InputError(f"non_positive_{field}", f"{field} must be positive")
    return value


def require_bp(field: str, value: int, maximum: int = FULL_BP) -> int:
    """Basis-point figure inside its stated admissible band."""
    require_non_negative(field, value)
    if value > maximum:
        raise errors.InputError("bad_value", f"{field} must not exceed {maximum} bp")
    return value


def int_or_zero(row: dict[str, object], key: str) -> int:
    """Aggregate value as int; SQL NULL from an empty set reads zero."""
    value = row.get(key)
    return int(value) if isinstance(value, (int, float)) else 0


def ratio_bp(
    numerator_field: str,
    numerator: int,
    denominator_field: str,
    denominator: int,
) -> int | None:
    """Share of a total in bp, or unknown when the total is absent.

    A numerator above its total is a contradiction and is refused;
    an absent total returns ``None`` rather than a fabricated zero.
    """
    require_non_negative(numerator_field, numerator)
    require_non_negative(denominator_field, denominator)
    if numerator > denominator:
        raise errors.InputError(
            "bad_value",
            f"{numerator_field} must not exceed {denominator_field}",
        )
    if denominator == 0:
        return None
    return numerator * FULL_BP // denominator


def ceil_div(numerator: int, denominator: int) -> int:
    """Smallest integer not below the exact quotient."""
    return -(-numerator // denominator)


def require_range(field: str, value: int, minimum: int, maximum: int) -> int:
    """Refuse a signed reading outside the band a model covers."""
    if value < minimum or value > maximum:
        raise errors.InputError(
            "bad_value",
            f"{field} must be between {minimum} and {maximum}",
        )
    return value


def require_non_negative_fields(**fields: int) -> None:
    """Refuse the first negative field, in caller-stated order.

    Keyword names are the field names, so the typed error code
    and message match the single-field guard exactly.
    """
    for field, value in fields.items():
        require_non_negative(field, value)


def require_positive_fields(**fields: int) -> None:
    """Refuse the first non-positive field, in caller-stated order."""
    for field, value in fields.items():
        require_positive(field, value)


def require_bp_fields(**fields: int) -> None:
    """Refuse the first basis-point field outside the full band."""
    for field, value in fields.items():
        require_bp(field, value)
