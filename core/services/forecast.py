from __future__ import annotations

from datetime import datetime

from ..models import Current, DailyPoint, HourlyPoint, Location, WeatherBundle
from .api_client import HttpJsonClient
from .cache import TTLCache

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

CURRENT_VARS = (
    "temperature_2m,apparent_temperature,is_day,precipitation,weather_code,"
    "cloud_cover,pressure_msl,surface_pressure,wind_speed_10m,wind_direction_10m,"
    "relative_humidity_2m,uv_index,visibility"
)
HOURLY_VARS = (
    "temperature_2m,precipitation,precipitation_probability,weather_code,"
    "is_day,wind_speed_10m,relative_humidity_2m"
)
DAILY_VARS = (
    "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,"
    "precipitation_sum,precipitation_probability_max,uv_index_max,wind_speed_10m_max"
)


class ForecastService:
    """Current + hourly + daily forecast from the Open-Meteo API."""

    def __init__(self, client: HttpJsonClient | None = None, cache: TTLCache | None = None) -> None:
        self._client = client or HttpJsonClient()
        self._cache = cache

    def _params(
        self,
        loc: Location,
        temperature_unit: str,
        wind_speed_unit: str,
        precipitation_unit: str,
    ) -> dict:
        return {
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "timezone": loc.timezone or "auto",
            "current": CURRENT_VARS,
            "hourly": HOURLY_VARS,
            "daily": DAILY_VARS,
            "forecast_days": "7",
            "temperature_unit": temperature_unit,
            "wind_speed_unit": wind_speed_unit,
            "precipitation_unit": precipitation_unit,
        }

    async def get(
        self,
        loc: Location,
        temperature_unit: str = "celsius",
        wind_speed_unit: str = "kmh",
        precipitation_unit: str = "mm",
    ) -> WeatherBundle:
        params = self._params(loc, temperature_unit, wind_speed_unit, precipitation_unit)
        cache_key = self._client.cache_key(FORECAST_URL, params)
        data = await self._client.get(
            FORECAST_URL, params=params, cache=self._cache, cache_key=cache_key
        )
        return self._parse(data, loc)

    async def current_summary(
        self,
        loc: Location,
        temperature_unit: str = "celsius",
        wind_speed_unit: str = "kmh",
        precipitation_unit: str = "mm",
    ) -> dict:
        params = {
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "timezone": loc.timezone or "auto",
            "current": "temperature_2m,apparent_temperature,weather_code,is_day",
            "temperature_unit": temperature_unit,
            "wind_speed_unit": wind_speed_unit,
            "precipitation_unit": precipitation_unit,
        }
        cache_key = f"summary|{loc.key}|{temperature_unit}"
        data = await self._client.get(
            FORECAST_URL, params=params, cache=self._cache, cache_key=cache_key
        )
        current = data.get("current") or {}
        return {
            "temperature": current.get("temperature_2m"),
            "weather_code": int(current.get("weather_code", 0)),
            "is_day": int(current.get("is_day", 1)),
        }

    def _parse(self, data: dict, loc: Location) -> WeatherBundle:
        current = data.get("current") or {}
        hourly = data.get("hourly") or {}
        daily = data.get("daily") or {}

        hourly_times = hourly.get("time") or []
        daily_times = daily.get("time") or []

        sunrise = (daily.get("sunrise") or [None])[0] if daily.get("sunrise") else None
        sunset = (daily.get("sunset") or [None])[0] if daily.get("sunset") else None

        current_model = Current(
            time=current.get("time", ""),
            temperature=current.get("temperature_2m", 0.0),
            apparent_temperature=current.get("apparent_temperature", 0.0),
            weather_code=int(current.get("weather_code", 0)),
            is_day=int(current.get("is_day", 1)),
            wind_speed=current.get("wind_speed_10m", 0.0),
            wind_direction=current.get("wind_direction_10m", 0.0),
            relative_humidity=int(current.get("relative_humidity_2m", 0)),
            pressure_msl=current.get("pressure_msl", 0.0),
            surface_pressure=current.get("surface_pressure", 0.0),
            precipitation=current.get("precipitation", 0.0),
            cloud_cover=int(current.get("cloud_cover", 0)),
            uv_index=current.get("uv_index", 0.0),
            visibility=current.get("visibility"),
            sunrise=sunrise,
            sunset=sunset,
        )

        hourly_points = [
            HourlyPoint(
                time=hourly_times[i],
                temperature=hourly["temperature_2m"][i],
                weather_code=int(hourly["weather_code"][i]),
                precipitation_probability=hourly.get("precipitation_probability", [None] * len(hourly_times))[i],
                precipitation=hourly["precipitation"][i],
                is_day=int(hourly["is_day"][i]),
                wind_speed=hourly["wind_speed_10m"][i],
                relative_humidity=int(hourly["relative_humidity_2m"][i]),
            )
            for i in range(len(hourly_times))
        ]

        daily_points = []
        for i in range(min(len(daily_times), 7)):
            daily_points.append(
                DailyPoint(
                    date=daily_times[i],
                    weather_code=int(daily["weather_code"][i]),
                    temperature_max=daily["temperature_2m_max"][i],
                    temperature_min=daily["temperature_2m_min"][i],
                    precipitation_sum=daily.get("precipitation_sum", [0.0] * len(daily_times))[i],
                    precipitation_probability_max=(
                        daily.get("precipitation_probability_max") or [None] * len(daily_times)
                    )[i],
                    sunrise=(daily.get("sunrise") or [None] * len(daily_times))[i],
                    sunset=(daily.get("sunset") or [None] * len(daily_times))[i],
                    uv_index_max=(daily.get("uv_index_max") or [None] * len(daily_times))[i],
                    wind_speed_max=(daily.get("wind_speed_10m_max") or [None] * len(daily_times))[i],
                )
            )

        return WeatherBundle(
            location=loc,
            current=current_model,
            hourly=hourly_points,
            daily=daily_points,
            timezone=data.get("timezone", loc.timezone),
            generated_at=datetime.now(),
        )
