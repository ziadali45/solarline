"""
Treasury: Bank mandates, payment runs, currency hedges and credit facilities keep cash
controlled and authorised.
"""

from __future__ import annotations

from solarline import declarations

BANK_MANDATE = declarations.chain(
    "finance",
    name="bank_mandate",
    fields=declarations.field_spec(
        "text:bank",
        "text:account_ref",
        "int:signatory_count",
        "int:required_signatures",
        "day:review_due_on",
    ),
    states=("draft", "active", "revoked"),
    readonly_fields=("bank", "account_ref"),
    summary_fields=("bank", "account_ref", "signatory_count", "required_signatures"),
    unique_fields=("account_ref",),
)

PAYMENT_RUN = declarations.chain(
    "finance",
    name="payment_run",
    fields=declarations.field_spec(
        "day:run_on",
        "int:payment_count",
        "cents:total_cents",
        "cents:limit_cents",
        "text:approved_by",
    ),
    states=("prepared", "approved", "executed", "rejected"),
    readonly_fields=("run_on", "payment_count"),
    summary_fields=("run_on", "payment_count", "total_cents", "limit_cents"),
    unique_fields=("run_on", "approved_by"),
)

FX_HEDGE = declarations.chain(
    "finance",
    name="fx_hedge",
    fields=declarations.field_spec(
        "text:currency_pair",
        "int:notional_cents",
        "int:hedged_bp",
        "day:matures_on",
        "int:rate_x10000",
    ),
    states=("open", "settled", "cancelled"),
    readonly_fields=("currency_pair", "notional_cents"),
    summary_fields=("currency_pair", "notional_cents", "hedged_bp", "matures_on"),
    unique_fields=("currency_pair", "matures_on"),
)

CREDIT_FACILITY = declarations.chain(
    "finance",
    name="credit_facility",
    fields=declarations.field_spec(
        "text:lender", "cents:limit_cents", "cents:drawn_cents", "day:expires_on", "int:margin_bp"
    ),
    states=("negotiating", "active", "expired", "repaid"),
    readonly_fields=("lender", "limit_cents"),
    summary_fields=("lender", "limit_cents", "drawn_cents", "expires_on"),
    unique_fields=("lender", "expires_on"),
)

ENTITIES = (BANK_MANDATE, PAYMENT_RUN, FX_HEDGE, CREDIT_FACILITY)
