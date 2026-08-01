from datetime import datetime

from core.models import (
    AirQuality,
    Current,
    DailyPoint,
    HourlyPoint,
    Location,
    WeatherBundle,
)


def test_location_display_and_key():
    loc = Location(
        name="Accra",
        admin1="Greater Accra",
        country="Ghana",
        latitude=5.6037,
        longitude=-0.1870,
    )
    assert loc.display == "Accra, Greater Accra"
    assert loc.region == "Greater Accra, Ghana"
    assert loc.key == (5.6037, -0.187)


def test_location_display_dedupes_admin():
    loc = Location(name="Lagos", admin1="Lagos", latitude=6.5, longitude=3.4)
    assert loc.display == "Lagos"


def test_air_quality_bands():
    assert AirQuality(us_aqi=35).band == "Good"
    assert AirQuality(us_aqi=80).band == "Moderate"
    assert AirQuality(us_aqi=120).band == "Unhealthy (sensitive)"
    assert AirQuality(us_aqi=220).band == "Very unhealthy"
    assert AirQuality(us_aqi=350).band == "Hazardous"
    assert AirQuality().band == "Unknown"


def test_bundle_roundtrip():
    loc = Location(name="Test", latitude=1.0, longitude=2.0)
    cur = Current(
        time="2026-07-31T12:00",
        temperature=25.0,
        apparent_temperature=26.5,
        weather_code=0,
        is_day=1,
        wind_speed=10.0,
        wind_direction=90.0,
        relative_humidity=60,
        pressure_msl=1013.0,
        surface_pressure=1000.0,
        precipitation=0.0,
        cloud_cover=5,
        uv_index=6.0,
    )
    hourly = [
        HourlyPoint(
            time="2026-07-31T12:00",
            temperature=25.0,
            weather_code=0,
            precipitation_probability=0.0,
            precipitation=0.0,
            is_day=1,
            wind_speed=10.0,
            relative_humidity=60,
        )
    ]
    daily = [
        DailyPoint(
            date="2026-07-31",
            weather_code=0,
            temperature_max=30.0,
            temperature_min=22.0,
            precipitation_sum=0.0,
            sunrise="2026-07-31T06:00",
            sunset="2026-07-31T18:00",
        )
    ]
    bundle = WeatherBundle(
        location=loc,
        current=cur,
        hourly=hourly,
        daily=daily,
        generated_at=datetime.now(),
    )
    assert bundle.current.temperature == 25.0
    assert bundle.daily[0].temperature_max == 30.0
    assert bundle.hourly[0].weather_code == 0
