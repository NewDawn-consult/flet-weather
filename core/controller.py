from __future__ import annotations

import flet as ft
import flet_geolocator as ftg

from core.models import Location
from core.services.air_quality import AirQualityService
from core.services.api_client import HttpJsonClient
from core.services.cache import TTLCache
from core.services.forecast import ForecastService
from core.services.geocoding import GeocodingService
from core.services.preferences import Preferences
from ui.theme import apply_theme

DEFAULT_LOCATION = Location(
    name="Accra",
    admin1="Greater Accra",
    country="Ghana",
    country_code="GH",
    latitude=5.6037,
    longitude=-0.1870,
    timezone="Africa/Accra",
)

NAV_HOME, NAV_FORECAST, NAV_SEARCH, NAV_PLACES, NAV_SETTINGS = range(5)

_THEME_MODES = {
    "system": ft.ThemeMode.SYSTEM,
    "light": ft.ThemeMode.LIGHT,
    "dark": ft.ThemeMode.DARK,
}


class AppController:
    """Holds all app state and coordinates async actions with the UI."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.preferences = Preferences(page)
        self.http = HttpJsonClient()
        self.cache = TTLCache(ttl_seconds=300)
        self.geocoding = GeocodingService(self.http)
        self.forecast = ForecastService(self.http, self.cache)
        self.air_quality = AirQualityService(self.http, self.cache)
        self.geolocator = self._make_geolocator()

        self.nav_index = 0
        self.location: Location | None = None
        self.bundle = None
        self.loading = False
        self.error: str | None = None
        self.search_results: list[Location] = []
        self.searching = False
        self.place_summaries: dict[tuple[float, float], dict] = {}
        self.places_loading = False

    # ------------------------------------------------------------------ geo
    def _make_geolocator(self) -> ftg.Geolocator:
        if self.page.web:
            return ftg.Geolocator(
                configuration=ftg.GeolocatorWebConfiguration(
                    accuracy=ftg.GeolocatorPositionAccuracy.HIGH,
                    maximum_age=ft.Duration(seconds=300),
                    time_limit=ft.Duration(seconds=20),
                )
            )
        return ftg.Geolocator(
            configuration=ftg.GeolocatorConfiguration(
                accuracy=ftg.GeolocatorPositionAccuracy.HIGH
            )
        )

    # ---------------------------------------------------------- presentation
    @property
    def light(self) -> bool:
        mode = self.preferences.theme_mode
        if mode == "light":
            return True
        if mode == "dark":
            return False
        return self.page.platform_brightness == ft.Brightness.LIGHT

    @property
    def wide(self) -> bool:
        return (self.page.width or 0) >= 900

    @property
    def content_width(self) -> int:
        width = self.page.width or 800
        if width >= 1200:
            return 1000
        if width >= 900:
            return 820
        return max(width, 320)

    @property
    def temp_unit_symbol(self) -> str:
        return "°F" if self.preferences.temperature_unit == "fahrenheit" else "°C"

    @property
    def wind_unit_label(self) -> str:
        return {
            "kmh": "km/h",
            "ms": "m/s",
            "mph": "mph",
            "kn": "kn",
        }.get(self.preferences.wind_speed_unit, "km/h")

    @property
    def precip_unit_label(self) -> str:
        return "in" if self.preferences.precipitation_unit == "inch" else "mm"

    # ------------------------------------------------------------- UI shell
    def rebuild(self) -> None:
        apply_theme(self.page, self.preferences.theme_mode)
        shell = self._wide_shell() if self.wide else self._narrow_shell()
        self.page.controls.clear()
        self.page.add(ft.SafeArea(expand=True, content=shell))
        self.page.update()

    def _wide_shell(self) -> ft.Row:
        return ft.Row(
            expand=True,
            spacing=0,
            controls=[
                ft.NavigationRail(
                    selected_index=self.nav_index,
                    on_change=self._on_nav,
                    label_type=ft.NavigationRailLabelType.ALL,
                    min_width=84,
                    group_alignment=-0.9,
                    destinations=[
                        ft.NavigationRailDestination(icon=ft.Icons.WB_SUNNY, label="Today"),
                        ft.NavigationRailDestination(icon=ft.Icons.DATE_RANGE, label="Forecast"),
                        ft.NavigationRailDestination(icon=ft.Icons.SEARCH, label="Search"),
                        ft.NavigationRailDestination(icon=ft.Icons.LOCATION_ON, label="Places"),
                        ft.NavigationRailDestination(icon=ft.Icons.SETTINGS, label="Settings"),
                    ],
                ),
                ft.VerticalDivider(width=1),
                ft.Container(expand=True, content=self.build_view()),
            ],
        )

    def _narrow_shell(self) -> ft.Column:
        return ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(expand=True, content=self.build_view()),
                ft.NavigationBar(
                    selected_index=self.nav_index,
                    on_change=self._on_nav,
                    destinations=[
                        ft.NavigationBarDestination(icon=ft.Icons.WB_SUNNY, label="Today"),
                        ft.NavigationBarDestination(icon=ft.Icons.DATE_RANGE, label="Forecast"),
                        ft.NavigationBarDestination(icon=ft.Icons.SEARCH, label="Search"),
                        ft.NavigationBarDestination(icon=ft.Icons.LOCATION_ON, label="Places"),
                        ft.NavigationBarDestination(icon=ft.Icons.SETTINGS, label="Settings"),
                    ],
                ),
            ],
        )

    def _on_nav(self, e) -> None:
        self.navigate(e.control.selected_index)

    def navigate(self, index: int) -> None:
        self.nav_index = index
        if index == NAV_PLACES:
            self.page.run_task(self.refresh_places)
        self.rebuild()

    def build_view(self):
        from ui.views.home import HomeView
        from ui.views.forecast import ForecastView
        from ui.views.places import PlacesView
        from ui.views.search import SearchView
        from ui.views.settings import SettingsView

        views = [HomeView, ForecastView, SearchView, PlacesView, SettingsView]
        return views[self.nav_index](self).build()

    # -------------------------------------------------------------- actions
    async def bootstrap(self) -> None:
        location = self.preferences.last_location
        if location is None:
            location = await self._try_gps_location()
        if location is None:
            location = DEFAULT_LOCATION
        await self.load_weather(location)

    async def load_weather(self, location: Location) -> None:
        self.location = location
        self.loading = True
        self.error = None
        self.bundle = None
        self.rebuild()
        try:
            bundle = await self.forecast.get(
                location,
                self.preferences.temperature_unit,
                self.preferences.wind_speed_unit,
                self.preferences.precipitation_unit,
            )
            if self.preferences.show_air_quality:
                try:
                    bundle.air_quality = await self.air_quality.get(location)
                except Exception:
                    bundle.air_quality = None
            self.bundle = bundle
            self.preferences.set_last(location)
            self.page.title = f"{location.display} · Weather"
        except Exception as exc:
            self.error = f"Couldn't load weather: {exc}"
        finally:
            self.loading = False
            self.rebuild()

    async def refresh(self) -> None:
        if self.location is None:
            return
        self.cache.clear()
        await self.load_weather(self.location)

    async def reload_weather(self) -> None:
        if self.location is None:
            return
        self.cache.clear()
        await self.load_weather(self.location)

    async def select_location(self, location: Location) -> None:
        self.navigate(NAV_HOME)
        await self.load_weather(location)

    async def use_my_location(self) -> None:
        self.error = None
        location = await self._try_gps_location()
        if location is None:
            self.error = "Location permission denied. Try searching for a city instead."
            self.rebuild()
            return
        await self.load_weather(location)

    async def _try_gps_location(self) -> Location | None:
        try:
            try:
                pos = await self.geolocator.get_current_position()
            except Exception:
                await self.geolocator.request_permission()
                pos = await self.geolocator.get_current_position()
            loc = await self.geocoding.reverse(pos.latitude, pos.longitude)
            if loc is None:
                loc = Location(
                    name="My Location",
                    latitude=pos.latitude,
                    longitude=pos.longitude,
                    is_gps=True,
                )
            return loc
        except Exception:
            return None

    async def search(self, query: str) -> list[Location]:
        if not query or len(query.strip()) < 2:
            return []
        return await self.geocoding.search(query)

    # ------------------------------------------------------- saved places
    def add_current_to_saved(self) -> None:
        if self.location is None:
            return
        added = self.preferences.add_saved(self.location)
        self.rebuild()
        self.show_snack("Added to saved places" if added else "Already in saved places")

    def remove_saved(self, location: Location) -> None:
        self.preferences.remove_saved(location.key)
        self.place_summaries.pop(location.key, None)
        self.rebuild()

    async def refresh_places(self) -> None:
        saved = list(self.preferences.saved_locations)
        self.places_loading = True
        if self.nav_index == NAV_PLACES:
            self.rebuild()
        for loc in saved:
            try:
                summary = await self.forecast.current_summary(
                    loc,
                    self.preferences.temperature_unit,
                    self.preferences.wind_speed_unit,
                    self.preferences.precipitation_unit,
                )
                self.place_summaries[loc.key] = summary
            except Exception:
                self.place_summaries.pop(loc.key, None)
        self.places_loading = False
        if self.nav_index == NAV_PLACES:
            self.rebuild()

    # ------------------------------------------------------------- settings
    def set_theme_mode(self, mode: str) -> None:
        self.preferences.theme_mode = mode
        self.preferences.save_settings()
        self.rebuild()

    def set_temperature_unit(self, value: str) -> None:
        self.preferences.temperature_unit = value
        self.preferences.save_settings()
        self.page.run_task(self.reload_weather)

    def set_wind_speed_unit(self, value: str) -> None:
        self.preferences.wind_speed_unit = value
        self.preferences.save_settings()
        self.page.run_task(self.reload_weather)

    def set_precipitation_unit(self, value: str) -> None:
        self.preferences.precipitation_unit = value
        self.preferences.save_settings()
        self.page.run_task(self.reload_weather)

    def set_air_quality(self, value: bool) -> None:
        self.preferences.show_air_quality = value
        self.preferences.save_settings()
        self.page.run_task(self.reload_weather)

    def show_snack(self, message: str) -> None:
        snack = ft.SnackBar(ft.Text(message), behavior=ft.SnackBarBehavior.FLOATING)
        try:
            self.page.show_snack_bar(snack)
        except AttributeError:
            self.page.snack_bar = snack
            self.page.update()
