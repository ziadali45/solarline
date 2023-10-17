# Changelog

## Unreleased

## 0.2.0

- Service contracts with SLA credits, performance guarantees and
  renewals; suppliers, purchase orders and goods receipts; incident
  reports, training records, toolbox talks and PPE items.
- Workflow commands: accept-renewal, apply-sla-credit, receive-goods,
  close-incident and expire-training.
- Prometheus metrics command alongside health and diagnostics.
- Reporting books for crews, projects, billing, metering, quotes,
  maintenance due, fault age, suppliers, contract expiry, training,
  incidents, alerts, documents, tasks, permits, customers, staff,
  equipment catalogue, surveys, grid connections and returns.
- Reconciliation checks expanded to 21; cross-record invariants for
  contract, training, renewal, purchase and line-total consistency.
- Arithmetic modules for availability, forecasting, protection,
  soiling, geometry, thermal, tariff, dispatch, cable, inverter,
  structural, investment, monitoring, commissioning, procurement,
  safety, grid, shading, degradation and weather calculations.
- Import and telemetry failures are per-row typed refusals; empty
  telemetry imports refuse instead of fabricating a period.

## 0.1.0

- Initial operations CLI: staff seats with bootstrap lock, customers
  and sites, surveys and yield estimates, equipment catalogue, quotes,
  permits and grid connection, projects and crews, commissioning and
  inspections, telemetry and metering, faults and maintenance,
  warranties and returns, spare parts, milestones and invoicing,
  documents, tasks and safety permits.
- Reporting books, diary, literal search, JSON import/export and
  seated backup/restore.
- Quote builder pricing from catalogue equipment, string-layout
  verification, telemetry CSV import with per-row failures,
  performance assessment with underperformance alerts, overdue and
  expiry sweeps, reconciliation checks and a diagnostics bundle.
- Exact arithmetic: integer cents, basis points, watts and watt-hours.
