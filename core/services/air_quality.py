from __future__ import annotations

from ..models import AirQuality, Location
from .api_client import HttpJsonClient
from .cache import TTLCache

AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


class AirQualityService:
    """US AQI current values from the Open-Meteo air quality API."""

    def __init__(self, client: HttpJsonClient | None = None, cache: TTLCache | None = None) -> None:
        self._client = client or HttpJsonClient()
        self._cache = cache

    async def get(self, loc: Location) -> AirQuality | None:
        params = {
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "timezone": loc.timezone or "auto",
            "current": "us_aqi,pm2_5,pm10,ozone,nitrogen_dioxide,sulphur_dioxide",
        }
        cache_key = f"airquality|{loc.key}"
        data = await self._client.get(
            AIR_QUALITY_URL, params=params, cache=self._cache, cache_key=cache_key
        )
        current = data.get("current") or {}
        if not current:
            return None
        return AirQuality(
            us_aqi=current.get("us_aqi"),
            pm2_5=current.get("pm2_5"),
            pm10=current.get("pm10"),
            ozone=current.get("ozone"),
            nitrogen_dioxide=current.get("nitrogen_dioxide"),
            sulphur_dioxide=current.get("sulphur_dioxide"),
        )
