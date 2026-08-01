from __future__ import annotations

import flet as ft

from core.controller import AppController


async def run_app(page: ft.Page) -> None:
    page.title = "Weather"
    page.padding = 0
    page.spacing = 0
    page.window.width = 1100
    page.window.height = 780
    page.window.min_width = 380
    page.window.min_height = 600

    controller = AppController(page)
    controller.rebuild()
    page.on_resize = lambda _e: controller.rebuild()
    await controller.bootstrap()


if __name__ == "__main__":
    ft.run(run_app)
