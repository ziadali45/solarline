"""Literal migration DDL, second era: commissioning through ops."""

from __future__ import annotations

from solarline.migrations_core import _STAMP_COLUMNS, Migration

MIGRATIONS_OPS: list[Migration] = [
    (
        8,
        (
            """
    CREATE TABLE commissioning_test (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        tester_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        measured_value INTEGER NOT NULL,
        unit TEXT NOT NULL,
        pass_threshold INTEGER NOT NULL,
        tested_on TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE inspection (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        inspector_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        inspected_on TEXT NOT NULL,
        soiling_loss_bp INTEGER NOT NULL,
        hotspots_found INTEGER NOT NULL,
        findings TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        9,
        (
            """
    CREATE TABLE telemetry_import (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        source TEXT NOT NULL,
        period_start TEXT NOT NULL,
        period_end TEXT NOT NULL,
        rows_received INTEGER NOT NULL,
        rows_accepted INTEGER NOT NULL,
        checksum TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE meter_reading (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        channel TEXT NOT NULL,
        reading_on TEXT NOT NULL,
        energy_wh INTEGER NOT NULL,
        quality TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        10,
        (
            """
    CREATE TABLE fault_ticket (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        category TEXT NOT NULL,
        severity TEXT NOT NULL,
        summary TEXT NOT NULL,
        reported_on TEXT NOT NULL,
        due_on TEXT NOT NULL,
        assignee_id TEXT,
        lost_yield_wh INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE maintenance_plan (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        interval_days INTEGER NOT NULL,
        next_due_on TEXT NOT NULL,
        visit_price_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE maintenance_visit (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        plan_id TEXT NOT NULL,
        crew_id TEXT,
        scheduled_on TEXT NOT NULL,
        completed_on TEXT,
        outcome TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        11,
        (
            """
    CREATE TABLE warranty (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        component TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        serial_number TEXT,
        starts_on TEXT NOT NULL,
        expires_on TEXT NOT NULL,
        cover_limit_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE rma (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        warranty_id TEXT NOT NULL,
        fault_summary TEXT NOT NULL,
        raised_on TEXT NOT NULL,
        manufacturer_reference TEXT,
        claim_value_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        12,
        (
            """
    CREATE TABLE spare_part (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        sku TEXT NOT NULL,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        reorder_level INTEGER NOT NULL,
        unit_cost_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE stock_movement (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        part_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        quantity_delta INTEGER NOT NULL,
        moved_on TEXT NOT NULL,
        site_id TEXT,
        reference TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        13,
        (
            """
    CREATE TABLE milestone (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        label TEXT NOT NULL,
        share_bp INTEGER NOT NULL,
        amount_cents INTEGER NOT NULL,
        due_on TEXT NOT NULL,
        trigger TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE invoice (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        milestone_id TEXT,
        number TEXT NOT NULL,
        subtotal_cents INTEGER NOT NULL,
        tax_bp INTEGER NOT NULL,
        total_cents INTEGER NOT NULL,
        issued_on TEXT NOT NULL,
        due_on TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE payment (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        invoice_id TEXT NOT NULL,
        amount_cents INTEGER NOT NULL,
        received_on TEXT NOT NULL,
        method TEXT NOT NULL,
        reference TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        14,
        (
            """
    CREATE TABLE document (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT,
        kind TEXT NOT NULL,
        title TEXT NOT NULL,
        storage_ref TEXT NOT NULL,
        checksum TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE task (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        title TEXT NOT NULL,
        site_id TEXT,
        assignee_id TEXT,
        due_on TEXT NOT NULL,
        priority TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE safety_permit (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        issued_by_id TEXT NOT NULL,
        valid_from TEXT NOT NULL,
        valid_until TEXT NOT NULL,
        risk_assessment_done INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        15,
        (
            """
    CREATE TABLE installed_asset (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        serial_number TEXT,
        capacity_w INTEGER NOT NULL,
        installed_on TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE string_layout (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        panel_model_id TEXT NOT NULL,
        inverter_model_id TEXT NOT NULL,
        panels_in_series INTEGER NOT NULL,
        parallel_strings INTEGER NOT NULL,
        string_voc_mv INTEGER NOT NULL,
        array_w INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE monitoring_alert (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        raised_on TEXT NOT NULL,
        lost_yield_wh INTEGER NOT NULL,
        fault_ticket_id TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
]
