from __future__ import annotations

from ..models import Location
from .api_client import ApiError, HttpJsonClient

SEARCH_URL = "https://geocoding-api.open-meteo.com/v1/search"
REVERSE_URL = "https://api.bigdatacloud.net/data/reverse-geocode-client"


class GeocodingService:
    """Forward (city search) and reverse geocoding."""

    def __init__(self, client: HttpJsonClient | None = None) -> None:
        self._client = client or HttpJsonClient()

    async def search(self, query: str, count: int = 8) -> list[Location]:
        query = (query or "").strip()
        if len(query) < 2:
            return []
        data = await self._client.get(
            SEARCH_URL,
            params={"name": query, "count": count, "format": "json"},
        )
        results = data.get("results") or []
        return [self._parse(record) for record in results]

    async def reverse(self, latitude: float, longitude: float) -> Location | None:
        try:
            data = await self._client.get(
                REVERSE_URL,
                params={"latitude": latitude, "longitude": longitude, "localityLanguage": "en"},
            )
        except ApiError:
            return None
        if not data:
            return None
        name = data.get("city") or data.get("locality") or data.get("principalSubdivision")
        if not name:
            return None
        return Location(
            name=name,
            admin1=data.get("principalSubdivision"),
            country=data.get("countryName"),
            country_code=data.get("countryCode"),
            latitude=latitude,
            longitude=longitude,
            is_gps=True,
        )

    @staticmethod
    def _parse(record: dict) -> Location:
        return Location(
            name=record.get("name", "Unknown"),
            admin1=record.get("admin1"),
            country=record.get("country"),
            country_code=record.get("country_code"),
            latitude=record.get("latitude", 0.0),
            longitude=record.get("longitude", 0.0),
            timezone=record.get("timezone"),
        )
