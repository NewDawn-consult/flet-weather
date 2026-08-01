from __future__ import annotations

import flet as ft

ACCENT = "#5B8CFF"
ACCENT_ALT = "#00C6FF"


def apply_theme(page: ft.Page, mode: str) -> None:
    page.theme = ft.Theme(color_scheme_seed=ACCENT, use_material3=True)
    page.dark_theme = ft.Theme(color_scheme_seed=ACCENT, use_material3=True)
    page.theme_mode = {
        "system": ft.ThemeMode.SYSTEM,
        "light": ft.ThemeMode.LIGHT,
        "dark": ft.ThemeMode.DARK,
    }[mode]
