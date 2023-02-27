"""Catalog assembly: every area registers its entities here."""

from __future__ import annotations

from solarline import (
    catalog_billing,
    catalog_commissioning,
    catalog_equipment,
    catalog_maintenance,
    catalog_metering,
    catalog_ops,
    catalog_people,
    catalog_permits,
    catalog_projects,
    catalog_quotes,
    catalog_stock,
    catalog_survey,
    catalog_warranty,
)
from solarline.engine import Catalog


def build_catalog() -> Catalog:
    catalog = Catalog()
    catalog_people.register(catalog)
    catalog_survey.register(catalog)
    catalog_equipment.register(catalog)
    catalog_quotes.register(catalog)
    catalog_permits.register(catalog)
    catalog_projects.register(catalog)
    catalog_commissioning.register(catalog)
    catalog_metering.register(catalog)
    catalog_maintenance.register(catalog)
    catalog_warranty.register(catalog)
    catalog_stock.register(catalog)
    catalog_billing.register(catalog)
    catalog_ops.register(catalog)
    return catalog
