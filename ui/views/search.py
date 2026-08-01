from __future__ import annotations

import asyncio

import flet as ft

from core.models import Location
from ui import palette
from ui import widgets
from ui.widgets import current_group, flag_emoji, screen


class SearchView:
    def __init__(self, controller) -> None:
        self.ctr = controller
        self._task: asyncio.Task | None = None
        self._field: ft.TextField | None = None
        self._holder: ft.Container | None = None

    def build(self):
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        group, day = current_group(ctr)

        header = ft.Column(
            spacing=2,
            controls=[
                ft.Text("Find a city", size=22, weight=ft.FontWeight.W_700, color=on),
                ft.Text(
                    "Search cities, towns or postcodes anywhere on Earth",
                    size=13,
                    color=mut,
                ),
            ],
        )
        self._field = ft.TextField(
            hint_text="Search…",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=16,
            filled=True,
            on_change=self._on_change,
            on_submit=self._on_submit,
        )
        self._holder = ft.Container()
        return screen(ctr, None, [header, self._field, self._holder], group, day)

    # ------------------------------------------------------------ handlers
    def _on_change(self, e) -> None:
        self._cancel()
        query = (e.control.value or "").strip()
        if len(query) < 2:
            self._holder.content = ft.Container()
            self._holder.update()
            return
        self._task = self.ctr.page.run_task(self._debounced_search, query)

    def _on_submit(self, e) -> None:
        self._cancel()
        query = (e.control.value or "").strip()
        if not query:
            return
        self._task = self.ctr.page.run_task(self._execute_search, query)

    def _cancel(self) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
        self._task = None

    async def _debounced_search(self, query: str) -> None:
        await asyncio.sleep(0.5)
        await self._execute_search(query)

    async def _execute_search(self, query: str) -> None:
        self._show_spinner()
        try:
            results = await self.ctr.search(query)
        except Exception as exc:
            self._render_error(f"Search failed: {exc}")
            return
        self._render_results(results)

    # -------------------------------------------------------------- render
    def _show_spinner(self) -> None:
        light = self.ctr.light
        self._holder.content = ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            controls=[
                ft.ProgressRing(width=26, height=26, stroke_width=3, color=palette.muted(light)),
                ft.Text("Searching…", size=12, color=palette.muted(light)),
            ],
        )
        self._holder.update()

    def _render_error(self, message: str) -> None:
        light = self.ctr.light
        self._holder.content = ft.Text(message, size=13, color=palette.muted(light))
        self._holder.update()

    def _render_results(self, results: list[Location]) -> None:
        if not results:
            light = self.ctr.light
            content = ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(ft.Icons.SEARCH_OFF, size=40, color=palette.muted(light)),
                    ft.Text("No cities found", size=14, color=palette.muted(light)),
                ],
            )
        else:
            content = ft.Column(
                spacing=10,
                controls=[self._result_tile(loc) for loc in results],
            )
        self._holder.content = content
        self._holder.update()

    def _result_tile(self, loc: Location) -> ft.Container:
        ctr = self.ctr
        light = ctr.light
        on = palette.on_color(light)
        mut = palette.muted(light)
        flag = flag_emoji(loc.country_code)
        badge = ft.Container(
            width=42,
            height=42,
            border_radius=21,
            alignment=ft.Alignment(0, 0),
            bgcolor=ft.Colors.with_opacity(0.16, on),
            content=ft.Text(flag if flag else "🌍", size=18),
        )
        body = ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                badge,
                ft.Column(
                    spacing=1,
                    expand=True,
                    controls=[
                        ft.Text(loc.display, size=15, weight=ft.FontWeight.W_600, color=on, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                        ft.Text(loc.region, size=12, color=mut, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    ],
                ),
                ft.Icon(ft.Icons.ARROW_FORWARD, size=16, color=mut),
            ],
        )
        return widgets.glass(
            ctr,
            body,
            padding=12,
            radius=18,
            on_click=lambda _e, l=loc: ctr.page.run_task(ctr.select_location, l),
        )
