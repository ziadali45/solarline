# Changelog

## Unreleased

## 0.3.0

- Returns logistics with claim assessments, battery dispatch
  schedules and events, customer portal access and scoped exports,
  field operations (cleaning visits, vegetation surveys) and data
  operations (import lineage runs, quarantined rows).
- JSON Schema data contracts validate import rows before any write;
  rejected rows are quarantined with their error code.
- Secret resolution from the environment or HashiCorp Vault with a
  typed refusal instead of a silent fallback.
- Reporting books for returns, dispatch, portal, field operations
  and data operations; reconciliation checks expanded to 32.
- Conversion round: report and service-command registries, seed
  payload registry with generated makers, qualified validation
  guards; duplication blocks 130 to 21, filtered 23.42% to 16.86%.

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
