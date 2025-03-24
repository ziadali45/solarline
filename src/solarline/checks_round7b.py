"""Round-seven reconciliation checks, second registry.

Split from checks_round7 at the module size guard; the runner in
checks.py assembles both registries so each check is stated once.
"""

from __future__ import annotations

from solarline.checkspec import Check

CHECKS_ROUND7B: tuple[Check, ...] = (
    Check(
        "completed_programme_open_major",
        "Completed programmes hold no open major finding",
        """
        SELECT f.id AS record_id, 'closed' AS expected,
               f.state AS actual
        FROM audit_finding f
        JOIN audit_programme p ON p.id = f.programme_id
        WHERE p.state = 'completed' AND f.severity = 'major'
          AND f.state != 'closed'
        """,
    ),
    Check(
        "flown_over_wind_limit",
        "Flown drone flights stayed inside the wind limit",
        """
        SELECT id AS record_id, 100 AS expected,
               wind_ms_x10 AS actual
        FROM drone_flight
        WHERE state = 'flown' AND wind_ms_x10 > 100
        """,
    ),
    Check(
        "delivered_survey_below_coverage",
        "Delivered surveys met minimum coverage",
        """
        SELECT id AS record_id, 9500 AS expected,
               coverage_bp AS actual
        FROM thermography_survey
        WHERE state = 'delivered' AND coverage_bp < 9500
        """,
    ),
    Check(
        "hot_spots_exceed_modules_scanned",
        "Hot spots never exceed modules scanned",
        """
        SELECT id AS record_id, modules_scanned AS expected,
               hot_spots AS actual
        FROM thermography_survey WHERE hot_spots > modules_scanned
        """,
    ),
    Check(
        "sent_imagery_without_checksum",
        "Sent imagery states a verifiable checksum",
        """
        SELECT id AS record_id, 12 AS expected,
               LENGTH(TRIM(checksum)) AS actual
        FROM imagery_delivery
        WHERE state IN ('sent', 'acknowledged')
          AND LENGTH(TRIM(checksum)) < 12
        """,
    ),
    Check(
        "buy_orders_after_last_day",
        "Approved buys order before the last order day",
        """
        SELECT b.id AS record_id, n.last_order_on AS expected,
               b.order_by_on AS actual
        FROM last_time_buy b
        JOIN obsolescence_notice n ON n.id = b.notice_id
        WHERE b.state IN ('approved', 'ordered', 'received')
          AND b.order_by_on > n.last_order_on
        """,
    ),
    Check(
        "notice_last_order_before_notice",
        "Last order days follow their notices",
        """
        SELECT id AS record_id, notice_on AS expected,
               last_order_on AS actual
        FROM obsolescence_notice WHERE last_order_on <= notice_on
        """,
    ),
    Check(
        "effective_supersession_incompatible",
        "Effective supersessions state a compatibility path",
        """
        SELECT id AS record_id, 'compatible' AS expected,
               compatibility AS actual
        FROM supersession
        WHERE state = 'effective' AND compatibility = 'none'
        """,
    ),
    Check(
        "issued_forecast_without_base",
        "Issued spare forecasts state an installed base",
        """
        SELECT id AS record_id, 1 AS expected,
               installed_base AS actual
        FROM spare_forecast
        WHERE state = 'issued' AND installed_base <= 0
        """,
    ),
    Check(
        "laydown_used_over_capacity",
        "Laydown usage stays inside stated capacity",
        """
        SELECT id AS record_id, capacity_m2 AS expected,
               used_m2 AS actual
        FROM laydown_area WHERE used_m2 > capacity_m2
        """,
    ),
    Check(
        "delivery_over_plan_mass",
        "Booked deliveries stay inside the traffic plan cap",
        """
        SELECT d.id AS record_id, p.max_vehicle_kg AS expected,
               d.vehicle_kg AS actual
        FROM delivery_booking d
        JOIN traffic_management_plan p
          ON p.site_id = d.site_id AND p.state = 'approved'
        WHERE d.state != 'cancelled'
          AND d.vehicle_kg > p.max_vehicle_kg
        """,
    ),
    Check(
        "moved_load_without_escort",
        "Moved abnormal loads state their escort",
        """
        SELECT id AS record_id, 'escort_ref' AS expected,
               'missing' AS actual
        FROM abnormal_load
        WHERE state = 'moved'
          AND (escort_ref IS NULL OR TRIM(escort_ref) = '')
        """,
    ),
    Check(
        "laydown_window_inverted",
        "Laydown areas release after they become available",
        """
        SELECT id AS record_id, available_from AS expected,
               available_until AS actual
        FROM laydown_area WHERE available_until <= available_from
        """,
    ),
    Check(
        "in_use_track_unrated",
        "Tracks in use state a load rating",
        """
        SELECT id AS record_id, 1 AS expected,
               load_rating_kg AS actual
        FROM access_track
        WHERE state = 'in_use' AND load_rating_kg <= 0
        """,
    ),
)
