"""Oversized import files are refused before they are read."""

import pathlib

import pytest

from solarline import transfer
from solarline.engine import Engine
from solarline.errors import RefusalError


def test_import_too_large_refused(
    seeded_engine: Engine, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "big.json"
    source.write_text('{"records": []}' + " " * 64)
    monkeypatch.setattr(transfer, "IMPORT_CAP_BYTES", 16)
    with pytest.raises(RefusalError) as caught:
        transfer.read_import(seeded_engine, "customer", str(source), "boss")
    assert caught.value.code == "import_too_large"
