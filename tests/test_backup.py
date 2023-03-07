"""Backup/restore authorisation and round trip."""

import os
import stat
from collections.abc import Callable
from pathlib import Path

from tests.conftest import as_json

RunCli = Callable[..., tuple[int, str, str]]


def seed(run_cli: RunCli) -> None:
    run_cli("init")
    run_cli(
        "staff",
        "create",
        "boss",
        "--full-name",
        "Boss",
        "--role",
        "admin",
        "--email",
        "boss@example.com",
    )
    run_cli(
        "staff",
        "create",
        "vic",
        "--full-name",
        "Vic",
        "--role",
        "viewer",
        "--email",
        "vic@example.com",
    )
    run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        "a@acme.example",
        "--credit-limit-cents",
        "0",
    )


def test_backup_restore_round_trip(run_cli: RunCli, tmp_path: Path) -> None:
    seed(run_cli)
    dest = str(tmp_path / "backup.db")
    code, out, _ = run_cli("--json", "backup", dest)
    assert code == 0
    payload = as_json(out)
    assert isinstance(payload, dict) and int(payload["bytes"]) > 0
    assert stat.S_IMODE(os.stat(dest).st_mode) == 0o600
    run_cli("customer", "transition", "acme", "--to", "active")
    code, _, _ = run_cli("restore", dest)
    assert code == 0
    code, out, _ = run_cli("--json", "customer", "show", "acme")
    row = as_json(out)
    assert isinstance(row, dict)
    assert row["state"] == "prospect"


def test_viewer_cannot_backup_or_restore(run_cli: RunCli, tmp_path: Path) -> None:
    seed(run_cli)
    dest = str(tmp_path / "backup.db")
    assert run_cli("backup", dest)[0] == 0
    code, _, err = run_cli("backup", str(tmp_path / "v.db"), actor="vic")
    assert code == 1
    assert "permission_denied" in err
    code, _, err = run_cli("restore", dest, actor="vic")
    assert code == 1
    assert "permission_denied" in err
    code, _, _ = run_cli("restore", dest, actor="stranger")
    assert code == 1


def test_restore_missing_or_corrupt_refused(run_cli: RunCli, tmp_path: Path) -> None:
    seed(run_cli)
    code, _, _ = run_cli("restore", str(tmp_path / "nope.db"))
    assert code == 2
    corrupt = tmp_path / "corrupt.db"
    corrupt.write_bytes(b"not a database at all")
    code, _, err = run_cli("restore", str(corrupt))
    assert code == 1
    assert "backup_failed" in err
