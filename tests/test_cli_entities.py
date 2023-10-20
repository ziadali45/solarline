"""Every entity answers list/show through the CLI; bad ids refuse."""

import json

import pytest

from solarline.catalog import build_catalog
from tests.conftest import RunCli, cli_staff

ENTITIES = [entity.name for entity in build_catalog().entities()]


@pytest.mark.parametrize("entity", ENTITIES)
def test_entity_list_answers(run_cli: RunCli, entity: str) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    code, out, _ = run_cli("--json", entity, "list")
    assert code == 0
    rows = json.loads(out)
    assert isinstance(rows, list)


@pytest.mark.parametrize("entity", ENTITIES)
def test_entity_show_unknown_refuses(run_cli: RunCli, entity: str) -> None:
    cli_staff(run_cli, "boss", "Boss", "admin")
    code, _, err = run_cli(entity, "show", "no-such-id")
    assert code == 1
    assert "not_found" in err
