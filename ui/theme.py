from __future__ import annotations

import flet as ft

ACCENT = "#7C5CF0"
ACCENT_ALT = "#22D3EE"
FONT_FAMILY = "Inter"


def apply_theme(page: ft.Page, mode: str) -> None:
    page.theme = ft.Theme(
        color_scheme_seed=ACCENT,
        use_material3=True,
        font_family=FONT_FAMILY,
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=ACCENT,
        use_material3=True,
        font_family=FONT_FAMILY,
    )
    page.theme_mode = {
        "system": ft.ThemeMode.SYSTEM,
        "light": ft.ThemeMode.LIGHT,
        "dark": ft.ThemeMode.DARK,
    }[mode]
    if "Inter" not in (page.fonts or {}):
        from pathlib import Path
        font = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Inter.ttf"
        if font.is_file():
            page.fonts = {"Inter": str(font)}
