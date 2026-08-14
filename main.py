from __future__ import annotations

from pathlib import Path

import flet as ft

from core.controller import AppController

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


async def run_app(page: ft.Page) -> None:
    page.title = "Weather"
    page.padding = 0
    page.spacing = 0
    page.window.width = 1100
    page.window.height = 780
    page.window.min_width = 380
    page.window.min_height = 600
    page.window.icon = str(ASSETS_DIR / "app_icon.ico")

    controller = AppController(page)
    controller.rebuild()
    page.on_resize = lambda _e: controller.rebuild(animate=False)
    await controller.bootstrap()


if __name__ == "__main__":
    ft.run(run_app)
