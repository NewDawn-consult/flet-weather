from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class Location(BaseModel):
    name: str
    admin1: str | None = None
    country: str | None = None
    country_code: str | None = None
    latitude: float
    longitude: float
    timezone: str | None = None
    is_gps: bool = False

    @property
    def key(self) -> tuple[float, float]:
        return (round(self.latitude, 4), round(self.longitude, 4))

    @property
    def display(self) -> str:
        if self.admin1 and self.admin1.lower() != self.name.lower():
            return f"{self.name}, {self.admin1}"
        return self.name

    @property
    def region(self) -> str:
        parts = [p for p in (self.admin1, self.country) if p]
        return ", ".join(parts) or "Unknown region"


class Current(BaseModel):
    time: str = ""
    temperature: float = 0.0
    apparent_temperature: float = 0.0
    weather_code: int = 0
    is_day: int = 1
    wind_speed: float = 0.0
    wind_direction: float = 0.0
    relative_humidity: int = 0
    pressure_msl: float = 0.0
    surface_pressure: float = 0.0
    precipitation: float = 0.0
    cloud_cover: int = 0
    uv_index: float = 0.0
    visibility: float | None = None
    sunrise: str | None = None
    sunset: str | None = None


class HourlyPoint(BaseModel):
    time: str = ""
    temperature: float = 0.0
    weather_code: int = 0
    precipitation_probability: float | None = None
    precipitation: float = 0.0
    is_day: int = 1
    wind_speed: float = 0.0
    relative_humidity: int = 0


class DailyPoint(BaseModel):
    date: str = ""
    weather_code: int = 0
    temperature_max: float = 0.0
    temperature_min: float = 0.0
    precipitation_sum: float = 0.0
    precipitation_probability_max: float | None = None
    sunrise: str | None = None
    sunset: str | None = None
    uv_index_max: float | None = None
    wind_speed_max: float | None = None


class AirQuality(BaseModel):
    us_aqi: float | None = None
    pm2_5: float | None = None
    pm10: float | None = None
    ozone: float | None = None
    nitrogen_dioxide: float | None = None
    sulphur_dioxide: float | None = None

    @property
    def band(self) -> str:
        aqi = self.us_aqi
        if aqi is None:
            return "Unknown"
        if aqi <= 50:
            return "Good"
        if aqi <= 100:
            return "Moderate"
        if aqi <= 150:
            return "Unhealthy (sensitive)"
        if aqi <= 200:
            return "Unhealthy"
        if aqi <= 300:
            return "Very unhealthy"
        return "Hazardous"


class WeatherBundle(BaseModel):
    location: Location
    current: Current
    hourly: list[HourlyPoint]
    daily: list[DailyPoint]
    air_quality: AirQuality | None = None
    timezone: str | None = None
    generated_at: datetime = datetime.now()
