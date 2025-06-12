"""Access commands through the real CLI entry point."""

import json

from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def test_access_cli_delivery_flow(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "traffic_management_plan", "tmp1")
    assert code == 0, err
    code, _, err = run_cli("traffic_management_plan", "transition", "tmp1", "--to", "approved")
    assert code == 0, err
    code, out, err = run_cli(
        "--json",
        "book-delivery",
        "del1",
        "--site-id",
        "site1",
        "--supplier",
        "PanelWorks",
        "--booked-on",
        "2027-09-10",
        "--vehicle-kg",
        "32000",
        "--load-ref",
        "MOD-114",
    )
    assert code == 0, err
    assert json.loads(out)["state"] == "booked"
    code, out, err = run_cli("--json", "report", "access", "--as-of", "2027-09-01")
    assert code == 0, err
    assert json.loads(out)["traffic_plans_approved"] == 1


def test_access_cli_over_mass_refused(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "traffic_management_plan", "tmp1")
    assert code == 0, err
    code, _, err = run_cli("traffic_management_plan", "transition", "tmp1", "--to", "approved")
    assert code == 0, err
    code, _, err = run_cli(
        "book-delivery",
        "del1",
        "--site-id",
        "site1",
        "--supplier",
        "HeavyHaul",
        "--booked-on",
        "2027-09-10",
        "--vehicle-kg",
        "52000",
        "--load-ref",
        "TX-9",
    )
    assert code == 1
    assert "vehicle_over_plan_mass" in err
