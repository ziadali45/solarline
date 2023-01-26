"""Catalog assembly: every area registers its entities here."""

from __future__ import annotations

from solarline import catalog_people
from solarline.engine import Catalog


def build_catalog() -> Catalog:
    catalog = Catalog()
    catalog_people.register(catalog)
    return catalog
