"""Reporting books: set-based aggregates over operational records.

Each book is one or two aggregate queries, never per-record loops.
Unknown figures stay unknown: a ratio with no denominator is None,
not zero.
"""

from __future__ import annotations

from typing import Any

from solarline import engine, errors, reports_diary, store, validation
from solarline.config import DEFAULT_CONFIG, DomainConfig
from solarline.reports_academy import academy_book
from solarline.reports_access import access_book
from solarline.reports_accessops import accessops_book
from solarline.reports_ancillaryops import ancillaryops_book
from solarline.reports_archiveops import archiveops_book
from solarline.reports_assetops import assetops_book
from solarline.reports_assets import component_book, retirement_book, transfer_book, valuation_book
from solarline.reports_audit import audit_book
from solarline.reports_batteryops import batteryops_book
from solarline.reports_billingops import billingops_book
from solarline.reports_cableops import cableops_book
from solarline.reports_capacityops import capacityops_book
from solarline.reports_carbon import carbon_book
from solarline.reports_care import care_book
from solarline.reports_charging import charging_book, roaming_book
from solarline.reports_cleaningops import cleaningops_book
from solarline.reports_commercialops import commercialops_book
from solarline.reports_commsops import commsops_book
from solarline.reports_community import allocation_book, community_book
from solarline.reports_competencyops import competencyops_book
from solarline.reports_connectorops import connectorops_book
from solarline.reports_corrosionops import corrosionops_book
from solarline.reports_crm import activity_book, campaign_book, lead_funnel_book, pipeline_book
from solarline.reports_customsops import customsops_book
from solarline.reports_cyber import firmware_book, security_book
from solarline.reports_dataops import dataops_book
from solarline.reports_decommissioningops import decommissioningops_book
from solarline.reports_degradationops import degradationops_book
from solarline.reports_design import design_book
from solarline.reports_dispatch import dispatch_book
from solarline.reports_domain import contract_book, procurement_book, safety_book
from solarline.reports_drainageops import drainageops_book
from solarline.reports_drone import drone_book
from solarline.reports_earthingops import earthingops_book
from solarline.reports_ecology import ecology_book
from solarline.reports_engagement import engagement_book
from solarline.reports_environment import environment_book
from solarline.reports_eol import eol_book
from solarline.reports_erosionops import erosionops_book
from solarline.reports_evops import evops_book
from solarline.reports_exportops import exportops_book
from solarline.reports_fencingops import fencingops_book
from solarline.reports_fieldops import fieldops_book
from solarline.reports_fire import fire_book
from solarline.reports_fleetops import fleetops_book
from solarline.reports_flexibility import flexibility_book
from solarline.reports_floodops import floodops_book
from solarline.reports_generatorops import generatorops_book
from solarline.reports_glareops import glareops_book
from solarline.reports_gridcode import gridcode_book
from solarline.reports_gridops import gridops_book
from solarline.reports_hailops import hailops_book
from solarline.reports_harmonicsops import harmonicsops_book
from solarline.reports_heritageops import heritageops_book
from solarline.reports_imageryops import imageryops_book
from solarline.reports_insulationops import insulationops_book
from solarline.reports_insurance import claims_book, insurance_book
from solarline.reports_inverterops import inverterops_book
from solarline.reports_ivcurveops import ivcurveops_book
from solarline.reports_land import bond_book, easement_book, land_book
from solarline.reports_landops import landops_book
from solarline.reports_leaseops import leaseops_book
from solarline.reports_legal import legal_book
from solarline.reports_liaisonops import liaisonops_book
from solarline.reports_lightningops import lightningops_book
from solarline.reports_lockoutops import lockoutops_book
from solarline.reports_logistics import logistics_book
from solarline.reports_microgridops import microgridops_book
from solarline.reports_mounting import mounting_book
from solarline.reports_noiseops import noiseops_book
from solarline.reports_obsolescence import obsolescence_book
from solarline.reports_offsetops import offsetops_book
from solarline.reports_ops import (
    ageing_book,
    alert_book,
    asset_book,
    billing_book,
    catalog_book,
    contract_expiry_book,
    crew_book,
    customer_book,
    document_book,
    export_book,
    fault_age_book,
    grid_book,
    incident_book,
    maintenance_book,
    maintenance_due_book,
    metering_book,
    permit_book,
    project_book,
    quote_book,
    rma_book,
    staff_book,
    supplier_book,
    survey_book,
    task_book,
    training_book,
)
from solarline.reports_panelops import panelops_book
from solarline.reports_pestops import pestops_book
from solarline.reports_portal import portal_book
from solarline.reports_privacyops import privacyops_book
from solarline.reports_protection import protection_book
from solarline.reports_quality import calibration_book, quality_book
from solarline.reports_recyclingops import recyclingops_book
from solarline.reports_relayops import relayops_book
from solarline.reports_repowering import repowering_book
from solarline.reports_reserveops import reserveops_book
from solarline.reports_retrofitops import retrofitops_book
from solarline.reports_returns import claim_decision_book, rma_logistics_book
from solarline.reports_roofing import roofing_book
from solarline.reports_safetyops import safetyops_book
from solarline.reports_scadaops import scadaops_book
from solarline.reports_securityops import securityops_book
from solarline.reports_seismicops import seismicops_book
from solarline.reports_sensorops import sensorops_book
from solarline.reports_settlementops import settlementops_book
from solarline.reports_snaggingops import snaggingops_book
from solarline.reports_snowops import snowops_book
from solarline.reports_stocktakeops import stocktakeops_book
from solarline.reports_storm import storm_book
from solarline.reports_switchgearops import switchgearops_book
from solarline.reports_tariff import commitment_book, optimisation_book, tariff_book
from solarline.reports_telemetryops import telemetryops_book
from solarline.reports_thermalops import thermalops_book
from solarline.reports_trackerops import trackerops_book
from solarline.reports_trading import trading_book
from solarline.reports_transformerops import transformerops_book
from solarline.reports_treasury import treasury_book
from solarline.reports_vegetationops import vegetationops_book
from solarline.reports_ventilationops import ventilationops_book
from solarline.reports_warehouse import warehouse_book
from solarline.reports_wasteops import wasteops_book
from solarline.reports_water import water_book
from solarline.reports_waterops import waterops_book
from solarline.reports_windops import windops_book
from solarline.reports_workforce import fleet_book, workforce_book
from solarline.yield_math import performance_ratio_bp

Book = dict[str, Any]


def pipeline(store: store.Store, catalog: engine.Catalog) -> Book:
    """Record counts by entity and state across the whole catalog."""
    result: Book = {}
    for entity in catalog.entities():
        rows = store.query(f"SELECT state, COUNT(*) AS n FROM {entity.table} GROUP BY state")
        result[entity.name] = {str(r["state"]): int(r["n"]) for r in rows}
    return result


def quote_conversion(store: store.Store) -> Book:
    rows = store.query("SELECT state, COUNT(*) AS n FROM quote GROUP BY state")
    counts = {str(r["state"]): int(r["n"]) for r in rows}
    decided = counts.get("accepted", 0) + counts.get("declined", 0)
    rate = counts.get("accepted", 0) * 10000 // decided if decided else None
    return {"by_state": counts, "conversion_bp": rate}


def capacity_book(store: store.Store) -> Book:
    row = store.aggregate(
        "SELECT COALESCE(SUM(capacity_w), 0) AS quoted_w FROM quote WHERE state = 'accepted'"
    )
    projects = store.aggregate(
        "SELECT COALESCE(SUM(capacity_w), 0) AS project_w, "
        "COALESCE(SUM(budget_cents), 0) AS budget_cents FROM project "
        "WHERE state != 'cancelled'"
    )
    regions = store.query(
        "SELECT grid_region, COUNT(*) AS sites FROM site "
        "WHERE state != 'cancelled' GROUP BY grid_region ORDER BY grid_region"
    )
    return {
        "accepted_quote_w": validation.int_or_zero(row, "quoted_w"),
        "project_w": validation.int_or_zero(projects, "project_w"),
        "project_budget_cents": validation.int_or_zero(projects, "budget_cents"),
        "sites_by_region": regions,
    }


def performance_book(store: store.Store) -> Book:
    """Generation per site against its issued yield estimate."""
    rows = store.query(
        """
        SELECT s.id AS site_id,
               COALESCE(SUM(m.energy_wh), 0) AS generation_wh,
               (SELECT annual_yield_wh FROM yield_estimate y
                WHERE y.site_id = s.id AND y.state IN ('issued', 'accepted')
                ORDER BY y.created_at DESC LIMIT 1) AS expected_wh
        FROM site s
        LEFT JOIN meter_reading m
          ON m.site_id = s.id AND m.channel = 'generation'
         AND m.state IN ('recorded', 'verified')
        GROUP BY s.id
        ORDER BY s.id
        """
    )
    for row in rows:
        expected = row["expected_wh"]
        row["performance_ratio_bp"] = (
            performance_ratio_bp(int(row["generation_wh"]), int(expected)) if expected else None
        )
    return {"sites": rows}


def fault_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT severity, COUNT(*) AS open_tickets,
               COALESCE(SUM(lost_yield_wh), 0) AS lost_yield_wh,
               SUM(CASE WHEN due_on < ? THEN 1 ELSE 0 END) AS overdue
        FROM fault_ticket
        WHERE state IN ('open', 'triaged', 'in_progress')
        GROUP BY severity ORDER BY severity
        """,
        (day,),
    )
    return {"as_of": day, "by_severity": rows}


def warranty_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT component, COUNT(*) AS warranties,
               COALESCE(SUM(cover_limit_cents), 0) AS cover_cents,
               SUM(CASE WHEN expires_on < ? THEN 1 ELSE 0 END) AS expired_by_date
        FROM warranty WHERE state IN ('active', 'claim_open')
        GROUP BY component ORDER BY component
        """,
        (day,),
    )
    return {"as_of": day, "by_component": rows}


def stock_book(store: store.Store) -> Book:
    rows = store.query(
        """
        SELECT p.id AS part_id, p.sku, p.reorder_level,
               COALESCE(SUM(m.quantity_delta), 0) AS balance
        FROM spare_part p
        LEFT JOIN stock_movement m
          ON m.part_id = p.id AND m.state IN ('recorded', 'verified')
        WHERE p.state = 'stocked'
        GROUP BY p.id ORDER BY p.sku
        """
    )
    for row in rows:
        row["below_reorder"] = int(row["balance"]) <= int(row["reorder_level"])
    return {"parts": rows}


def invoice_book(store: store.Store, as_of: str) -> Book:
    day = validation.parse_date("as_of", as_of)
    rows = store.query(
        """
        SELECT state, COUNT(*) AS invoices,
               COALESCE(SUM(total_cents), 0) AS total_cents,
               SUM(CASE WHEN due_on < ? AND state IN ('issued', 'part_paid')
                        THEN total_cents ELSE 0 END) AS overdue_cents
        FROM invoice WHERE state != 'void'
        GROUP BY state ORDER BY state
        """,
        (day,),
    )
    paid = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS received_cents "
        "FROM payment WHERE state = 'cleared'"
    )
    return {
        "as_of": day,
        "by_state": rows,
        "received_cents": validation.int_or_zero(paid, "received_cents"),
    }


def diary(store: store.Store, as_of: str) -> Book:
    """Everything due on or before the date, across operational areas."""
    day = validation.parse_date("as_of", as_of)
    sources = reports_diary.DIARY_SOURCES
    items: list[dict[str, Any]] = []
    for entity, sql in sources:
        for row in store.query(sql, (day,)):
            items.append({"entity": entity, **row})
    items.sort(key=lambda r: (str(r["due_on"]), str(r["entity"]), str(r["id"])))
    return {"as_of": day, "items": items}


def search(store: store.Store, catalog: engine.Catalog, text: str, limit: int = 20) -> Book:
    """Literal substring search over summary fields, one query per entity."""
    if not text.strip():
        raise errors.InputError("bad_value", "search text must not be blank")
    pattern = f"%{validation.escape_like(text.strip())}%"
    hits: list[dict[str, Any]] = []
    for entity in catalog.entities():
        if len(hits) >= limit:
            break
        fields = entity.summary_fields or ("id",)
        clauses = " OR ".join(f"{name} LIKE ? ESCAPE '\\'" for name in fields)
        rows = store.query(
            f"SELECT id, state FROM {entity.table} WHERE {clauses} ORDER BY id LIMIT ?",
            (*[pattern for _ in fields], limit - len(hits)),
        )
        for row in rows:
            hits.append({"entity": entity.name, **row})
    return {"query": text, "hits": hits}


_BOOK_ROWS: tuple[tuple[Any, ...], ...] = (
    ("pipeline", pipeline, "catalog"),
    ("quote-conversion", quote_conversion, "store"),
    ("capacity", capacity_book, "store"),
    ("performance", performance_book, "store"),
    ("faults", fault_book),
    ("warranties", warranty_book),
    ("stock", stock_book, "store"),
    ("invoices", invoice_book),
    ("diary", diary),
    ("ageing", ageing_book),
    ("export", export_book, "export"),
    ("maintenance", maintenance_book),
    ("assets", asset_book, "store"),
    ("contracts", contract_book),
    ("procurement", procurement_book),
    ("safety", safety_book),
    ("crews", crew_book),
    ("projects", project_book),
    ("billing", billing_book),
    ("metering", metering_book),
    ("quotes", quote_book),
    ("maintenance-due", maintenance_due_book),
    ("fault-age", fault_age_book),
    ("suppliers", supplier_book),
    ("contract-expiry", contract_expiry_book),
    ("training", training_book),
    ("incidents", incident_book),
    ("alerts", alert_book),
    ("documents", document_book),
    ("tasks", task_book),
    ("permits", permit_book),
    ("customers", customer_book),
    ("staff", staff_book),
    ("catalog", catalog_book),
    ("surveys", survey_book),
    ("grid", grid_book),
    ("returns", rma_book),
    ("rma-logistics", rma_logistics_book),
    ("claim-decisions", claim_decision_book),
    ("dispatch", dispatch_book),
    ("portal", portal_book),
    ("fieldops", fieldops_book),
    ("dataops", dataops_book),
    ("crm-pipeline", pipeline_book),
    ("lead-funnel", lead_funnel_book),
    ("campaigns", campaign_book),
    ("sales-activities", activity_book),
    ("components", component_book),
    ("asset-transfers", transfer_book),
    ("retirements", retirement_book),
    ("valuations", valuation_book),
    ("tariffs", tariff_book),
    ("optimisation", optimisation_book),
    ("commitments", commitment_book),
    ("communities", community_book),
    ("allocations", allocation_book),
    ("charging", charging_book),
    ("roaming", roaming_book),
    ("land", land_book),
    ("easements", easement_book),
    ("bonds", bond_book),
    ("insurance", insurance_book),
    ("claims", claims_book),
    ("firmware", firmware_book),
    ("security", security_book),
    ("workforce", workforce_book),
    ("fleet", fleet_book),
    ("calibration", calibration_book),
    ("quality", quality_book),
    ("environment", environment_book),
    ("eol", eol_book),
    ("audit", audit_book),
    ("drone", drone_book),
    ("obsolescence", obsolescence_book),
    ("access", access_book),
    ("water", water_book),
    ("flexibility", flexibility_book),
    ("repowering", repowering_book),
    ("protection", protection_book),
    ("gridcode", gridcode_book),
    ("roofing", roofing_book),
    ("fire", fire_book),
    ("trading", trading_book),
    ("carbon", carbon_book),
    ("care", care_book),
    ("fleetops", fleetops_book),
    ("warehouse", warehouse_book),
    ("design", design_book),
    ("storm", storm_book),
    ("academy", academy_book),
    ("legal", legal_book),
    ("treasury", treasury_book),
    ("logistics", logistics_book),
    ("telemetryops", telemetryops_book),
    ("engagement", engagement_book),
    ("mounting", mounting_book),
    ("inverterops", inverterops_book),
    ("ecology", ecology_book),
    ("billingops", billingops_book),
    ("landops", landops_book),
    ("gridops", gridops_book),
    ("panelops", panelops_book),
    ("safetyops", safetyops_book),
    ("commercialops", commercialops_book),
    ("batteryops", batteryops_book),
    ("evops", evops_book),
    ("waterops", waterops_book),
    ("assetops", assetops_book),
    ("thermalops", thermalops_book),
    ("trackerops", trackerops_book),
    ("cableops", cableops_book),
    ("earthingops", earthingops_book),
    ("lightningops", lightningops_book),
    ("floodops", floodops_book),
    ("seismicops", seismicops_book),
    ("windops", windops_book),
    ("hailops", hailops_book),
    ("cleaningops", cleaningops_book),
    ("vegetationops", vegetationops_book),
    ("imageryops", imageryops_book),
    ("scadaops", scadaops_book),
    ("settlementops", settlementops_book),
    ("exportops", exportops_book),
    ("capacityops", capacityops_book),
    ("reserveops", reserveops_book),
    ("ancillaryops", ancillaryops_book),
    ("offsetops", offsetops_book),
    ("recyclingops", recyclingops_book),
    ("decommissioningops", decommissioningops_book),
    ("retrofitops", retrofitops_book),
    ("microgridops", microgridops_book),
    ("snowops", snowops_book),
    ("corrosionops", corrosionops_book),
    ("pestops", pestops_book),
    ("harmonicsops", harmonicsops_book),
    ("insulationops", insulationops_book),
    ("connectorops", connectorops_book),
    ("switchgearops", switchgearops_book),
    ("transformerops", transformerops_book),
    ("relayops", relayops_book),
    ("commsops", commsops_book),
    ("sensorops", sensorops_book),
    ("ivcurveops", ivcurveops_book),
    ("degradationops", degradationops_book),
    ("securityops", securityops_book),
    ("fencingops", fencingops_book),
    ("erosionops", erosionops_book),
    ("ventilationops", ventilationops_book),
    ("generatorops", generatorops_book),
    ("lockoutops", lockoutops_book),
    ("snaggingops", snaggingops_book),
    ("privacyops", privacyops_book),
    ("customsops", customsops_book),
    ("stocktakeops", stocktakeops_book),
    ("liaisonops", liaisonops_book),
    ("wasteops", wasteops_book),
    ("competencyops", competencyops_book),
    ("archiveops", archiveops_book),
    ("leaseops", leaseops_book),
    ("drainageops", drainageops_book),
    ("accessops", accessops_book),
    ("heritageops", heritageops_book),
    ("noiseops", noiseops_book),
    ("glareops", glareops_book),
)


def _book_runner(row: tuple[Any, ...]) -> Any:
    kind = row[2] if len(row) > 2 else "as_of"
    func = row[1]
    if kind == "store":
        return lambda store, catalog, as_of, config: func(store)
    if kind == "catalog":
        return lambda store, catalog, as_of, config: func(store, catalog)
    if kind == "export":
        return lambda store, catalog, as_of, config: func(store, config.export_price_cents_per_kwh)
    return lambda store, catalog, as_of, config: func(store, as_of)


_BOOKS: dict[str, Any] = {row[0]: _book_runner(row) for row in _BOOK_ROWS}

REPORTS = tuple(_BOOKS)


def run_report(
    store: store.Store,
    catalog: engine.Catalog,
    name: str,
    as_of: str,
    config: DomainConfig = DEFAULT_CONFIG,
) -> Book:
    book = _BOOKS.get(name)
    if book is None:
        raise errors.InputError("unknown_report", f"unknown report: {name}")
    return book(store, catalog, as_of, config)  # type: ignore[no-any-return]
