"""Sweep commands through the CLI entry point."""

import json
import pathlib

from solarline.cli import main
from tests.conftest import bootstrap_cli


def test_sweep_commands_run(tmp_path: pathlib.Path, capsys) -> None:  # type: ignore[no-untyped-def]
    db = bootstrap_cli(tmp_path)
    for command in (
        "escalate-overdue-activities",
        "expire-tariff-plans",
        "flag-components-past-life",
    ):
        assert main(["--db", db, "--actor", "boss", command, "--as-of", "2027-06-01"]) == 0
    assert (
        main(
            [
                "--db",
                db,
                "--actor",
                "boss",
                "nurture-stale-leads",
                "--as-of",
                "2027-06-01",
                "--stale-days",
                "14",
            ]
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "nurtured=0" in out


def test_sweep_bad_date_refused(tmp_path: pathlib.Path, capsys) -> None:  # type: ignore[no-untyped-def]
    db = bootstrap_cli(tmp_path)
    code = main(["--db", db, "--actor", "boss", "expire-tariff-plans", "--as-of", "soon"])
    assert code == 2
    assert json.loads(capsys.readouterr().err.splitlines()[-1])["status"] == "error"
