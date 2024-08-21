"""Fleet routing, fuel and delivery arithmetic, in exact integers.

Distance is whole metres, fuel whole millilitres, payload whole
kilograms, emissions whole grams of CO2 and money integer cents;
rates per kilometre are stated per 1_000 metres so no fraction ever
appears.  Shares are basis points (bp, 10_000 bp is 100%).  A per-
delivery figure for a route that made no deliveries is ``None``
(unknown), and a load heavier than the vehicle that carried it is
refused as a contradiction, never trimmed to capacity.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "average_drop_weight_kg",
    "cost_per_delivery_cents",
    "deliveries_per_hour_milli",
    "distance_per_delivery_m",
    "emissions_grams",
    "emissions_per_drop_grams",
    "empty_running_share_bp",
    "fleet_availability_bp",
    "fuel_cost_cents",
    "fuel_used_ml",
    "load_factor_bp",
    "route_distance_m",
    "route_margin_bp",
    "vehicle_days_needed",
]


def route_distance_m(outbound_m: int, return_m: int, detour_m: int) -> int:
    """Whole route distance: out, back, and any detour driven."""
    validation.require_non_negative("outbound_m", outbound_m)
    validation.require_non_negative("return_m", return_m)
    validation.require_non_negative("detour_m", detour_m)
    return outbound_m + return_m + detour_m


def fuel_used_ml(distance_m: int, ml_per_km: int) -> int:
    """Fuel burned over a distance at a stated consumption rate.

    Consumption above two litres per kilometre is not a van, it is
    a data error, and the band says so.
    """
    validation.require_non_negative("distance_m", distance_m)
    validation.require_range("ml_per_km", ml_per_km, 1, 2_000)
    return distance_m * ml_per_km // 1_000


def fuel_cost_cents(fuel_ml: int, cents_per_litre: int) -> int:
    """Cost of a volume of fuel at a per-litre price, in cents."""
    validation.require_non_negative("fuel_ml", fuel_ml)
    validation.require_non_negative("cents_per_litre", cents_per_litre)
    return fuel_ml * cents_per_litre // 1_000


def cost_per_delivery_cents(route_cost_cents: int, deliveries: int) -> int | None:
    """Route cost spread over its drops; unknown if it made none."""
    validation.require_non_negative("route_cost_cents", route_cost_cents)
    validation.require_non_negative("deliveries", deliveries)
    if deliveries == 0:
        return None
    return route_cost_cents // deliveries


def load_factor_bp(loaded_kg: int, capacity_kg: int) -> int | None:
    """Payload as a share of rated capacity; overloading is refused."""
    return validation.ratio_bp("loaded_kg", loaded_kg, "capacity_kg", capacity_kg)


def emissions_grams(distance_m: int, grams_per_km: int) -> int:
    """CO2 over a distance at a stated per-kilometre emission rate."""
    validation.require_non_negative("distance_m", distance_m)
    validation.require_positive("grams_per_km", grams_per_km)
    return distance_m * grams_per_km // 1_000


def emissions_per_drop_grams(total_grams: int, drops: int) -> int | None:
    """Route emissions attributed to each drop that was made."""
    validation.require_non_negative("total_grams", total_grams)
    validation.require_non_negative("drops", drops)
    return None if drops == 0 else total_grams // drops


def empty_running_share_bp(empty_m: int, total_m: int) -> int | None:
    """Share of distance driven with nothing on board."""
    return validation.ratio_bp("empty_m", empty_m, "total_m", total_m)


def deliveries_per_hour_milli(deliveries: int, route_minutes: int) -> int | None:
    """Drop rate in thousandths of a delivery per route hour."""
    validation.require_non_negative("deliveries", deliveries)
    validation.require_non_negative("route_minutes", route_minutes)
    if route_minutes == 0:
        return None
    return deliveries * 60_000 // route_minutes


def average_drop_weight_kg(total_kg: int, drops: int) -> int | None:
    """Mean payload handed over at each stop on the route."""
    validation.require_non_negative("total_kg", total_kg)
    validation.require_non_negative("drops", drops)
    if drops == 0:
        return None
    return total_kg // drops


def vehicle_days_needed(deliveries: int, deliveries_per_vehicle_day: int) -> int:
    """Vehicle-days to cover the drops, rounded up, never short."""
    validation.require_non_negative("deliveries", deliveries)
    validation.require_positive("deliveries_per_vehicle_day", deliveries_per_vehicle_day)
    return validation.ceil_div(deliveries, deliveries_per_vehicle_day)


def distance_per_delivery_m(distance_m: int, deliveries: int) -> int | None:
    """Metres driven for each delivery the route completed."""
    validation.require_non_negative("distance_m", distance_m)
    validation.require_non_negative("deliveries", deliveries)
    return None if deliveries == 0 else distance_m // deliveries


def fleet_availability_bp(available_vehicles: int, total_vehicles: int) -> int | None:
    """Share of the fleet fit to go out rather than in the workshop."""
    return validation.ratio_bp(
        "available_vehicles", available_vehicles, "total_vehicles", total_vehicles
    )


def route_margin_bp(revenue_cents: int, route_cost_cents: int) -> int | None:
    """Signed margin on route cost; unknown when the route was free.

    A route that earned less than it cost reports a negative margin,
    truncated toward zero so the loss is not overstated either.
    """
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("route_cost_cents", route_cost_cents)
    if route_cost_cents == 0:
        return None
    gain = revenue_cents - route_cost_cents
    if gain >= 0:
        return gain * validation.FULL_BP // route_cost_cents
    return -((-gain) * validation.FULL_BP // route_cost_cents)
