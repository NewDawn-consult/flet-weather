from __future__ import annotations

import flet as ft

from core.weather_codes import condition_for
from ui import palette
from ui import widgets
from ui.widgets import (
    compass,
    condition_icon,
    current_group,
    fmt_float,
    fmt_hour,
    fmt_int,
    fmt_temp,
    metric_tile,
    screen,
    section_title,
    uv_band,
)

_ACCENT_GREEN = "#34D399"


class HomeView:
    def __init__(self, controller) -> None:
        self.ctr = controller

    def build(self):
        ctr = self.ctr
        bundle = ctr.bundle
        if bundle is None:
            if ctr.loading:
                return widgets.loading_screen(ctr)
            message = ctr.error or "No weather data yet. Search for a city or enable location."
            retry = ft.FilledButton(
                "Try again",
                icon=ft.Icons.REFRESH,
                on_click=lambda _e: ctr.page.run_task(ctr.refresh),
            )
            return widgets.empty_screen(ctr, message, action=retry)

        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        cur = bundle.current
        cond = condition_for(cur.weather_code)
        is_day = bool(cur.is_day)
        group, day = current_group(ctr)
        compact = ctr.content_width < 480
        temp_size = 64 if compact else 92
        icon_size = 56 if compact else 84

        hero = widgets.glass(
            ctr,
            ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    condition_icon(
                        cur.weather_code, is_day, size=icon_size, color=palette.icon_tint(light)
                    ),
                    ft.Text(
                        f"{fmt_int(cur.temperature)}°",
                        size=temp_size,
                        weight=ft.FontWeight.W_200,
                        color=on,
                        height=1.05,
                    ),
                    ft.Text(cond.label, size=18, weight=ft.FontWeight.W_500, color=mut),
                    ft.Text(
                        f"Feels like {fmt_temp(cur.apparent_temperature)}",
                        size=13,
                        color=mut,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=16,
                        controls=[
                            ft.Text(f"H {fmt_temp(bundle.daily[0].temperature_max)}", size=13, color=on),
                            ft.Text("·", size=13, color=mut),
                            ft.Text(f"L {fmt_temp(bundle.daily[0].temperature_min)}", size=13, color=on),
                        ],
                    ),
                ],
            ),
            padding=20 if compact else 26,
            radius=24 if compact else 28,
        )

        pills = []
        if cur.sunrise and cur.sunset:
            pills.append(
                widgets.glass(
                    ctr,
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=22,
                        controls=[
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.Icon(ft.Icons.WB_TWILIGHT, size=16, color=on),
                                    ft.Text(f"↑ {fmt_hour(cur.sunrise)}", size=13, color=on),
                                ],
                            ),
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.Icon(ft.Icons.NIGHTLIGHT, size=16, color=on),
                                    ft.Text(f"↓ {fmt_hour(cur.sunset)}", size=13, color=on),
                                ],
                            ),
                        ],
                    ),
                    padding=10,
                    radius=16,
                )
            )
        if bundle.air_quality and bundle.air_quality.us_aqi is not None:
            aq = bundle.air_quality
            pills.append(
                widgets.glass(
                    ctr,
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.AIR, size=16, color=_ACCENT_GREEN),
                            ft.Text(
                                f"AQI {fmt_int(aq.us_aqi)} · {aq.band}",
                                size=13,
                                color=on,
                            ),
                        ],
                    ),
                    padding=10,
                    radius=16,
                )
            )

        tiles = [
            metric_tile(ctr, ft.Icons.THERMOSTAT, "Feels like", fmt_temp(cur.apparent_temperature), "perceived temperature"),
            metric_tile(ctr, ft.Icons.WATER_DROP, "Humidity", f"{fmt_int(cur.relative_humidity)}%", "relative humidity"),
            metric_tile(ctr, ft.Icons.AIR, "Wind", f"{fmt_int(cur.wind_speed)} {ctr.wind_unit_label}", f"from {compass(cur.wind_direction)}"),
            metric_tile(ctr, ft.Icons.LIGHT_MODE, "UV index", fmt_int(cur.uv_index), uv_band(cur.uv_index)),
            metric_tile(ctr, ft.Icons.SPEED, "Pressure", f"{fmt_int(cur.pressure_msl)} hPa", "sea level"),
            metric_tile(ctr, ft.Icons.VISIBILITY, "Visibility", _visibility(cur.visibility), "at ground level"),
            metric_tile(ctr, ft.Icons.CLOUD, "Cloud cover", f"{fmt_int(cur.cloud_cover)}%", "sky coverage"),
            metric_tile(ctr, ft.Icons.UMBRELLA, "Precipitation", f"{fmt_float(cur.precipitation)} {ctr.precip_unit_label}", "current rate"),
        ]
        if bundle.air_quality and bundle.air_quality.us_aqi is not None:
            aq = bundle.air_quality
            tiles.append(
                metric_tile(
                    ctr,
                    ft.Icons.AIR,
                    "Air quality",
                    f"{fmt_int(aq.us_aqi)}",
                    aq.band,
                    accent=_ACCENT_GREEN,
                )
            )
        grid = ft.ResponsiveRow(spacing=12, run_spacing=12, controls=tiles)
        for tile in grid.controls:
            tile.col = {"sm": 6, "md": 4, "xl": 3}

        subtitle = f"{cond.label} · Feels like {fmt_temp(cur.apparent_temperature)}"
        body = [hero]
        if pills:
            body.append(
                ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=10, controls=pills, wrap=True)
            )
        body.append(section_title(ctr, "At a glance"))
        body.append(grid)
        return screen(ctr, widgets.location_header(ctr, subtitle=subtitle), body, group, day)


def _visibility(value) -> str:
    if value is None:
        return "—"
    try:
        return f"{float(value) / 1000:.0f} km"
    except (TypeError, ValueError):
        return "—"
