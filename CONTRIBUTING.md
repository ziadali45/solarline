# Contributing

## Setup

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests tools
uv run ruff format --check src tests tools
uv run mypy
python3 tools/duplication.py
```

## Conventions

- English only in code, comments, docs and commit messages.
- Money is integer cents, rates integer basis points, power integer
  watts, energy integer watt-hours. Refuse fractional cents and
  out-of-range values; never clamp, zero or silently skip.
- Typed errors carry stable codes. Exit 0 answered, 1 negative or
  partial, 2 unusable input or environment.
- One home per piece of knowledge: declare entities as data, put
  arithmetic in the math modules, aggregates in reports, formatting
  in the CLI.
- Modules stay at or below 500 lines; split at real seams.
- Tests assert outcomes (values, states, exit codes), not shapes.
  Update registries in the same change as new entities.
- Duplication ceilings ratchet down only. Measure before committing.
- Never commit internal notes, credentials, `.env` files, logs,
  caches or build artifacts. A guard test pins the tracked tree.
- Commits are small, logical and green, with conventional prefixes.

## Layering

Declarations state entities, fields, lifecycles and seats. The store
owns SQLite: bound parameters, `json_each` IN-lists, closed-shape
identifiers, one transaction boundary per multi-row write. Domain
services authorize, re-read inside the lock, and write through the
engine so audit and invariants apply. The CLI is thin: parse, call,
format. Renderers never decide.

## Exactness

Money integer cents, rates basis points, power integer watts,
energy integer watt-hours. Fractional cents refused. Unknown ratios
are `None`, never zero. No silent clamp, default, truncation or
skip: partial answers exit 1 naming failures, unusable input 2.

## Tests

Outcome tests through the real entry point: text, JSON and exit
code. Failure injection at transaction boundaries. Seeded property
tests for parsers and arithmetic. The guide's commands execute
against a fresh database. Guards pin hygiene, import direction,
documented flags and environment variables, migration contiguity,
and SQL discipline. Coverage floor sits at the measured level and
rises as tests land; it is never lowered to pass.

## Duplication and deletions

`tools/duplication.py` measures exact duplicate lines (raw and
filtered) and repeated six-line blocks. Ceilings ratchet down only.
Refactoring deletes the old code in the same commit that replaces
it; conversion work interleaves with new scope while the gate is
red, and red is reported red.

## Commits

Small logical green commits at genuine seams, conventional
prefixes, feature branch per round merged `--no-ff`, semver tags
at real milestones. Migrations are append-only literal DDL; never
edit a shipped migration.
