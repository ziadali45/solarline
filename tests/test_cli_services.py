"""Service commands through the CLI: build-quote, sweeps, telemetry."""

import json
import pathlib
from collections.abc import Callable

RunCli = Callable[..., tuple[int, str, str]]


def bootstrap(run_cli: RunCli) -> None:
    commands = [
        (
            "staff",
            "create",
            "boss",
            "--full-name",
            "Boss",
            "--role",
            "admin",
            "--email",
            "boss@example.com",
        ),
        (
            "customer",
            "create",
            "acme",
            "--name",
            "Acme",
            "--kind",
            "commercial",
            "--email",
            "ops@acme.example",
            "--credit-limit-cents",
            "50000.00",
        ),
        (
            "site",
            "create",
            "site1",
            "--customer-id",
            "acme",
            "--address",
            "1 Solar Way",
            "--mounting",
            "roof",
            "--usable-area-m2",
            "400",
            "--grid-region",
            "north",
            "--latitude-microdeg",
            "30044000",
            "--longitude-microdeg",
            "31235700",
        ),
        (
            "panel_model",
            "create",
            "p550",
            "--manufacturer",
            "Helios",
            "--model-code",
            "H-550",
            "--watt-peak",
            "550",
            "--area-cm2",
            "22700",
            "--efficiency-bp",
            "2130",
            "--voc-mv",
            "49800",
            "--isc-ma",
            "13900",
            "--unit-price-cents",
            "120.00",
            "--warranty-years",
            "25",
        ),
        (
            "inverter_model",
            "create",
            "inv10",
            "--manufacturer",
            "VoltEdge",
            "--model-code",
            "VE-10K",
            "--rated-w",
            "10000",
            "--max-dc-v",
            "1000",
            "--mppt-count",
            "2",
            "--peak-efficiency-bp",
            "9760",
            "--phase",
            "three",
            "--unit-price-cents",
            "1800.00",
            "--warranty-years",
            "10",
        ),
    ]
    for argv in commands:
        code, _, err = run_cli(*argv)
        assert code == 0, (argv, err)


def test_build_quote_command(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli(
        "--json",
        "build-quote",
        "q1",
        "--customer-id",
        "acme",
        "--site-id",
        "site1",
        "--panel-model-id",
        "p550",
        "--panel-count",
        "19",
        "--inverter-model-id",
        "inv10",
        "--labour-cents",
        "592000",
        "--valid-until",
        "2027-01-31",
    )
    assert code == 0
    payload = json.loads(out)
    assert payload["capacity_w"] == 10450
    assert payload["subtotal_cents"] == 1000000


def test_sweep_commands(run_cli: RunCli) -> None:
    bootstrap(run_cli)
    for argv in (
        ("overdue-invoices", "--as-of", "2027-02-01"),
        ("expire", "--as-of", "2027-02-01"),
        ("assess-performance", "site1", "--as-of", "2027-02-01"),
    ):
        code, out, _ = run_cli("--json", *argv)
        assert code == 0, argv
        json.loads(out)


def test_import_telemetry_command(run_cli: RunCli, tmp_path: pathlib.Path) -> None:
    bootstrap(run_cli)
    csv_path = tmp_path / "meter.csv"
    csv_path.write_text("date,energy_wh\n2027-03-01,42000\n2027-03-02,bad\n")
    code, out, _ = run_cli("--json", "import-telemetry", "site1", "ti1", str(csv_path))
    assert code == 1
    payload = json.loads(out)
    assert payload["accepted"] == 1
    assert len(payload["failures"]) == 1
