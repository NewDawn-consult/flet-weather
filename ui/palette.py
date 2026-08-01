from __future__ import annotations

import flet as ft

_GRADIENTS: dict[tuple[str, bool], list[str]] = {
    ("clear", True): ["#4F9CF5", "#2E6FD8"],
    ("clear", False): ["#1B2A5B", "#0E1836"],
    ("partly_cloudy", True): ["#5FB4F0", "#3E8FE0"],
    ("partly_cloudy", False): ["#27306B", "#141B3C"],
    ("cloudy", True): ["#8FA8C8", "#5E7696"],
    ("cloudy", False): ["#333D55", "#1C2333"],
    ("fog", True): ["#B7C4D0", "#8393A6"],
    ("fog", False): ["#4A5568", "#2D3645"],
    ("drizzle", True): ["#5A83A8", "#3B5C7E"],
    ("drizzle", False): ["#1E2A44", "#0F182C"],
    ("rain", True): ["#3F5F82", "#2A415C"],
    ("rain", False): ["#1B2440", "#0E1526"],
    ("snow", True): ["#A9D6F5", "#6FA6D9"],
    ("snow", False): ["#3E4E72", "#232E4A"],
    ("thunder", True): ["#37414F", "#1F2631"],
    ("thunder", False): ["#2A2E3E", "#171A24"],
}

GLASS_LIGHT = ft.Colors.with_opacity(0.55, "#FFFFFF")
GLASS_DARK = ft.Colors.with_opacity(0.10, "#FFFFFF")
GLASS_BORDER_LIGHT = ft.Colors.with_opacity(0.40, "#FFFFFF")
GLASS_BORDER_DARK = ft.Colors.with_opacity(0.18, "#FFFFFF")

_ON_LIGHT = "#0B1F3F"
_ON_DARK = "#F5F9FF"


def gradient(group: str, is_day: bool) -> list[str]:
    return _GRADIENTS.get((group, bool(is_day)), _GRADIENTS[("clear", True)])


def on_color(light: bool) -> str:
    return _ON_LIGHT if light else _ON_DARK


def muted(light: bool):
    return ft.Colors.with_opacity(0.72, on_color(light))


def icon_tint(light: bool):
    return ft.Colors.with_opacity(0.95, on_color(light))


def glass(light: bool):
    return GLASS_LIGHT if light else GLASS_DARK


def glass_border(light: bool):
    return GLASS_BORDER_LIGHT if light else GLASS_BORDER_DARK
