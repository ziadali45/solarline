"""Every declared report dispatches; search is literal."""

import pytest

from solarline import reports
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.errors import InputError
from solarline.store import Store


@pytest.mark.parametrize("name", reports.REPORTS)
def test_every_report_runs(seeded_engine: Engine, store: Store, name: str) -> None:
    result = reports.run_report(store, build_catalog(), name, "2027-02-01")
    assert isinstance(result, dict)
    assert result


def test_unknown_report_refused(store: Store) -> None:
    with pytest.raises(InputError) as caught:
        reports.run_report(store, build_catalog(), "nope", "2027-02-01")
    assert caught.value.code == "unknown_report"


def test_search_literal_wildcards(seeded_engine: Engine, store: Store) -> None:
    catalog = build_catalog()
    hits = reports.search(store, catalog, "Acme")["hits"]
    assert any(hit["id"] == "acme" for hit in hits)
    # LIKE wildcards in caller text match literally, not as patterns.
    assert reports.search(store, catalog, "%")["hits"] == []
    assert reports.search(store, catalog, "_cme")["hits"] == []
    with pytest.raises(InputError):
        reports.search(store, catalog, "   ")
