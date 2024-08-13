"""Round-five sweeps answer through the CLI with counts."""

from tests.conftest import RunCli, seed_cli


def _community(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    commands = [
        (
            "energy_community",
            "create",
            "comm1",
            "--name",
            "Riverside",
            "--region",
            "south",
            "--legal-form",
            "cooperative",
            "--capacity-w",
            "250000",
            "--share-price-cents",
            "250.00",
            "--founded-on",
            "2026-06-01",
        ),
        (
            "community_member",
            "create",
            "member1",
            "--community-id",
            "comm1",
            "--customer-id",
            "acme",
            "--shares",
            "10",
            "--allocation-bp",
            "400",
            "--joined-on",
            "2026-07-01",
        ),
        ("admit-member", "member1"),
        ("activate-community", "comm1"),
        (
            "allocation_period",
            "create",
            "alloc1",
            "--community-id",
            "comm1",
            "--period-start",
            "2027-03-01",
            "--period-end",
            "2027-03-31",
            "--generated-wh",
            "18000000",
            "--allocated-wh",
            "17100000",
            "--price-cents-per-kwh",
            "0.14",
        ),
        (
            "allocate-period",
            "alloc1",
            "--issued-on",
            "2027-04-05",
            "--due-on",
            "2027-04-19",
        ),
    ]
    for argv in commands:
        code, out, err = run_cli(*argv)
        assert code == 0, (argv, out, err)


def test_overdue_sweep_cli(run_cli: RunCli) -> None:
    _community(run_cli)
    code, out, _ = run_cli("overdue-member-bills", "--as-of", "2027-04-20")
    assert code == 0
    assert "1" in out
    code, out, _ = run_cli("overdue-member-bills", "--as-of", "2027-04-20")
    assert code == 0
    assert "0" in out
    code, out, _ = run_cli("report", "allocations", "--as-of", "2027-04-20")
    assert code == 0
    assert "alloc1-member1" in out


def test_charging_sweeps_cli(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = run_cli(
        "site",
        "create",
        "site1",
        "--customer-id",
        "acme",
        "--address",
        "1 Solar Way",
        "--latitude-microdeg",
        "30044000",
        "--longitude-microdeg",
        "31235700",
        "--mounting",
        "roof",
        "--usable-area-m2",
        "400",
        "--grid-region",
        "north",
    )
    assert code == 0, err
    code, out, err = run_cli(
        "charge_point",
        "create",
        "cp1",
        "--site-id",
        "site1",
        "--code",
        "CP-01",
        "--rated-w",
        "22000",
        "--connector",
        "type2",
        "--installed-on",
        "2027-01-15",
    )
    assert code == 0, err
    code, _, err = run_cli(
        "charging_session",
        "create",
        "sess1",
        "--charge-point-id",
        "cp1",
        "--customer-id",
        "acme",
        "--started-on",
        "2027-03-10",
        "--energy-wh",
        "38500",
        "--idle-minutes",
        "12",
        "--amount-cents",
        "0",
    )
    assert code == 0, err
    code, out, _ = run_cli("flag-stale-sessions", "--as-of", "2027-03-12")
    assert code == 0
    assert "1" in out
    code, out, _ = run_cli("expire-charging-tariffs", "--as-of", "2028-01-01")
    assert code == 0
    assert "0" in out
