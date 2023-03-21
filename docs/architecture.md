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
