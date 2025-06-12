"""Round-eight uniqueness invariants, re-read in the write lock."""

from __future__ import annotations

from solarline import engine

_UNIQUE: tuple[tuple[str, tuple[str, ...], tuple[str, ...] | None, str, str], ...] = (
    (
        "frequency_response_test",
        ("site_id", "tested_on"),
        ("planned", "performed", "accepted"),
        "duplicate_frequency_response_test",
        "frequency response test already recorded as {id}",
    ),
    (
        "voltage_dip_test",
        ("site_id", "tested_on"),
        ("planned", "performed", "accepted"),
        "duplicate_voltage_dip_test",
        "voltage dip test already recorded as {id}",
    ),
    (
        "power_quality_measurement",
        ("site_id", "measured_on"),
        ("taken", "analysed"),
        "duplicate_power_quality_measurement",
        "power quality measurement already recorded as {id}",
    ),
    (
        "harmonic_assessment",
        ("site_id", "assessed_on"),
        ("draft", "issued"),
        "duplicate_harmonic_assessment",
        "harmonic assessment already recorded as {id}",
    ),
)


def register(catalog: engine.Catalog) -> None:
    """Register round-eight uniqueness invariants."""
    for entity_name, fields, clash_states, code, message in _UNIQUE:
        catalog.unique_on_create(entity_name, fields, clash_states, code, message)
