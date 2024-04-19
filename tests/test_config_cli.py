"""Domain configuration reaches the CLI from the environment."""

import json

import pytest

from tests.conftest import RunCli, bootstrap_cli


def test_export_price_env_override(run_cli: RunCli, monkeypatch: pytest.MonkeyPatch) -> None:
    bootstrap_cli(run_cli)
    monkeypatch.setenv("SOLARLINE_EXPORT_PRICE_CENTS_PER_KWH", "25")
    code, out, err = run_cli("--json", "report", "export", "--as-of", "2027-12-31")
    assert code == 0, err
    assert json.loads(out)["export_price_cents_per_kwh"] == 25


def test_malformed_config_env_refused(run_cli: RunCli, monkeypatch: pytest.MonkeyPatch) -> None:
    bootstrap_cli(run_cli)
    monkeypatch.setenv("SOLARLINE_DC_AC_RATIO_LIMIT_BP", "lots")
    code, _, err = run_cli("report", "export", "--as-of", "2027-12-31")
    assert code == 2
    assert "bad_value" in err or "SOLARLINE_DC_AC_RATIO_LIMIT_BP" in err
