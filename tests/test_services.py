from core.models import Location
from core.services.air_quality import AirQualityService
from core.services.forecast import ForecastService

LOC = Location(
    name="Accra",
    latitude=5.6037,
    longitude=-0.1870,
    timezone="Africa/Accra",
)

SAMPLE = {
    "latitude": 5.6,
    "longitude": -0.18,
    "timezone": "Africa/Accra",
    "current": {
        "time": "2026-07-31T15:00",
        "temperature_2m": 29.1,
        "apparent_temperature": 32.5,
        "is_day": 1,
        "precipitation": 0.0,
        "weather_code": 2,
        "cloud_cover": 45,
        "pressure_msl": 1012.3,
        "surface_pressure": 1011.0,
        "wind_speed_10m": 12.4,
        "wind_direction_10m": 200.0,
        "relative_humidity_2m": 74,
        "uv_index": 6.5,
        "visibility": 18000.0,
    },
    "hourly": {
        "time": ["2026-07-31T15:00", "2026-07-31T16:00"],
        "temperature_2m": [29.1, 29.0],
        "precipitation": [0.0, 0.2],
        "precipitation_probability": [5, 30],
        "weather_code": [2, 61],
        "is_day": [1, 1],
        "wind_speed_10m": [12.4, 13.0],
        "relative_humidity_2m": [74, 76],
    },
    "daily": {
        "time": ["2026-07-31", "2026-08-01"],
        "weather_code": [2, 61],
        "temperature_2m_max": [31.0, 29.5],
        "temperature_2m_min": [24.0, 23.0],
        "sunrise": ["2026-07-31T05:54", "2026-08-01T05:54"],
        "sunset": ["2026-07-31T18:13", "2026-08-01T18:13"],
        "precipitation_sum": [0.0, 3.2],
        "precipitation_probability_max": [10, 80],
        "uv_index_max": [7, 5],
        "wind_speed_10m_max": [20.0, 18.0],
    },
}

SAMPLE_AIR = {
    "current": {
        "us_aqi": 42,
        "pm2_5": 9.0,
        "pm10": 15.0,
        "ozone": 55.0,
        "nitrogen_dioxide": 12.0,
        "sulphur_dioxide": 3.0,
    }
}


class FakeClient:
    def __init__(self, payload) -> None:
        self.payload = payload
        self.last_params = None

    async def get(self, url, params=None, cache=None, cache_key=None):
        self.last_params = params
        return self.payload

    @staticmethod
    def cache_key(url: str, params: dict | None) -> str:
        import json

        return f"{url}|{json.dumps(params or {}, sort_keys=True, default=str)}"


async def test_forecast_parses_bundle():
    client = FakeClient(SAMPLE)
    service = ForecastService(client=client)
    bundle = await service.get(LOC)
    assert bundle.current.temperature == 29.1
    assert bundle.current.sunrise == "2026-07-31T05:54"
    assert bundle.current.visibility == 18000.0
    assert len(bundle.hourly) == 2
    assert bundle.hourly[1].weather_code == 61
    assert len(bundle.daily) == 2
    assert bundle.daily[1].precipitation_sum == 3.2
    assert bundle.timezone == "Africa/Accra"


async def test_forecast_passes_unit_params():
    client = FakeClient(SAMPLE)
    service = ForecastService(client=client)
    await service.get(LOC, temperature_unit="fahrenheit", wind_speed_unit="mph")
    assert client.last_params["temperature_unit"] == "fahrenheit"
    assert client.last_params["wind_speed_unit"] == "mph"
    assert client.last_params["latitude"] == 5.6037


async def test_current_summary():
    client = FakeClient(SAMPLE)
    service = ForecastService(client=client)
    summary = await service.current_summary(LOC)
    assert summary["temperature"] == 29.1
    assert summary["weather_code"] == 2
    assert summary["is_day"] == 1


async def test_air_quality_parses():
    client = FakeClient(SAMPLE_AIR)
    service = AirQualityService(client=client)
    aq = await service.get(LOC)
    assert aq is not None
    assert aq.us_aqi == 42
    assert aq.band == "Good"
