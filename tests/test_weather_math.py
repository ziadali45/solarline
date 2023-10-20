"""Exact-value and refusal tests for weather adjustment arithmetic."""

from solarline.weather_math import (
    altitude_irradiance_gain_bp,
    cell_temperature_c,
    clear_sky_index_bp,
    humidity_loss_bp,
    plane_of_array_factor_bp,
    rainfall_cleaning_recovery_bp,
    seasonal_yield_index_bp,
    snow_loss_bp,
    soiling_rain_net_factor_bp,
    temperature_derate_bp,
    temperature_factor_bp,
    weather_adjusted_output_w,
    wind_cooling_factor_bp,
)
from tests.conftest import refuses


def test_tilted_plane_can_beat_the_horizontal_reading() -> None:
    assert plane_of_array_factor_bp(1_100, 1_000) == 11_000
    assert plane_of_array_factor_bp(900, 1_000) == 9_000
    assert plane_of_array_factor_bp(1_000, 1_000) == 10_000


def test_plane_factor_is_unknown_without_measured_sun() -> None:
    assert plane_of_array_factor_bp(0, 0) is None
    assert clear_sky_index_bp(0, 0) is None


def test_clear_sky_index_shares_measured_against_possible_sun() -> None:
    assert clear_sky_index_bp(800, 1_000) == 8_000
    assert clear_sky_index_bp(1_000, 1_000) == 10_000
    assert clear_sky_index_bp(0, 1_000) == 0
    assert clear_sky_index_bp(1_100, 1_000) == 11_000


def test_cell_temperature_rises_from_the_noct_reference() -> None:
    assert cell_temperature_c(30, 800, 45) == 55
    assert cell_temperature_c(20, 800, 45) == 45
    assert cell_temperature_c(20, 0, 45) == 20
    assert cell_temperature_c(-10, 400, 45) == 2


def test_heat_derate_counts_only_above_the_rating_point() -> None:
    assert temperature_derate_bp(65, 40) == 1_600
    assert temperature_derate_bp(25, 40) == 0
    assert temperature_derate_bp(20, 40) == 0
    assert temperature_derate_bp(120, 500) == 10_000


def test_temperature_factor_credits_cold_bright_days() -> None:
    assert temperature_factor_bp(25, 40) == 10_000
    assert temperature_factor_bp(5, 40) == 10_800
    assert temperature_factor_bp(65, 40) == 8_400
    assert temperature_factor_bp(120, 500) == 0


def test_wind_cooling_saturates_in_strong_wind() -> None:
    assert wind_cooling_factor_bp(0) == 0
    assert wind_cooling_factor_bp(50) == 500
    assert wind_cooling_factor_bp(150) == 1_500
    assert wind_cooling_factor_bp(300) == 1_500


def test_snow_loss_sheds_as_tilt_increases() -> None:
    assert snow_loss_bp(40, 0) == 10_000
    assert snow_loss_bp(20, 30) == 3_333
    assert snow_loss_bp(40, 45) == 5_000
    assert snow_loss_bp(40, 90) == 0
    assert snow_loss_bp(0, 0) == 0
    assert snow_loss_bp(80, 0) == 10_000


def test_rain_washes_soiling_away_up_to_a_soaking_fall() -> None:
    assert rainfall_cleaning_recovery_bp(0, 600) == 0
    assert rainfall_cleaning_recovery_bp(5, 600) == 300
    assert rainfall_cleaning_recovery_bp(10, 600) == 600
    assert rainfall_cleaning_recovery_bp(20, 600) == 600


def test_humidity_loss_starts_above_the_humid_threshold() -> None:
    assert humidity_loss_bp(5_000) == 0
    assert humidity_loss_bp(6_000) == 0
    assert humidity_loss_bp(8_000) == 200
    assert humidity_loss_bp(10_000) == 400


def test_altitude_gain_grows_then_caps() -> None:
    assert altitude_irradiance_gain_bp(0) == 0
    assert altitude_irradiance_gain_bp(1_000) == 800
    assert altitude_irradiance_gain_bp(2_500) == 2_000
    assert altitude_irradiance_gain_bp(6_000) == 3_000


def test_seasonal_index_measures_against_the_average_month() -> None:
    assert seasonal_yield_index_bp(10_000, 120_000) == 10_000
    assert seasonal_yield_index_bp(15_000, 120_000) == 15_000
    assert seasonal_yield_index_bp(5_000, 120_000) == 5_000
    assert seasonal_yield_index_bp(0, 120_000) == 0


def test_seasonal_index_is_unknown_without_a_yearly_total() -> None:
    assert seasonal_yield_index_bp(0, 0) is None


def test_soiling_and_rain_net_to_a_single_factor() -> None:
    assert soiling_rain_net_factor_bp(600, 0) == 9_400
    assert soiling_rain_net_factor_bp(600, 5) == 9_700
    assert soiling_rain_net_factor_bp(600, 10) == 10_000
    assert soiling_rain_net_factor_bp(0, 10) == 10_000


def test_weather_adjusted_output_applies_sun_heat_and_dirt() -> None:
    assert weather_adjusted_output_w(10_000, 1_000, 0, 0) == 10_000
    assert weather_adjusted_output_w(10_000, 800, 1_000, 500) == 6_840
    assert weather_adjusted_output_w(10_000, 0, 0, 0) == 0
    assert weather_adjusted_output_w(10_000, 800, 10_000, 0) == 0


def test_out_of_band_weather_readings_are_refused() -> None:
    refuses(lambda: plane_of_array_factor_bp(2_001, 1_000))
    refuses(lambda: cell_temperature_c(61, 800, 45))
    refuses(lambda: cell_temperature_c(30, 800, 29))
    refuses(lambda: temperature_derate_bp(65, 501))
    refuses(lambda: wind_cooling_factor_bp(601))
    refuses(lambda: snow_loss_bp(20, 91))
    refuses(lambda: altitude_irradiance_gain_bp(6_001))
    refuses(lambda: humidity_loss_bp(10_001))


def test_impossible_weather_inputs_are_refused() -> None:
    refuses(lambda: plane_of_array_factor_bp(500, 0))
    refuses(lambda: clear_sky_index_bp(500, 0))
    refuses(lambda: seasonal_yield_index_bp(10_000, 0))
    refuses(lambda: seasonal_yield_index_bp(130_000, 120_000))
    refuses(lambda: snow_loss_bp(-1, 30))
    refuses(lambda: rainfall_cleaning_recovery_bp(-1, 600))
    refuses(lambda: weather_adjusted_output_w(0, 800, 0, 0))
    refuses(lambda: weather_adjusted_output_w(10_000, 800, 10_001, 0))
