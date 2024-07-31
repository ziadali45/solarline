# Architecture

Solarline is layered so each kind of knowledge has one home:

1. **Declarations** (`declarations.py`, `catalog_*.py`) state record
   shape: fields, kinds, lifecycle states and transitions, seat
   permissions, readonly fields and summary fields. Areas declare an
   `ENTITIES` tuple; `catalog.py` assembles them.
2. **Store** (`store.py`) owns SQLite: bound parameters only,
   identifiers through closed allowlists, IN-lists through one JSON
   parameter, one `BEGIN IMMEDIATE` transaction boundary with nested
   calls joining the outer transaction, savepoints for import rows.
3. **Engine** (`engine.py`) is the generic record path: boundary
   parsing, seat authorisation, reference and uniqueness checks
   re-read inside the write transaction, lifecycle enforcement and
   audit in the same transaction.
4. **Domain arithmetic** (`yield_math.py`, `electrical_math.py`,
   `battery_math.py`, `finance_math.py`) is pure functions over exact
   integers with typed refusals.
5. **Reports** (`reports.py`) are set-based aggregates; derivations
   live here, never in renderers.
6. **CLI** (`cli.py`) is generated from the catalog and only parses,
   calls and formats. Exit codes: 0 answered, 1 negative or partial,
   2 unusable input or environment.

## Invariants

- Money is integer cents, rates integer basis points, power integer
  watts, energy integer watt-hours. Fractional cents are refused.
- Nothing is silently clamped, zeroed, corrected or skipped. Unknown
  ratios are `None`, not zero.
- Every mutation requires an actor and is audited atomically.
- Migrations are append-only literal DDL, split by era, applied in
  one transaction with contiguous version checks.
- The database and backups are created owner-only (0600).
- Domain code never reads the environment; configuration is injected
  by the CLI.

## Adding an area

Declare entities in a new `catalog_<area>.py`, add it to `AREAS` in
`catalog.py`, append a migration with literal DDL, and add outcome
tests through the engine and CLI. Registries (guide, guards, report
sources) are updated in the same change.

## Services

Cross-record operations live in services, never in the CLI. Each
service authorizes its seat, opens one transaction, re-reads inside
the lock, and writes through the engine so audit and invariants
apply uniformly:

- `accept_quote_to_project` accepts a sent quote and opens the
  installation project atomically; a draft quote is refused.
- `generate_milestones` requires shares summing to exactly 10000 bp;
  the final milestone absorbs truncation so amounts sum to budget.
- `schedule_maintenance_visits` books visits from the plan interval
  and advances the plan's next due date in the same transaction.
- `raise_fault_from_alert` escalates a monitoring alert into a
  fault ticket linked both ways and acknowledges the alert.
- `check_string_layout` verifies cold open-circuit voltage against
  the inverter maximum and the DC/AC oversizing bound (15000 bp);
  refusal carries the figures.
- `invoice_milestone` and `record_payment` settle milestones and
  invoices; part-paid and paid states derive from cleared payments.
- `assess_performance` compares generation with the issued yield
  estimate and raises an underperformance alert below threshold;
  without an estimate the ratio is unknown, never zero.
- `overdue_invoices` and `expire_warranties` are audited sweeps.
- `build_quote` prices a system from catalogue equipment: lines,
  capacity and totals derive from catalogue unit prices.
- `import_telemetry_csv` lands daily generation rows, reporting
  malformed rows by line and code instead of skipping them.
- CRM services qualify and convert leads (creating or linking the
  prospect customer), complete sales activities, win opportunities
  and record campaign spend against budget.
- Asset services complete origin-checked transfers, retire assets
  out of the live register, issue superseding valuations and
  replace degraded or failed components.
- Tariff services activate plans with priced periods (superseding
  the customer's previous active plan), issue optimisation runs
  that beat their baseline, and judge savings commitments against
  measured figures.
- Sweeps nurture stale leads, escalate overdue activities, expire
  lapsed tariff plans and flag components past expected life; each
  is idempotent on re-run.
- Community services admit members against the 10000 bp whole,
  allocate a period into member bills in one transaction, settle
  only when every bill is paid, and refuse payment before issue.
- Charging services complete sessions only against an active
  point and tariff, price energy and idle time separately, refuse
  to fault a busy point, and supersede tariffs by name.
- Round-five sweeps move member bills overdue, expire lapsed
  charging tariffs and flag stale open sessions; the diary
  surfaces member bills, charging tariffs and draft allocation
  periods alongside the operational deadlines.
- Terminal records refuse updates; derived totals are read-only;
  import run ids come from a monotonic sequence, never a count.

## Diagnostics and reconciliation

`diagnose` bundles SQLite integrity, schema status, backlog counts
and per-entity record totals for support calls. `check` runs
declared reconciliation queries (quote lines vs subtotal, paid
invoices vs cleared payments, milestone shares, stock balance,
expired-but-active warranties and permits, project progress,
telemetry accepted within received) and exits 1 naming offenders.

## Exactness

Money is integer cents, rates basis points, power integer watts,
energy integer watt-hours. Fractional cents are refused at the
boundary. Unknown ratios are `None`, never zero. Nothing is
silently clamped, defaulted, truncated or skipped: partial answers
exit 1 with the failures named, unusable input exits 2.
