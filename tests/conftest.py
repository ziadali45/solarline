"""Shared fixtures: fresh migrated store, engine and CLI runner."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from solarline import schema
from solarline.catalog import build_catalog
from solarline.cli import main
from solarline.engine import Engine
from solarline.store import Store


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[Store]:
    instance = Store(tmp_path / "test.db")
    schema.migrate(instance)
    yield instance
    instance.close()


@pytest.fixture()
def engine(store: Store) -> Engine:
    return Engine(store, build_catalog())


@pytest.fixture()
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "cli.db")


@pytest.fixture()
def run_cli(db_path: str, capsys: pytest.CaptureFixture[str]) -> Callable[..., tuple[int, str, str]]:
    def run(*argv: str, actor: str | None = "boss") -> tuple[int, str, str]:
        args = ["--db", db_path]
        if actor is not None:
            args += ["--actor", actor]
        code = main([*args, *argv])
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return run


def make_admin(engine: Engine, actor: str = "boss") -> None:
    engine.create(
        "staff",
        actor,
        {"full_name": "Boss", "role": "admin", "email": f"{actor}@example.com"},
        actor,
    )


def make_customer(engine: Engine, customer_id: str = "acme", actor: str = "boss") -> None:
    engine.create(
        "customer",
        customer_id,
        {
            "name": "Acme",
            "kind": "commercial",
            "email": f"{customer_id}@example.com",
            "credit_limit_cents": "50000.00",
        },
        actor,
    )


def make_site(engine: Engine, site_id: str = "site1", actor: str = "boss") -> None:
    engine.create(
        "site",
        site_id,
        {
            "customer_id": "acme",
            "address": "1 Solar Way",
            "latitude_microdeg": "30044000",
            "longitude_microdeg": "31235700",
            "mounting": "roof",
            "usable_area_m2": "400",
            "grid_region": "north",
        },
        actor,
    )


def as_json(text: str) -> object:
    return json.loads(text)


def make_survey(engine: Engine, survey_id: str = "sv1", actor: str = "boss") -> None:
    engine.create(
        "survey",
        survey_id,
        {
            "site_id": "site1",
            "surveyor_id": actor,
            "surveyed_on": "2026-12-20",
            "roof_pitch_deg": "30",
            "azimuth_deg": "180",
            "shading_loss_bp": "1000",
            "structure": "sound",
        },
        actor,
    )
