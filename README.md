# Solarline

Solarline is a command-line operations system for solar photovoltaic
installation and operations-and-maintenance (O&M) contractors. It keeps
the whole job in one auditable place: customers and sites, surveys and
yield estimates, equipment catalogues, quotes, permits and grid
connection, installation projects and crews, commissioning tests,
telemetry and metering, faults and preventive maintenance, warranties
and returns, spare parts, invoicing and milestones, compliance and
safety permits, documents and diary tasks. The commercial side is
covered too: a CRM pipeline from lead to won opportunity, an asset
registry for installed components, transfers, retirements and
valuations, and tariff optimisation with priced periods, modelled
savings runs and measured savings commitments.

## Why

Solar contractors juggle spreadsheets for pipeline, paper permits,
inverter portals for telemetry and accounting software for milestones.
Solarline replaces the operational spreadsheet layer with exact,
typed records: money is integer cents, rates are integer basis
points, power is integer watts and energy integer watt-hours. Nothing
is silently rounded, clamped or skipped; unusable input is refused
with a stable error code.

## Quick start

```bash
uv sync --group dev
uv run solarline --db solarline.db --actor boss init
uv run solarline --db solarline.db --actor boss staff create boss \
  --full-name "Boss" --role admin --email boss@example.com
uv run solarline --db solarline.db --actor boss customer create acme \
  --name Acme --kind commercial --email ops@acme.example \
  --credit-limit-cents 50000.00
uv run solarline --db solarline.db --actor boss --json customer list
```

## Operating model

Every record type is declared once (fields, lifecycle states,
transitions, seat permissions) and the store, engine and CLI are
generated from that declaration. Records move through explicit
states; illegal transitions are refused. Every mutation requires an
actor and lands in the audit trail in the same transaction.

While the staff registry is empty the tool runs in single-operator
mode. Registering the first staff member, who must be an admin, locks
the registry: seats (admin, operations, engineer, commercial,
finance, viewer) then gate creates, updates, transitions and reads.

## Exactness rules

- Money: integer cents; decimal input with fractional cents refused.
- Rates: integer basis points, 10000 bp = 100 percent.
- Power and energy: integer watts and watt-hours.
- Dates: ISO calendar dates, validated as real dates.
- Unknown values are reported as unknown, never as zero.

## Command shape

```bash
solarline [--db PATH] [--actor NAME] [--json] <entity> <action> ...
solarline [--db PATH] [--actor NAME] [--json] init|health|metrics|audit
```

Each entity supports `create`, `list`, `show`, `update` and
`transition`. Exit codes: 0 answered, 1 negative or partial answer,
2 unusable input or environment.

## Reports

Reporting books aggregate the operational records: pipeline by state,
quote conversion, project progress, performance ratio, fault ageing,
warranty exposure, stock levels, invoice ageing and diary due items.
See `docs/guide.md` for worked examples; every command in the guide
is executed by the test suite against a fresh database.

## Configuration

| Variable | Purpose |
|---|---|
| `SOLARLINE_DB` | Default database path |
| `SOLARLINE_ACTOR` | Default actor name |
| `SOLARLINE_SENTRY_DSN` | Optional Sentry error tracking DSN |
| `SOLARLINE_VAULT_ADDR` | Optional HashiCorp Vault address for secrets |
| `SOLARLINE_VAULT_TOKEN` | Vault token when Vault resolution is used |
| `SOLARLINE_VAULT_SECRET_PATH` | Vault KV path holding the DSN |
| `SOLARLINE_COLD_VOC_BP_PER_DEGREE_C` | Cold-Voc temperature coefficient, bp per degree C (default 27) |
| `SOLARLINE_COLD_VOC_REFERENCE_DEGREE_C` | Cold-Voc reference temperature, degrees C (default 20) |
| `SOLARLINE_DC_AC_RATIO_LIMIT_BP` | DC/AC oversizing bound for string checks, bp (default 15000) |
| `SOLARLINE_EXPORT_PRICE_CENTS_PER_KWH` | Default export price for the export book, cents/kWh (default 8) |

Secrets come from the environment only; see `docs/security.md`.

## Health and metrics

`solarline health` (alias `healthcheck`, the container probe) reports
version and schema state as JSON with `--json`. `solarline metrics`
emits operational gauges (schema version, record counts, open fault
tickets, unpaid invoices, metered generation) in Prometheus text
exposition format, or JSON with `--json`; it requires a read seat
once the staff registry is locked. Logs are structured JSON via
structlog; Sentry is opt-in through the DSN above.

## Docker

```bash
docker build -t solarline .
docker run --rm -v solarline-data:/data solarline \
  --db /data/solarline.db health
```

`docker-compose.yml` provides the same service with a named volume.

## Deployment

The database is a single SQLite file created owner-only (0600).
Back it up with the built-in backup command, which requires the
staff-manage seat once the registry is locked. Upgrades apply
append-only migrations atomically on startup; take a backup first,
then run `solarline init` and check `solarline health`. Rollback is
restoring the pre-upgrade backup; migrations are never edited after
shipping. Environment variables are listed under Configuration and
in `.env.example`.

## Development

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests tools
uv run mypy
```

See `CONTRIBUTING.md` for conventions and `docs/architecture.md` for
the layering rules.

## Domain coverage

Customers and sites; roof/ground surveys with shading and yield
estimates; panel, inverter and battery catalogue; quotes priced
from catalogue equipment; permits and grid connection; installation
projects, crews and assignments; commissioning tests and
inspections; telemetry imports and meter readings with performance
ratio; fault tickets, preventive maintenance plans and visits;
warranties and RMA; spare parts and stock movements; milestones,
invoices and payments; export/feed-in metering; compliance and
safety permits; documents, diary and tasks; reporting books,
reconciliation checks, diagnostics, import/export, backup/restore
and a full audit trail. Community energy schemes allocate
generation to members in basis points and bill each member for
their share in watt-hours at the period price; EV charging
points price sessions from energy plus idle time under tariffs
that supersede by name, with roaming partners tracked alongside.
Staff seats segregate operations,
engineering, commercial and finance work once the registry locks.
