"""Every entity answers list/show through the CLI; bad ids refuse."""

import json
from collections.abc import Callable

import pytest

from solarline.catalog import build_catalog

RunCli = Callable[..., tuple[int, str, str]]
ENTITIES = [entity.name for entity in build_catalog().entities()]


def bootstrap(run_cli: RunCli) -> None:
    code, _, _ = run_cli(
        "staff",
        "create",
        "boss",
        "--full-name",
        "Boss",
        "--role",
        "admin",
        "--email",
        "boss@example.com",
    )
    assert code == 0


@pytest.mark.parametrize("entity", ENTITIES)
def test_entity_list_answers(run_cli: RunCli, entity: str) -> None:
    bootstrap(run_cli)
    code, out, _ = run_cli("--json", entity, "list")
    assert code == 0
    rows = json.loads(out)
    assert isinstance(rows, list)


@pytest.mark.parametrize("entity", ENTITIES)
def test_entity_show_unknown_refuses(run_cli: RunCli, entity: str) -> None:
    bootstrap(run_cli)
    code, _, err = run_cli(entity, "show", "no-such-id")
    assert code == 1
    assert "not_found" in err
