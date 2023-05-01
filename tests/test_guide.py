"""Execute every bash block in docs/guide.md against a fresh database."""

import pathlib
import re
import shlex

from solarline.cli import main

ROOT = pathlib.Path(__file__).resolve().parent.parent


def guide_commands(db: str) -> list[list[str]]:
    text = (ROOT / "docs" / "guide.md").read_text()
    blocks = re.findall(r"```bash\n(.*?)```", text, flags=re.S)
    commands: list[list[str]] = []
    for block in blocks:
        for line in block.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            argv = shlex.split(line.replace("$DB", db).replace("$BACKUP", db + ".backup"))
            assert argv[0] == "solarline", line
            commands.append(argv[1:])
    return commands


def test_guide_commands_all_succeed(tmp_path: pathlib.Path) -> None:
    db = str(tmp_path / "guide.db")
    commands = guide_commands(db)
    assert len(commands) >= 35
    for argv in commands:
        assert main(argv) == 0, argv
