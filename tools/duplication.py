#!/usr/bin/env python3
"""Duplication gate: exact duplicate lines, raw and filtered.

Filtered lines drop blanks, comments and pure punctuation so the
figure tracks substantive repetition. Ceilings ratchet down only;
raising one to pass is a review failure, not a fix.
"""

from __future__ import annotations

import collections
import pathlib
import re
import sys

CEILING_FILTERED_PCT = 17.95
CEILING_BLOCKS = 12
BLOCK = 6
ROOTS = ("src", "tests", "tools")
_PUNCT = re.compile(r"^[\s\(\)\[\]\{\},:;]+$")


def substantive(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return False
    if stripped.startswith(("import ", "from ")):
        return False
    if set(stripped) <= {'"', "'"}:
        return False
    return not _PUNCT.match(stripped)


def collect() -> tuple[list[str], list[str]]:
    raw: list[str] = []
    filtered: list[str] = []
    for root in ROOTS:
        for path in sorted(pathlib.Path(root).rglob("*.py")):
            for line in path.read_text().splitlines():
                raw.append(line.strip())
                if substantive(line):
                    filtered.append(line.strip())
    return raw, filtered


def extra(lines: list[str]) -> int:
    counts = collections.Counter(lines)
    return sum(n - 1 for n in counts.values() if n > 1)


def repeated_blocks(lines: list[str]) -> int:
    counts: collections.Counter[tuple[str, ...]] = collections.Counter()
    for index in range(len(lines) - BLOCK + 1):
        counts[tuple(lines[index : index + BLOCK])] += 1
    return sum(1 for n in counts.values() if n > 1)


def main() -> int:
    raw, filtered = collect()
    raw_extra = extra([line for line in raw if line])
    filtered_extra = extra(filtered)
    pct = filtered_extra * 100 / len(filtered) if filtered else 0.0
    blocks = repeated_blocks(filtered)
    print(
        f"duplication filtered {pct:.2f}% extra {filtered_extra} "
        f"of {len(filtered)} blocks {blocks} raw_extra {raw_extra} "
        f"ceilings {CEILING_FILTERED_PCT}%/{CEILING_BLOCKS}"
    )
    if pct > CEILING_FILTERED_PCT or blocks > CEILING_BLOCKS:
        print("duplication gate RED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
