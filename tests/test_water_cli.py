"""Water commands and drainage calculator through the CLI."""

import json

from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def test_water_cli_drainage_flow(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "drainage_plan", "drain1")
    assert code == 0, err
    code, out, err = run_cli("--json", "approve-drainage-plan", "drain1")
    assert code == 0, err
    assert json.loads(out)["state"] == "approved"
    code, out, err = run_cli("--json", "report", "water", "--as-of", "2027-11-01")
    assert code == 0, err
    assert json.loads(out)["drainage_cover"][0]["required_m3"] == 894


def test_drainage_calculator_reachable(run_cli: RunCli) -> None:
    code, out, err = run_cli(
        "--json",
        "calc",
        "run",
        "drainage_math",
        "required_attenuation_m3",
        "42000",
        "65",
        "85",
        "360",
    )
    assert code == 0, err
    assert json.loads(out)["result"] == 894
