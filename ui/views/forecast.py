from __future__ import annotations

import flet as ft
import flet_charts as fch

from core.models import DailyPoint, HourlyPoint
from core.weather_codes import condition_for
from ui import palette
from ui import widgets
from ui.widgets import (
    condition_icon,
    current_group,
    fmt_hour,
    fmt_int,
    fmt_weekday,
    glass,
    screen,
    section_title,
)

_CHART_BLUE = "#00C6FF"
_CHART_GREEN = "#54D98C"


class ForecastView:
    def __init__(self, controller) -> None:
        self.ctr = controller
        self._tab = 0

    def build(self):
        ctr = self.ctr
        bundle = ctr.bundle
        if bundle is None:
            if ctr.loading:
                return widgets.loading_screen(ctr)
            retry = ft.FilledButton(
                "Try again",
                icon=ft.Icons.REFRESH,
                on_click=lambda _e: ctr.page.run_task(ctr.refresh),
            )
            return widgets.empty_screen(
                ctr, ctr.error or "No forecast available yet.", action=retry
            )

        tabs = ft.Tabs(
            length=3,
            selected_index=self._tab,
            on_change=self._on_tab,
            expand=True,
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Hourly"),
                            ft.Tab(label="7 days"),
                            ft.Tab(label="Charts"),
                        ],
                        divider_color=ft.Colors.TRANSPARENT,
                    ),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            self._hourly(bundle.hourly[:24]),
                            self._daily(bundle.daily),
                            self._charts(bundle.hourly[:24]),
                        ],
                    ),
                ],
            ),
        )
        group, day = current_group(ctr)
        subtitle = f"{fmt_int(bundle.current.temperature)}° now · 7-day outlook"
        return screen(
            ctr,
            widgets.location_header(ctr, subtitle=subtitle),
            [tabs],
            group,
            day,
        )

    def _on_tab(self, e) -> None:
        try:
            self._tab = int(e.data)
        except (TypeError, ValueError):
            self._tab = int(getattr(e.control, "selected_index", 0))

    def _hourly(self, hours: list[HourlyPoint]) -> ft.Column:
        ctr = self.ctr
        strip = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            controls=[self._hour_card(h) for h in hours],
        )
        return ft.Column(
            spacing=12,
            controls=[
                section_title(ctr, "Next 24 hours", icon=ft.Icons.ACCESS_TIME),
                strip,
            ],
        )

    def _hour_card(self, h: HourlyPoint) -> ft.Container:
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        cond = condition_for(h.weather_code)
        icon = getattr(ft.Icons, cond.icon if h.is_day else cond.icon_night, ft.Icons.CLOUD)
        prob = h.precipitation_probability or 0
        precip = (
            ft.Row(
                spacing=3,
                controls=[
                    ft.Icon(ft.Icons.WATER_DROP, size=10, color=_CHART_BLUE),
                    ft.Text(f"{int(prob)}%", size=10, color=_CHART_BLUE),
                ],
            )
            if prob >= 10
            else ft.Text("", size=10)
        )
        return ft.Container(
            width=78,
            height=122,
            padding=ft.Padding(left=10, top=12, right=10, bottom=12),
            border_radius=18,
            bgcolor=palette.glass(light),
            border=ft.Border.all(1, palette.glass_border(light)),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=7,
                controls=[
                    ft.Text(fmt_hour(h.time), size=12, color=mut),
                    ft.Icon(icon, size=22, color=on),
                    ft.Text(f"{fmt_int(h.temperature)}°", size=15, weight=ft.FontWeight.W_700, color=on),
                    precip,
                ],
            ),
        )

    def _daily(self, days: list[DailyPoint]) -> ft.Column:
        ctr = self.ctr
        week_min = min((d.temperature_min for d in days), default=0)
        week_max = max((d.temperature_max for d in days), default=30)
        tiles = [
            self._daily_tile(d, idx == 0, week_min, week_max)
            for idx, d in enumerate(days)
        ]
        return ft.Column(spacing=10, controls=tiles)

    def _daily_tile(
        self, d: DailyPoint, is_today: bool, week_min: float, week_max: float
    ) -> ft.Container:
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        cond = condition_for(d.weather_code)
        precip = d.precipitation_sum or 0
        precip_text = (
            ft.Text(
                f"{fmt_int(precip)} {ctr.precip_unit_label}",
                size=11,
                color=_CHART_BLUE,
                width=58,
                text_align=ft.TextAlign.CENTER,
            )
            if precip > 0
            else ft.Container(width=58)
        )
        body = ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    fmt_weekday(d.date, is_today),
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=on,
                    width=56,
                ),
                condition_icon(d.weather_code, True, size=20, color=on),
                precip_text,
                ft.Text(
                    f"{fmt_int(d.temperature_max)}°",
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=on,
                    width=36,
                    text_align=ft.TextAlign.RIGHT,
                ),
                ft.Row(
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[widgets.temp_range_bar(ctr, d.temperature_min, d.temperature_max, week_min, week_max)],
                ),
                ft.Text(
                    f"{fmt_int(d.temperature_min)}°",
                    size=13,
                    color=mut,
                    width=36,
                    text_align=ft.TextAlign.RIGHT,
                ),
            ],
        )
        return glass(ctr, body, padding=13, radius=18)

    def _charts(self, hours: list[HourlyPoint]) -> ft.Column:
        ctr = self.ctr
        return ft.Column(
            spacing=14,
            controls=[
                section_title(ctr, "Temperature · next 24 h", icon=ft.Icons.QUERY_STATS),
                _temp_chart(ctr, hours),
                section_title(ctr, "Precipitation · next 24 h", icon=ft.Icons.WATER_DROP),
                _precip_chart(ctr, hours),
            ],
        )


# --------------------------------------------------------------- charts
def _chart_frame(ctr, content: ft.Control, height: int) -> ft.Container:
    light = ctr.light
    return ft.Container(
        height=height,
        padding=12,
        border_radius=20,
        bgcolor=palette.glass(light),
        border=ft.Border.all(1, palette.glass_border(light)),
        content=content,
    )


def _axis_label(ctr, text: str) -> ft.Text:
    return ft.Text(text, size=11, color=palette.muted(ctr.light))


def _temp_chart(ctr, hours: list[HourlyPoint]) -> ft.Container:
    on = palette.on_color(ctr.light)
    mut = palette.muted(ctr.light)
    temps = [h.temperature for h in hours]
    n = len(temps)
    min_y = int(min(temps)) - 3
    max_y = int(max(temps)) + 3
    series = fch.LineChartData(
        color=_CHART_BLUE,
        stroke_width=4,
        curved=True,
        rounded_stroke_cap=True,
        below_line_bgcolor=ft.Colors.with_opacity(0.28, _CHART_BLUE),
        points=[fch.LineChartDataPoint(i, t) for i, t in enumerate(temps)],
    )
    chart = fch.LineChart(
        expand=True,
        data_series=[series],
        min_x=0,
        max_x=max(n - 1, 1),
        min_y=min_y,
        max_y=max_y,
        interactive=True,
        horizontal_grid_lines=fch.ChartGridLines(
            interval=max((max_y - min_y) / 4, 1),
            color=ft.Colors.with_opacity(0.16, on),
            width=1,
        ),
        tooltip=fch.LineChartTooltip(bgcolor=ft.Colors.with_opacity(0.9, "#1B2A49")),
        left_axis=fch.ChartAxis(
            show_min=False,
            show_max=False,
            labels=[
                fch.ChartAxisLabel(value=v, label=_axis_label(ctr, str(v)))
                for v in (min_y, (min_y + max_y) // 2, max_y)
            ],
        ),
        bottom_axis=fch.ChartAxis(
            show_min=False,
            show_max=False,
            labels=[
                fch.ChartAxisLabel(value=i, label=_axis_label(ctr, fmt_hour(hours[i].time)))
                for i in range(0, n, 6)
            ],
        ),
        right_axis=fch.ChartAxis(show_labels=False),
        top_axis=fch.ChartAxis(show_labels=False),
    )
    return _chart_frame(ctr, chart, 220)


def _precip_chart(ctr, hours: list[HourlyPoint]) -> ft.Container:
    on = palette.on_color(ctr.light)
    n = len(hours)
    max_precip = max((h.precipitation or 0) for h in hours)
    ymax = max(max_precip * 1.2, 1)
    groups = [
        fch.BarChartGroup(
            x=i,
            rods=[
                fch.BarChartRod(
                    from_y=0,
                    to_y=max(h.precipitation, 0),
                    width=16,
                    color=_CHART_GREEN,
                    border_radius=3,
                    tooltip=fch.BarChartRodTooltip(
                        f"{h.precipitation:.1f} {ctr.precip_unit_label}"
                    ),
                )
            ],
        )
        for i, h in enumerate(hours)
    ]
    chart = fch.BarChart(
        expand=True,
        interactive=True,
        groups=groups,
        min_y=0,
        max_y=ymax,
        horizontal_grid_lines=fch.ChartGridLines(
            interval=ymax / 2,
            color=ft.Colors.with_opacity(0.16, on),
            width=1,
        ),
        tooltip=fch.BarChartTooltip(bgcolor=ft.Colors.with_opacity(0.9, "#1B2A49")),
        bottom_axis=fch.ChartAxis(
            show_min=False,
            show_max=False,
            labels=[
                fch.ChartAxisLabel(value=i, label=_axis_label(ctr, fmt_hour(hours[i].time)))
                for i in range(0, n, 6)
            ],
        ),
        left_axis=fch.ChartAxis(show_labels=False),
        right_axis=fch.ChartAxis(show_labels=False),
        top_axis=fch.ChartAxis(show_labels=False),
    )
    return _chart_frame(ctr, chart, 170)
