from __future__ import annotations

from ..models import Location

KEY_SETTINGS = "weather.settings"
KEY_SAVED = "weather.saved"
KEY_LAST = "weather.last"

DEFAULT_THEME_MODE = "system"
DEFAULT_TEMPERATURE_UNIT = "celsius"
DEFAULT_WIND_SPEED_UNIT = "kmh"
DEFAULT_PRECIPITATION_UNIT = "mm"


class Preferences:
    """Persisted settings + saved locations backed by page.client_storage."""

    def __init__(self, page) -> None:
        self._page = page
        self.saved_locations: list[Location] = []
        self.last_location: Location | None = None
        self.theme_mode: str = DEFAULT_THEME_MODE
        self.temperature_unit: str = DEFAULT_TEMPERATURE_UNIT
        self.wind_speed_unit: str = DEFAULT_WIND_SPEED_UNIT
        self.precipitation_unit: str = DEFAULT_PRECIPITATION_UNIT
        self.show_air_quality: bool = True
        self.load()

    def _get(self, key):
        try:
            return self._page.client_storage.get(key)
        except Exception:
            return None

    def _set(self, key, value) -> None:
        try:
            self._page.client_storage.set(key, value)
        except Exception:
            pass

    def load(self) -> None:
        settings = self._get(KEY_SETTINGS)
        if isinstance(settings, dict):
            self.theme_mode = settings.get("theme_mode", self.theme_mode)
            self.temperature_unit = settings.get("temperature_unit", self.temperature_unit)
            self.wind_speed_unit = settings.get("wind_speed_unit", self.wind_speed_unit)
            self.precipitation_unit = settings.get("precipitation_unit", self.precipitation_unit)
            self.show_air_quality = settings.get("show_air_quality", self.show_air_quality)

        saved = self._get(KEY_SAVED)
        if isinstance(saved, list):
            self.saved_locations = [
                Location(**item) for item in saved if isinstance(item, dict)
            ]

        last = self._get(KEY_LAST)
        if isinstance(last, dict):
            try:
                self.last_location = Location(**last)
            except Exception:
                self.last_location = None

    def save_settings(self) -> None:
        self._set(
            KEY_SETTINGS,
            {
                "theme_mode": self.theme_mode,
                "temperature_unit": self.temperature_unit,
                "wind_speed_unit": self.wind_speed_unit,
                "precipitation_unit": self.precipitation_unit,
                "show_air_quality": self.show_air_quality,
            },
        )

    def add_saved(self, location: Location) -> bool:
        if any(s.key == location.key for s in self.saved_locations):
            return False
        self.saved_locations.append(location)
        self._set(KEY_SAVED, [s.model_dump() for s in self.saved_locations])
        return True

    def remove_saved(self, key: tuple[float, float]) -> None:
        self.saved_locations = [s for s in self.saved_locations if s.key != key]
        self._set(KEY_SAVED, [s.model_dump() for s in self.saved_locations])

    def set_last(self, location: Location) -> None:
        self.last_location = location
        self._set(KEY_LAST, location.model_dump())
