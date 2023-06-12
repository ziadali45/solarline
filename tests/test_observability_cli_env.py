"""Observability configure-once and CLI environment defaults."""

import json
import os
from collections.abc import Callable

import pytest

from solarline import observability
from solarline.cli import main

RunCli = Callable[..., tuple[int, str, str]]


def test_configure_idempotent() -> None:
    observability.configure()
    observability.configure()
    assert observability.log is not None


def test_env_db_and_actor_defaults(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    db = str(tmp_path) + "/env.db"  # type: ignore[operator]
    monkeypatch.setenv("SOLARLINE_DB", db)
    monkeypatch.setenv("SOLARLINE_ACTOR", "boss")
    code = main(
        [
            "staff",
            "create",
            "boss",
            "--full-name",
            "Boss",
            "--role",
            "admin",
            "--email",
            "boss@example.com",
        ]
    )
    assert code == 0
    capsys.readouterr()
    code = main(["--json", "health"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "ok"
    assert os.path.exists(db)
