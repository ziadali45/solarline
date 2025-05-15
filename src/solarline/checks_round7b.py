"""Round-seven reconciliation checks, second registry.

Split from checks_round7 at the module size guard; the runner in
checks.py assembles both registries so each check is stated once."""

from __future__ import annotations

from solarline.checkspec import Check, checks_from

CHECKS_ROUND7B: tuple[Check, ...] = checks_from(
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
    (
        "flown_over_wind_limit",
        "Flown drone flights stayed inside the wind limit",
        """
        SELECT id AS record_id, 100 AS expected,
        wind_ms_x10 AS actual
        FROM drone_flight
        WHERE state = 'flown' AND wind_ms_x10 > 100
        """,
    ),
    (
        "delivered_survey_below_coverage",
        "Delivered surveys met minimum coverage",
        """
        SELECT id AS record_id, 9500 AS expected,
        coverage_bp AS actual
        FROM thermography_survey
        WHERE state = 'delivered' AND coverage_bp < 9500
        """,
    ),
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
    (
        "granted_consent_dates_unordered",
        "Granted consents expire after grant",
        """
        SELECT id AS record_id, granted_on AS expected,
        expires_on AS actual
        FROM watercourse_consent
        WHERE state = 'granted' AND expires_on <= granted_on
        """,
    ),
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
    (
        "issued_flood_small_design_event",
        "Issued flood assessments state a real design event",
        """
        SELECT id AS record_id, 20 AS expected,
        design_event_years AS actual
        FROM flood_risk_assessment
        WHERE state = 'issued' AND design_event_years < 20
        """,
    ),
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
    (
        "active_export_limit_window_inverted",
        "Active export limits run inside their window",
        """
        SELECT id AS record_id, effective_from AS expected,
        effective_until AS actual
        FROM export_limit
        WHERE state = 'active' AND effective_until <= effective_from
        """,
    ),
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
    (
        "issued_repowering_no_uplift",
        "Issued repowering assessments project an uplift",
        """
        SELECT id AS record_id, current_yield_kwh AS expected,
        projected_yield_kwh AS actual
        FROM repowering_assessment
        WHERE state = 'issued'
        AND projected_yield_kwh <= current_yield_kwh
        """,
    ),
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
    (
        "completed_programme_incomplete",
        "Completed programmes replaced every planned module",
        """
        SELECT id AS record_id, modules_planned AS expected,
        modules_replaced AS actual
        FROM module_replacement_programme
        WHERE state = 'completed'
        AND modules_replaced < modules_planned
        """,
    ),
    (
        "commissioned_upgrade_no_gain",
        "Commissioned inverter upgrades raise capacity",
        """
        SELECT id AS record_id, old_capacity_w AS expected,
        new_capacity_w AS actual
        FROM inverter_upgrade
        WHERE state = 'commissioned'
        AND new_capacity_w <= old_capacity_w
        """,
    ),
    (
        "verified_uplift_window_inverted",
        "Verified uplift measured over a real window",
        """
        SELECT id AS record_id, measured_from AS expected,
        measured_until AS actual
        FROM yield_uplift_record
        WHERE state = 'verified'
        AND measured_until <= measured_from
        """,
    ),
    Check(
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
    Check(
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
    Check(
        "lightning_inspection_overdue",
        "Lightning protection is inspected by its due day",
        """
        SELECT id AS record_id, inspection_due_on AS expected,
               ? AS actual
        FROM lightning_protection
        WHERE state IN ('installed', 'inspected')
          AND inspection_due_on < ?
        """,
        needs_as_of=True,
    ),
    Check(
        "degraded_surge_past_replacement",
        "Degraded surge devices are replaced by due day",
        """
        SELECT id AS record_id, replacement_due_on AS expected,
               ? AS actual
        FROM surge_device
        WHERE state = 'degraded' AND replacement_due_on < ?
        """,
        needs_as_of=True,
    ),
)
