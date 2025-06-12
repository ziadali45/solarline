#!/usr/bin/env python3
"""Generate docs/command-reference.md from the entity catalog."""

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from solarline.catalog import build_catalog
from solarline.cli_services import SERVICE_CALLS
from solarline.reports import REPORTS


def render() -> str:
    lines = [
        "# Command reference",
        "",
        "Generated from the entity catalog by `tools/command_reference.py`.",
        "",
        "Global options: `--db PATH`, `--actor NAME`, `--json`.",
        "",
        "System commands: `init`, `health`, `healthcheck`, `metrics`, `audit`, `report <name>`,",
        "`search <text>`, `backup <path>`, `restore <path>`,",
        "`export <entity> <path>`, `import <entity> <path>`.",
        "",
        f"Reports: {', '.join(REPORTS)}.",
        "",
        "## Service commands",
        "",
        "Workflow commands beyond entity actions:",
        "",
    ]
    for command in sorted(SERVICE_CALLS):
        lines.append(f"- `{command}`")
    lines.append("")
    for entity in build_catalog().entities():
        lines.append(f"## {entity.name}")
        lines.append("")
        lines.append(f"States: {', '.join(entity.states)}.")
        lines.append("")
        lines.append("| Field | Kind | Required |")
        lines.append("|---|---|---|")
        for field in entity.fields:
            kind = field.kind
            if field.ref:
                kind = f"ref:{field.ref}"
            if field.choices:
                kind = "enum:" + "/".join(field.choices)
            lines.append(f"| {field.name} | {kind} | {'yes' if field.required else 'no'} |")
        lines.append("")
        lines.append(
            f"Actions: `create`, `list`, `show`, `update`, `transition`. "
            f"Create seat `{entity.create_permission}`, update seat "
            f"`{entity.update_permission}`, transition seat "
            f"`{entity.manage_permission}`."
        )
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    target = pathlib.Path(__file__).resolve().parent.parent / "docs" / "command-reference.md"
    target.write_text(render())
    print(f"wrote {target}")
