from __future__ import annotations

import flet as ft

from core.models import Location
from core.weather_codes import condition_for
from ui import palette
from ui import widgets
from ui.widgets import current_group, fmt_int, glass, screen

def _condition_icon_for(code: int, is_day: int, size: int = 22, color: str = "#FFFFFF") -> ft.Icon:
    info = condition_for(code)
    name = info.icon if is_day else info.icon_night
    return ft.Icon(getattr(ft.Icons, name, ft.Icons.CLOUD), size=size, color=color)


class PlacesView:
    def __init__(self, controller) -> None:
        self.ctr = controller

    def build(self):
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        group, day = current_group(ctr)

        saved = ctr.preferences.saved_locations
        header = ft.Column(
            spacing=2,
            controls=[
                ft.Text("Saved places", size=22, weight=ft.FontWeight.W_700, color=on),
                ft.Text(
                    f"{len(saved)} saved · tap a place to open it",
                    size=13,
                    color=mut,
                ),
            ],
        )
        add_button = ft.FilledButton(
            "Add current location",
            icon=ft.Icons.ADD_LOCATION_ALT,
            on_click=lambda _e: ctr.add_current_to_saved(),
        )

        if not saved:
            body = [
                header,
                add_button,
                ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.LOCATION_OFF, size=44, color=mut),
                        ft.Text("No saved places yet", size=15, weight=ft.FontWeight.W_600, color=on),
                        ft.Text("Save your current city, then it shows up here with live conditions.", size=12.5, color=mut, text_align=ft.TextAlign.CENTER),
                    ],
                ),
            ]
        else:
            tiles = [self._place_tile(loc) for loc in saved]
            body = [
                header,
                ft.Row(controls=[add_button]),
                ft.Column(spacing=10, controls=tiles),
            ]
        return screen(ctr, None, body, group, day)

    def _place_tile(self, loc: Location) -> ft.Container:
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        summary = ctr.place_summaries.get(loc.key)

        if summary:
            temp_text = f"{fmt_int(summary['temperature'])}°"
            icon = _condition_icon_for(summary["weather_code"], summary["is_day"], size=22, color=on)
        else:
            temp_text = "…"
            icon = ft.ProgressRing(
                width=18,
                height=18,
                stroke_width=2,
                color=palette.muted(light),
            )

        main = ft.Container(
            ink=True,
            expand=True,
            on_click=lambda _e, l=loc: ctr.page.run_task(ctr.select_location, l),
            content=ft.Row(
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.LOCATION_ON, size=22, color=on),
                    ft.Column(
                        spacing=1,
                        expand=True,
                        controls=[
                            ft.Text(loc.display, size=15, weight=ft.FontWeight.W_600, color=on, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ft.Text(loc.region, size=12, color=mut, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ],
                    ),
                    icon,
                    ft.Text(temp_text, size=17, weight=ft.FontWeight.W_700, color=on, width=46, text_align=ft.TextAlign.RIGHT),
                ],
            ),
        )
        delete = ft.IconButton(
            ft.Icons.DELETE_OUTLINE,
            icon_color=mut,
            tooltip="Remove",
            on_click=lambda _e, l=loc: ctr.remove_saved(l),
        )
        return glass(ctr, ft.Row(controls=[main, delete]), padding=12, radius=18)
