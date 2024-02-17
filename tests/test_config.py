"""Injected domain configuration: defaults, environment, refusals."""

import pytest

from solarline import reports, services
from solarline.config import DEFAULT_CONFIG, DomainConfig
from solarline.engine import Engine
from solarline.errors import InputError, RefusalError
from solarline.store import Store
from tests.conftest import make_inverter, make_meter_reading, make_panel, make_string_layout


def test_defaults_preserve_shipped_figures() -> None:
    assert DEFAULT_CONFIG.cold_voc_bp_per_degree_c == 27
    assert DEFAULT_CONFIG.cold_voc_reference_degree_c == 20
    assert DEFAULT_CONFIG.dc_ac_ratio_limit_bp == 15_000
    assert DEFAULT_CONFIG.export_price_cents_per_kwh == 8


def test_from_mapping_overrides_and_defaults() -> None:
    config = DomainConfig.from_mapping({"SOLARLINE_EXPORT_PRICE_CENTS_PER_KWH": "12"})
    assert config.export_price_cents_per_kwh == 12
    assert config.cold_voc_bp_per_degree_c == 27
    blank = DomainConfig.from_mapping({"SOLARLINE_EXPORT_PRICE_CENTS_PER_KWH": "  "})
    assert blank.export_price_cents_per_kwh == 8


def test_from_mapping_refuses_malformed_value() -> None:
    with pytest.raises(InputError) as caught:
        DomainConfig.from_mapping({"SOLARLINE_DC_AC_RATIO_LIMIT_BP": "lots"})
    assert caught.value.exit_code == 2


def test_config_refuses_out_of_band_values() -> None:
    with pytest.raises(InputError):
        DomainConfig(export_price_cents_per_kwh=-1)
    with pytest.raises(InputError):
        DomainConfig(dc_ac_ratio_limit_bp=0)
    with pytest.raises(InputError):
        DomainConfig(cold_voc_reference_degree_c=100)


def test_export_book_uses_injected_price(seeded_engine: Engine, store: Store) -> None:
    make_meter_reading(seeded_engine, "mr1", channel="export", energy_wh="2000")
    default_book = reports.run_report(store, seeded_engine.catalog, "export", "2027-12-31")
    assert default_book["total_revenue_cents"] == 16
    priced = reports.run_report(
        store,
        seeded_engine.catalog,
        "export",
        "2027-12-31",
        DomainConfig(export_price_cents_per_kwh=25),
    )
    assert priced["export_price_cents_per_kwh"] == 25
    assert priced["total_revenue_cents"] == 50


def test_string_check_uses_injected_ratio_limit(seeded_engine: Engine) -> None:
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    make_string_layout(seeded_engine, "sl1")
    strict = Engine(
        seeded_engine.store,
        seeded_engine.catalog,
        DomainConfig(dc_ac_ratio_limit_bp=1),
    )
    with pytest.raises(RefusalError) as caught:
        services.check_string_layout(strict, "sl1", "boss")
    assert caught.value.code == "dc_ac_ratio_excessive"
    assert caught.value.exit_code == 1
