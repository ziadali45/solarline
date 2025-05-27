"""CLI surface: every declared command parses and is documented."""

from solarline import cli, cli_services
from solarline.catalog import build_catalog


def _subcommands() -> set[str]:
    parser = cli.build_parser()
    for action in parser._actions:
        choices = getattr(action, "choices", None)
        if isinstance(choices, dict):
            return set(choices)
    return set()


def test_every_entity_has_cli_commands() -> None:
    commands = _subcommands()
    for entity in build_catalog().entities():
        assert entity.name in commands, entity.name


def test_every_service_call_has_parser() -> None:
    commands = _subcommands()
    for command in cli_services.SERVICE_CALLS:
        assert command in commands, command


def test_core_commands_present() -> None:
    commands = _subcommands()
    expected = {
        "init",
        "health",
        "report",
        "search",
        "backup",
        "restore",
        "export",
        "import",
        "check",
        "calc",
    }
    assert expected <= commands


def test_service_parser_specs_match_calls() -> None:
    assert set(cli_services._PARSER_SPECS) >= set(cli_services.SERVICE_CALLS)
