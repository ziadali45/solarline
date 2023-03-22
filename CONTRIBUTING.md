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
