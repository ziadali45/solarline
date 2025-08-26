"""
Treasury: Bank mandates, payment runs, currency hedges and credit facilities keep cash
controlled and authorised.
"""

from __future__ import annotations

from solarline import declarations

BANK_MANDATE = declarations.chain(
    "finance",
    name="bank_mandate",
    fields=(
        declarations.text("bank"),
        declarations.text("account_ref"),
        declarations.integer("signatory_count", minimum=0),
        declarations.integer("required_signatures", minimum=0),
        declarations.day("review_due_on"),
    ),
    states=("draft", "active", "revoked"),
    readonly_fields=("bank", "account_ref"),
    summary_fields=("bank", "account_ref", "signatory_count", "required_signatures"),
    unique_fields=("account_ref",),
)

PAYMENT_RUN = declarations.chain(
    "finance",
    name="payment_run",
    fields=(
        declarations.day("run_on"),
        declarations.integer("payment_count", minimum=0),
        declarations.cents("total_cents", minimum=0),
        declarations.cents("limit_cents", minimum=0),
        declarations.text("approved_by"),
    ),
    states=("prepared", "approved", "executed", "rejected"),
    readonly_fields=("run_on", "payment_count"),
    summary_fields=("run_on", "payment_count", "total_cents", "limit_cents"),
    unique_fields=("run_on", "approved_by"),
)

FX_HEDGE = declarations.chain(
    "finance",
    name="fx_hedge",
    fields=(
        declarations.text("currency_pair"),
        declarations.integer("notional_cents", minimum=0),
        declarations.integer("hedged_bp", minimum=0),
        declarations.day("matures_on"),
        declarations.integer("rate_x10000", minimum=0),
    ),
    states=("open", "settled", "cancelled"),
    readonly_fields=("currency_pair", "notional_cents"),
    summary_fields=("currency_pair", "notional_cents", "hedged_bp", "matures_on"),
    unique_fields=("currency_pair", "matures_on"),
)

CREDIT_FACILITY = declarations.chain(
    "finance",
    name="credit_facility",
    fields=(
        declarations.text("lender"),
        declarations.cents("limit_cents", minimum=0),
        declarations.cents("drawn_cents", minimum=0),
        declarations.day("expires_on"),
        declarations.integer("margin_bp", minimum=0),
    ),
    states=("negotiating", "active", "expired", "repaid"),
    readonly_fields=("lender", "limit_cents"),
    summary_fields=("lender", "limit_cents", "drawn_cents", "expires_on"),
    unique_fields=("lender", "expires_on"),
)

ENTITIES = (BANK_MANDATE, PAYMENT_RUN, FX_HEDGE, CREDIT_FACILITY)
