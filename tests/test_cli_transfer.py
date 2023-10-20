"""Export/import/backup/restore commands through the CLI."""

import json
import pathlib

from tests.conftest import RunCli, bootstrap_cli


def test_export_import_round_trip(run_cli: RunCli, tmp_path: pathlib.Path) -> None:
    bootstrap_cli(run_cli)
    path = tmp_path / "customers.json"
    code, out, _ = run_cli("--json", "export", "customer", str(path))
    assert code == 0
    assert json.loads(out)["count"] == 1
    payload = json.loads(path.read_text())
    payload["records"][0]["id"] = "globex"
    payload["records"][0]["email"] = "ops@globex.example"
    path.write_text(json.dumps(payload))
    code, out, _ = run_cli("--json", "import", "customer", str(path))
    assert code == 0
    assert json.loads(out)["imported"] == ["globex"]


def test_import_partial_exit_1(run_cli: RunCli, tmp_path: pathlib.Path) -> None:
    bootstrap_cli(run_cli)
    path = tmp_path / "bad.json"
    path.write_text(
        json.dumps(
            {
                "records": [
                    {
                        "id": "bad",
                        "name": "Bad",
                        "kind": "bogus",
                        "email": "b@example.com",
                        "credit_limit_cents": 0,
                    },
                ]
            }
        )
    )
    code, out, _ = run_cli("--json", "import", "customer", str(path))
    assert code == 1
    assert json.loads(out)["failures"]


def test_backup_restore_commands(run_cli: RunCli, tmp_path: pathlib.Path) -> None:
    bootstrap_cli(run_cli)
    path = tmp_path / "snap.db"
    code, out, _ = run_cli("--json", "backup", str(path))
    assert code == 0
    assert json.loads(out)["bytes"] > 0
    code, out, _ = run_cli("--json", "restore", str(path))
    assert code == 0
    assert json.loads(out)["restored_from"] == str(path)
