from __future__ import annotations

import flet as ft

from core import __version__
from ui import palette
from ui import widgets
from ui.widgets import current_group, glass, screen


class SettingsView:
    def __init__(self, controller) -> None:
        self.ctr = controller

    def build(self):
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        group, day = current_group(ctr)

        header = ft.Column(
            spacing=2,
            controls=[
                ft.Text("Settings", size=22, weight=ft.FontWeight.W_700, color=on),
                ft.Text("Appearance, units and data", size=13, color=mut),
            ],
        )

        body = [
            header,
            self._section("Appearance", [self._theme_row()]),
            self._section(
                "Units",
                [
                    self._setting_row("Temperature", self._temp_segmented()),
                    self._setting_row("Wind speed", self._wind_segmented()),
                    self._setting_row("Precipitation", self._precip_segmented()),
                ],
            ),
            self._section("Weather", [self._setting_row("Air quality (US AQI)", self._air_switch())]),
            self._section(
                "Location",
                [
                    ft.FilledButton(
                        "Use my location",
                        icon=ft.Icons.MY_LOCATION,
                        on_click=lambda _e: ctr.page.run_task(ctr.use_my_location),
                    )
                ],
            ),
            self._section(
                "Data source",
                [
                    ft.Text(
                        "Weather, geocoding and air-quality data by Open-Meteo.com · CC BY 4.0",
                        size=12,
                        color=mut,
                    ),
                    ft.Text(f"Flet Weather App · v{__version__}", size=12, color=mut),
                ],
            ),
            self._section(
                "About",
                [
                    ft.Text("Developed by Devallix", size=12, color=mut),
                    ft.Text(
                        "Copyright © Devallix 2026. All rights reserved.",
                        size=12,
                        color=mut,
                    ),
                ],
            ),
        ]
        return screen(ctr, None, body, group, day)

    # ------------------------------------------------------------- helpers
    def _section(self, title: str, rows: list) -> ft.Column:
        light = self.ctr.light
        return ft.Column(
            spacing=10,
            controls=[
                ft.Text(title, size=12, weight=ft.FontWeight.W_700, color=palette.muted(light)),
                glass(self.ctr, ft.Column(spacing=14, controls=rows), padding=16, radius=18),
            ],
        )

    def _setting_row(self, label: str, control: ft.Control) -> ft.Column:
        light = self.ctr.light
        return ft.Column(
            spacing=8,
            controls=[
                ft.Text(label, size=14, weight=ft.FontWeight.W_500, color=palette.on_color(light)),
                control,
            ],
        )

    def _segmented(self, selected: list, on_change, segments: list) -> ft.SegmentedButton:
        kwargs = {}
        if self.ctr.phone:
            kwargs["style"] = ft.ButtonStyle(
                visual_density=ft.VisualDensity.COMPACT,
                text_style=ft.TextStyle(size=12),
            )
        return ft.SegmentedButton(
            selected=selected,
            expand=True,
            show_selected_icon=False,
            on_change=on_change,
            segments=segments,
            **kwargs,
        )

    def _theme_row(self) -> ft.SegmentedButton:
        ctr = self.ctr
        return self._segmented(
            [ctr.preferences.theme_mode],
            self._on_theme,
            [
                ft.Segment(value="system", label=ft.Text("System")),
                ft.Segment(value="light", label=ft.Text("Light")),
                ft.Segment(value="dark", label=ft.Text("Dark")),
            ],
        )

    def _temp_segmented(self) -> ft.SegmentedButton:
        ctr = self.ctr
        return self._segmented(
            [ctr.preferences.temperature_unit],
            lambda e: ctr.set_temperature_unit(self._picked(e, "celsius")),
            [
                ft.Segment(value="celsius", label=ft.Text("°C")),
                ft.Segment(value="fahrenheit", label=ft.Text("°F")),
            ],
        )

    def _wind_segmented(self) -> ft.SegmentedButton:
        ctr = self.ctr
        return self._segmented(
            [ctr.preferences.wind_speed_unit],
            lambda e: ctr.set_wind_speed_unit(self._picked(e, "kmh")),
            [
                ft.Segment(value="kmh", label=ft.Text("km/h")),
                ft.Segment(value="ms", label=ft.Text("m/s")),
                ft.Segment(value="mph", label=ft.Text("mph")),
                ft.Segment(value="kn", label=ft.Text("kn")),
            ],
        )

    def _precip_segmented(self) -> ft.SegmentedButton:
        ctr = self.ctr
        return self._segmented(
            [ctr.preferences.precipitation_unit],
            lambda e: ctr.set_precipitation_unit(self._picked(e, "mm")),
            [
                ft.Segment(value="mm", label=ft.Text("mm")),
                ft.Segment(value="inch", label=ft.Text("in")),
            ],
        )

    def _air_switch(self) -> ft.Switch:
        return ft.Switch(
            value=self.ctr.preferences.show_air_quality,
            on_change=lambda e: self.ctr.set_air_quality(e.control.value),
        )

    @staticmethod
    def _picked(e, default: str) -> str:
        selected = e.control.selected
        return selected[0] if selected else default

    def _on_theme(self, e) -> None:
        self.ctr.set_theme_mode(self._picked(e, "system"))
