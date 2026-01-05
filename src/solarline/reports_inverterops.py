"""Inverter operations book: Derating, fans, capacitor banks and firmware configuration
keep inverters converting at rating."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def inverterops_book(store: store.Store, as_of: str) -> Book:
    """Inverter operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "derating_lost_kwh derating_event sum:lost_kwh closed",
        "fans_replaced fan_replacement count verified",
        "capacitor_banks_accepted capacitor_bank count accepted",
        "firmware_configs_verified firmware_config count verified",
    )
