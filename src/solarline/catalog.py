"""Catalog assembly: every area declares ENTITIES, registered here."""

from __future__ import annotations

from solarline import (
    catalog_access,
    catalog_asset_registry,
    catalog_assets,
    catalog_audit,
    catalog_billing,
    catalog_charging,
    catalog_commissioning,
    catalog_community,
    catalog_contracts,
    catalog_crm,
    catalog_cyber,
    catalog_dataops,
    catalog_dispatch,
    catalog_drone,
    catalog_environment,
    catalog_eol,
    catalog_equipment,
    catalog_fieldops,
    catalog_fire,
    catalog_flexibility,
    catalog_gridcode,
    catalog_insurance,
    catalog_land,
    catalog_maintenance,
    catalog_metering,
    catalog_obsolescence,
    catalog_ops,
    catalog_people,
    catalog_permits,
    catalog_portal,
    catalog_procurement,
    catalog_projects,
    catalog_protection,
    catalog_quality,
    catalog_quotes,
    catalog_repowering,
    catalog_returns,
    catalog_roofing,
    catalog_safety,
    catalog_stock,
    catalog_survey,
    catalog_tariff,
    catalog_warranty,
    catalog_water,
    catalog_workforce,
    engine,
    invariants,
    invariants_round4,
    invariants_round5,
    invariants_round7,
    invariants_round8,
)

AREAS = (
    catalog_assets,
    catalog_people,
    catalog_survey,
    catalog_equipment,
    catalog_quotes,
    catalog_permits,
    catalog_procurement,
    catalog_projects,
    catalog_commissioning,
    catalog_contracts,
    catalog_dispatch,
    catalog_metering,
    catalog_maintenance,
    catalog_warranty,
    catalog_returns,
    catalog_safety,
    catalog_stock,
    catalog_billing,
    catalog_ops,
    catalog_dataops,
    catalog_fieldops,
    catalog_portal,
    catalog_crm,
    catalog_asset_registry,
    catalog_tariff,
    catalog_community,
    catalog_charging,
    catalog_land,
    catalog_insurance,
    catalog_cyber,
    catalog_workforce,
    catalog_quality,
    catalog_environment,
    catalog_eol,
    catalog_audit,
    catalog_drone,
    catalog_obsolescence,
    catalog_access,
    catalog_water,
    catalog_flexibility,
    catalog_repowering,
    catalog_protection,
    catalog_gridcode,
    catalog_roofing,
    catalog_fire,
)


def build_catalog() -> engine.Catalog:
    catalog = engine.Catalog()
    for area in AREAS:
        for entity in area.ENTITIES:
            catalog.register(entity)
    catalog_people.register_hooks(catalog)
    invariants.register(catalog)
    invariants_round4.register(catalog)
    invariants_round5.register(catalog)
    invariants_round7.register(catalog)
    invariants_round8.register(catalog)
    return catalog
