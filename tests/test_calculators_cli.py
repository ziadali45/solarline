"""Calculator registry reaches every arithmetic module via the CLI."""

import json

import pytest

from solarline import calculators, cli, errors


def test_registry_covers_round_six_modules() -> None:
    names = calculators.module_names()
    assert "perovskite_cell_math" in names
    assert "cable_thermal_rating_math" in names
    assert len(names) >= 100


def test_describe_lists_parameters() -> None:
    described = calculators.describe("perovskite_cell_math", "perovskite_cell_units_required")
    assert described["parameters"] == ["perov_target_watts", "perov_unit_watts"]


def test_run_evaluates_exact_integer_result() -> None:
    outcome = calculators.run(
        "perovskite_cell_math", "perovskite_cell_units_required", ["10000", "450"]
    )
    assert outcome["result"] == 23
    assert outcome["inputs"] == {"perov_target_watts": 10000, "perov_unit_watts": 450}


def test_run_keeps_unknown_share_as_none() -> None:
    outcome = calculators.run("albedo_gain_math", "albedo_gain_utilisation_bp", ["0", "0"])
    assert outcome["result"] is None


def test_run_refuses_unknown_module_and_function() -> None:
    with pytest.raises(errors.InputError):
        calculators.run("nope_math", "whatever", [])
    with pytest.raises(errors.InputError):
        calculators.run("perovskite_cell_math", "whatever", [])


def test_run_refuses_wrong_arity_and_fractional_input() -> None:
    with pytest.raises(errors.InputError):
        calculators.run("perovskite_cell_math", "perovskite_cell_units_required", ["1"])
    with pytest.raises(errors.InputError):
        calculators.run("perovskite_cell_math", "perovskite_cell_units_required", ["1.5", "450"])


def test_cli_calc_run_json(tmp_path, capsys) -> None:
    db = str(tmp_path / "calc.db")
    code = cli.main(
        [
            "--db",
            db,
            "--actor",
            "admin",
            "--json",
            "calc",
            "run",
            "arc_fault_math",
            "arc_fault_units_required",
            "9000",
            "450",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["result"] == 20


def test_cli_calc_list_text(tmp_path, capsys) -> None:
    db = str(tmp_path / "calc.db")
    code = cli.main(["--db", db, "--actor", "admin", "calc", "list"])
    assert code == 0
    assert "module=perovskite_cell_math" in capsys.readouterr().out
