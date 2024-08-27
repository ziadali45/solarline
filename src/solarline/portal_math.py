"""Customer portal arithmetic in exact integer units.

Money is integer cents, shares and rates are basis points (bp,
10_000 bp is 100%), energy is watt-hours (Wh), power is watts (W)
and periods are whole days or minutes as each name states.  Signed
results stay signed: a freshness lag below zero means the newest
data is stamped in the future, and export headroom below zero means
the row limit is already breached.  A rate whose denominator is
absent returns ``None`` -- unknown -- rather than a fabricated
zero, and impossible combinations are refused, never clamped.

The models are deliberately plain: engagement counts active
customer-days against the customer-days the period offered,
notifications are judged on what was delivered rather than sent,
and deflection value nets the portal's own running cost against
the assisted contacts it avoided.  Anything a portal would need
beyond that -- identity, rendering, transport -- belongs to the
application layer, not to the arithmetic that feeds its reports.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "account_activation_funnel_bp",
    "customer_engagement_rate_bp",
    "data_freshness_lag_minutes",
    "download_volume_cost_cents",
    "export_completeness_bp",
    "export_row_limit_headroom_bp",
    "notification_open_rate_bp",
    "portal_adoption_bp",
    "portal_uptime_bp",
    "self_service_deflection_bp",
    "session_error_rate_bp",
    "support_ticket_deflection_value_cents",
]

_MB_PER_GB = 1_024
# A lag beyond a leap year of minutes is a broken clock, not staleness.
_MAX_LAG_MINUTES = 527_040


def export_completeness_bp(exported_rows: int, expected_rows: int) -> int | None:
    """Share of the rows an export should hold that it actually holds.

    An export expecting no rows has unknown completeness; more rows
    than expected means the query scope drifted and is refused.
    """
    return validation.ratio_bp("exported_rows", exported_rows, "expected_rows", expected_rows)


def customer_engagement_rate_bp(
    active_customer_days: int, customers: int, period_days: int
) -> int | None:
    """Active customer-days as a share of those the period offered.

    Counting days rather than logins keeps one keen customer from
    masking a silent majority; no customers or no days is unknown.
    """
    validation.require_non_negative("customers", customers)
    validation.require_non_negative("period_days", period_days)
    return validation.ratio_bp(
        "active_customer_days",
        active_customer_days,
        "offered_customer_days",
        customers * period_days,
    )


def data_freshness_lag_minutes(current_minute: int, latest_data_minute: int) -> int:
    """Signed age of the newest portal data, in whole minutes.

    Negative means the newest reading is stamped ahead of the
    clock -- a skew to fix, not freshness to celebrate -- so the
    sign is kept and only absurd magnitudes are refused.
    """
    validation.require_non_negative("current_minute", current_minute)
    validation.require_non_negative("latest_data_minute", latest_data_minute)
    return validation.require_range(
        "lag_minutes",
        current_minute - latest_data_minute,
        -_MAX_LAG_MINUTES,
        _MAX_LAG_MINUTES,
    )


def portal_adoption_bp(portal_accounts: int, eligible_accounts: int) -> int | None:
    """Share of eligible accounts that have taken up the portal.

    Eligibility is the denominator because accounts never offered
    access say nothing about whether the portal is wanted.
    """
    return validation.ratio_bp(
        "portal_accounts", portal_accounts, "eligible_accounts", eligible_accounts
    )


def download_volume_cost_cents(downloaded_mb: int, free_mb: int, cents_per_gb: int) -> int:
    """Egress cost of downloads beyond the free monthly allowance.

    Billable megabytes are priced per gigabyte and rounded up, so
    a part-gigabyte is never given away by integer division.
    """
    validation.require_non_negative("downloaded_mb", downloaded_mb)
    validation.require_non_negative("free_mb", free_mb)
    validation.require_positive("cents_per_gb", cents_per_gb)
    billable_mb = downloaded_mb - free_mb
    if billable_mb <= 0:
        return 0
    return validation.ceil_div(billable_mb * cents_per_gb, _MB_PER_GB)


def notification_open_rate_bp(opened: int, sent: int, bounced: int) -> int | None:
    """Share of delivered notifications that were opened.

    Bounces never reached a customer, so they leave the denominator
    rather than counting as disinterest.
    """
    validation.require_non_negative("sent", sent)
    validation.require_non_negative("bounced", bounced)
    if bounced > sent:
        raise errors.InputError("bad_value", "bounced must not exceed sent")
    return validation.ratio_bp("opened", opened, "delivered", sent - bounced)


def self_service_deflection_bp(
    self_service_resolved: int, assisted_resolved: int, abandoned: int
) -> int | None:
    """Share of all requests the portal resolved without staff.

    Abandoned requests stay in the denominator: a customer who
    gave up was not deflected, however quiet the queue looks.
    """
    validation.require_non_negative("assisted_resolved", assisted_resolved)
    validation.require_non_negative("abandoned", abandoned)
    total = self_service_resolved + assisted_resolved + abandoned
    return validation.ratio_bp(
        "self_service_resolved", self_service_resolved, "total_requests", total
    )


def portal_uptime_bp(total_minutes: int, downtime_minutes: int) -> int | None:
    """Share of the period the portal was up, from its downtime.

    Downtime longer than the period is a contradiction; a period
    of no minutes has unknown uptime, not perfect uptime.
    """
    validation.require_non_negative("total_minutes", total_minutes)
    validation.require_non_negative("downtime_minutes", downtime_minutes)
    if downtime_minutes > total_minutes:
        raise errors.InputError("bad_value", "downtime_minutes must not exceed total_minutes")
    return validation.ratio_bp(
        "up_minutes", total_minutes - downtime_minutes, "total_minutes", total_minutes
    )


def account_activation_funnel_bp(invited: int, registered: int, activated: int) -> int | None:
    """End-to-end activation share across the invite funnel.

    Each stage must nest inside the previous one; the headline
    rate is activations over invites, with the middle stage kept
    as a consistency check rather than a second headline.
    """
    validation.require_non_negative("invited", invited)
    validation.require_non_negative("registered", registered)
    validation.require_non_negative("activated", activated)
    if registered > invited or activated > registered:
        raise errors.InputError(
            "bad_value", "funnel stages must nest: activated <= registered <= invited"
        )
    return validation.ratio_bp("activated", activated, "invited", invited)


def support_ticket_deflection_value_cents(
    deflected_tickets: int, cost_per_ticket_cents: int, portal_cost_cents: int
) -> int:
    """Signed net saving from tickets the portal deflected.

    Gross avoided handling cost less what the portal itself cost
    to run; negative means the portal cost more than it saved.
    """
    validation.require_non_negative("deflected_tickets", deflected_tickets)
    validation.require_positive("cost_per_ticket_cents", cost_per_ticket_cents)
    validation.require_non_negative("portal_cost_cents", portal_cost_cents)
    return deflected_tickets * cost_per_ticket_cents - portal_cost_cents


def export_row_limit_headroom_bp(rows_used: int, row_limit: int) -> int | None:
    """Signed headroom under an export row limit, in bp of the limit.

    Negative headroom is a breached limit and is reported as such
    rather than clamped to zero; no limit and no rows is unknown.
    """
    validation.require_non_negative("rows_used", rows_used)
    validation.require_non_negative("row_limit", row_limit)
    if row_limit == 0:
        if rows_used > 0:
            raise errors.InputError("bad_value", "rows_used given without a row_limit")
        return None
    return (row_limit - rows_used) * validation.FULL_BP // row_limit


def session_error_rate_bp(error_events: int, sessions: int, tolerated_bp: int) -> int | None:
    """Error events per session in bp, judged against a tolerance.

    Errors can outnumber sessions, so this is a rate, not a share;
    exceeding the tolerated rate is refused to the caller as an
    incident signal rather than quietly reported.
    """
    validation.require_non_negative("error_events", error_events)
    validation.require_non_negative("sessions", sessions)
    validation.require_bp("tolerated_bp", tolerated_bp, maximum=2 * validation.FULL_BP)
    if sessions == 0:
        if error_events > 0:
            raise errors.InputError("bad_value", "error_events given without sessions")
        return None
    rate_bp = error_events * validation.FULL_BP // sessions
    if rate_bp > tolerated_bp:
        raise errors.InputError("bad_value", "session error rate exceeds tolerated_bp")
    return rate_bp
