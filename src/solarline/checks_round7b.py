"""Round-seven reconciliation checks, second registry.

Split from checks_round7 at the module size guard; the runner in
checks.py assembles both registries so each check is stated once."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from, field_checks

CHECKS_ROUND7B: tuple[Check, ...] = (
    checks_from(
        (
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
    )
    + field_checks(
        "flown_over_wind_limit|Flown drone flights stayed inside the wind limit|drone_flight|"
        "100|wind_ms_x10|flown|>",
        "delivered_survey_below_coverage|Delivered surveys met minimum coverage|"
        "thermography_survey|9500|coverage_bp|delivered|<",
    )
    + checks_from(
        (
            "hot_spots_exceed_modules_scanned",
            "Hot spots never exceed modules scanned",
            """
        SELECT id AS record_id, modules_scanned AS expected,
        hot_spots AS actual
        FROM thermography_survey WHERE hot_spots > modules_scanned
        """,
        ),
        (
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
        (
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
        (
            "notice_last_order_before_notice",
            "Last order days follow their notices",
            """
        SELECT id AS record_id, notice_on AS expected,
        last_order_on AS actual
        FROM obsolescence_notice WHERE last_order_on <= notice_on
        """,
        ),
        (
            "effective_supersession_incompatible",
            "Effective supersessions state a compatibility path",
            """
        SELECT id AS record_id, 'compatible' AS expected,
        compatibility AS actual
        FROM supersession
        WHERE state = 'effective' AND compatibility = 'none'
        """,
        ),
        (
            "issued_forecast_without_base",
            "Issued spare forecasts state an installed base",
            """
        SELECT id AS record_id, 1 AS expected,
        installed_base AS actual
        FROM spare_forecast
        WHERE state = 'issued' AND installed_base <= 0
        """,
        ),
        (
            "laydown_used_over_capacity",
            "Laydown usage stays inside stated capacity",
            """
        SELECT id AS record_id, capacity_m2 AS expected,
        used_m2 AS actual
        FROM laydown_area WHERE used_m2 > capacity_m2
        """,
        ),
        (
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
        (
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
        (
            "laydown_window_inverted",
            "Laydown areas release after they become available",
            """
        SELECT id AS record_id, available_from AS expected,
        available_until AS actual
        FROM laydown_area WHERE available_until <= available_from
        """,
        ),
        (
            "in_use_track_unrated",
            "Tracks in use state a load rating",
            """
        SELECT id AS record_id, 1 AS expected,
        load_rating_kg AS actual
        FROM access_track
        WHERE state = 'in_use' AND load_rating_kg <= 0
        """,
        ),
        (
            "approved_drainage_attenuation_short",
            "Approved drainage attenuation covers design runoff",
            """
        SELECT id AS record_id,
        CAST((impermeable_area_m2 * design_rainfall_mm
        - discharge_limit_lps * 21600 + 999) / 1000
        AS INTEGER) AS expected,
        attenuation_m3 AS actual
        FROM drainage_plan
        WHERE state IN ('approved', 'built')
        AND attenuation_m3 * 1000
        < impermeable_area_m2 * design_rainfall_mm
        - discharge_limit_lps * 21600
        """,
        ),
    )
    + field_checks(
        "granted_consent_dates_unordered|Granted consents expire after grant|"
        "watercourse_consent|granted_on|expires_on|granted|<=",
    )
    + checks_from(
        (
            "reported_water_verdict_mismatch",
            "Reported water verdicts match measurements",
            """
        SELECT id AS record_id,
        CASE WHEN turbidity_ntu_x10 > 250
        OR ph_x100 < 600 OR ph_x100 > 900
        THEN 'fail'
        WHEN turbidity_ntu_x10 > 200 THEN 'marginal'
        ELSE 'pass' END AS expected,
        verdict AS actual
        FROM water_quality_sample
        WHERE state = 'reported' AND verdict !=
        CASE WHEN turbidity_ntu_x10 > 250
        OR ph_x100 < 600 OR ph_x100 > 900
        THEN 'fail'
        WHEN turbidity_ntu_x10 > 200 THEN 'marginal'
        ELSE 'pass' END
        """,
        ),
    )
    + field_checks(
        "issued_flood_small_design_event|Issued flood assessments state a real design event|"
        "flood_risk_assessment|20|design_event_years|issued|<",
    )
    + checks_from(
        (
            "silt_inspection_overdue",
            "Silt controls are inspected by their due day",
            """
        SELECT id AS record_id, inspection_due_on AS expected,
        ? AS actual
        FROM silt_control
        WHERE state IN ('installed', 'inspected')
        AND inspection_due_on < ?
        """,
            True,
        ),
        (
            "settled_balancing_outside_tolerance",
            "Settled balancing delivered inside tolerance",
            """
        SELECT id AS record_id, instructed_wh * 95 / 100 AS expected,
        delivered_wh AS actual
        FROM balancing_action
        WHERE state = 'settled'
        AND delivered_wh * 100 < instructed_wh * 95
        """,
        ),
        (
            "curtailment_window_inverted",
            "Curtailment instructions end after they start",
            """
        SELECT id AS record_id, starts_on AS expected,
        ends_on AS actual
        FROM curtailment_instruction WHERE ends_on < starts_on
        """,
        ),
    )
    + field_checks(
        "active_export_limit_window_inverted|Active export limits run inside their window|"
        "export_limit|effective_from|effective_until|active|<=",
    )
    + checks_from(
        (
            "submitted_offer_incomplete",
            "Submitted flexibility offers state capacity and price",
            """
        SELECT id AS record_id, 1 AS expected, capacity_w AS actual
        FROM flexibility_offer
        WHERE state IN ('submitted', 'accepted', 'delivered')
        AND (capacity_w <= 0 OR price_cents_per_mwh <= 0)
        """,
        ),
        (
            "active_ancillary_without_capacity",
            "Active ancillary contracts state capacity",
            """
        SELECT id AS record_id, 1 AS expected, capacity_w AS actual
        FROM ancillary_contract
        WHERE state = 'active' AND capacity_w <= 0
        """,
        ),
    )
    + field_checks(
        "issued_repowering_no_uplift|Issued repowering assessments project an uplift|"
        "repowering_assessment|current_yield_kwh|projected_yield_kwh|issued|<=",
    )
    + checks_from(
        (
            "replaced_exceeds_planned_modules",
            "Replacement progress stays inside the plan",
            """
        SELECT id AS record_id, modules_planned AS expected,
        modules_replaced AS actual
        FROM module_replacement_programme
        WHERE modules_replaced > modules_planned
        """,
        ),
    )
    + field_checks(
        "completed_programme_incomplete|Completed programmes replaced every planned module|"
        "module_replacement_programme|modules_planned|modules_replaced|completed|<",
        "commissioned_upgrade_no_gain|Commissioned inverter upgrades raise capacity|"
        "inverter_upgrade|old_capacity_w|new_capacity_w|commissioned|<=",
        "verified_uplift_window_inverted|Verified uplift measured over a real window|"
        "yield_uplift_record|measured_from|measured_until|verified|<=",
    )
    + checks_from(
        (
            "verified_earthing_verdict_mismatch",
            "Verified earthing verdicts match measurements",
            """
        SELECT id AS record_id,
        CASE WHEN resistance_milliohm > limit_milliohm
        THEN 'fail'
        WHEN resistance_milliohm > limit_milliohm * 9 / 10
        THEN 'marginal' ELSE 'pass' END AS expected,
        verdict AS actual
        FROM earthing_test
        WHERE state = 'verified' AND verdict !=
        CASE WHEN resistance_milliohm > limit_milliohm
        THEN 'fail'
        WHEN resistance_milliohm > limit_milliohm * 9 / 10
        THEN 'marginal' ELSE 'pass' END
        """,
        ),
        (
            "issued_arc_flash_ppe_mismatch",
            "Issued arc-flash PPE matches incident energy",
            """
        SELECT id AS record_id,
        CASE WHEN incident_energy_cal_x100 <= 400 THEN 'cat1'
        WHEN incident_energy_cal_x100 <= 800 THEN 'cat2'
        WHEN incident_energy_cal_x100 <= 2500 THEN 'cat3'
        ELSE 'cat4' END AS expected,
        ppe_category AS actual
        FROM arc_flash_study
        WHERE state = 'issued' AND ppe_category !=
        CASE WHEN incident_energy_cal_x100 <= 400 THEN 'cat1'
        WHEN incident_energy_cal_x100 <= 800 THEN 'cat2'
        WHEN incident_energy_cal_x100 <= 2500 THEN 'cat3'
        ELSE 'cat4' END
        """,
        ),
        (
            "lightning_inspection_overdue",
            "Lightning protection is inspected by its due day",
            """
        SELECT id AS record_id, inspection_due_on AS expected,
        ? AS actual
        FROM lightning_protection
        WHERE state IN ('installed', 'inspected')
        AND inspection_due_on < ?
        """,
            True,
        ),
        (
            "degraded_surge_past_replacement",
            "Degraded surge devices are replaced by due day",
            """
        SELECT id AS record_id, replacement_due_on AS expected,
        ? AS actual
        FROM surge_device
        WHERE state = 'degraded' AND replacement_due_on < ?
        """,
            True,
        ),
    )
)
