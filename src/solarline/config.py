"""Injected domain configuration: policy constants stated once.

Engineering and commercial policy figures that a contractor may
legitimately tune -- the cold-Voc temperature coefficient, the
reference temperature it is measured from, the DC/AC oversizing
bound and the default export price -- live here as a frozen value
object.  The CLI builds it from the environment; domain code
receives it injected and never reads the environment itself.
Defaults preserve the figures the models shipped with.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from solarline import validation
from solarline.errors import InputError


@dataclass(frozen=True)
class DomainConfig:
    """Tunable policy constants, validated at construction."""

    cold_voc_bp_per_degree_c: int = 27
    cold_voc_reference_degree_c: int = 20
    dc_ac_ratio_limit_bp: int = 15_000
    export_price_cents_per_kwh: int = 8

    def __post_init__(self) -> None:
        validation.require_range(
            "cold_voc_bp_per_degree_c", self.cold_voc_bp_per_degree_c, 0, 1_000
        )
        validation.require_range(
            "cold_voc_reference_degree_c", self.cold_voc_reference_degree_c, -40, 60
        )
        validation.require_range("dc_ac_ratio_limit_bp", self.dc_ac_ratio_limit_bp, 1, 100_000)
        validation.require_non_negative(
            "export_price_cents_per_kwh", self.export_price_cents_per_kwh
        )

    @classmethod
    def from_mapping(cls, env: Mapping[str, str]) -> DomainConfig:
        """Build from environment-style strings; absent means default.

        A present but malformed value is refused with the typed
        boundary error, never silently replaced by the default.
        """
        defaults = cls()
        values: dict[str, int] = {}
        for field_name, env_name in _ENV_NAMES.items():
            raw = env.get(env_name)
            if raw is None or raw.strip() == "":
                values[field_name] = int(getattr(defaults, field_name))
            else:
                values[field_name] = validation.parse_int(env_name, raw)
        try:
            return cls(**values)
        except InputError:
            raise
        except TypeError as error:  # pragma: no cover - field names are fixed above
            raise InputError("bad_value", str(error)) from None


_ENV_NAMES = {
    "cold_voc_bp_per_degree_c": "SOLARLINE_COLD_VOC_BP_PER_DEGREE_C",
    "cold_voc_reference_degree_c": "SOLARLINE_COLD_VOC_REFERENCE_DEGREE_C",
    "dc_ac_ratio_limit_bp": "SOLARLINE_DC_AC_RATIO_LIMIT_BP",
    "export_price_cents_per_kwh": "SOLARLINE_EXPORT_PRICE_CENTS_PER_KWH",
}

DEFAULT_CONFIG = DomainConfig()
