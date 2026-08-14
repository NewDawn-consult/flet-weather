from __future__ import annotations

import flet as ft

_GRADIENTS: dict[tuple[str, bool], list[str]] = {
    ("clear", True): ["#6FA8FF", "#5A7EF0", "#4356C9"],
    ("clear", False): ["#232B5E", "#1A1F4A", "#12162E"],
    ("partly_cloudy", True): ["#7FA8F5", "#5E7FEA", "#3E52B8"],
    ("partly_cloudy", False): ["#2C3470", "#222A56", "#171C3C"],
    ("cloudy", True): ["#93A7C8", "#7085A8", "#4B5C7A"],
    ("cloudy", False): ["#39445E", "#2B3448", "#1B2130"],
    ("fog", True): ["#B9C4D2", "#93A1B4", "#647084"],
    ("fog", False): ["#4E5A70", "#394455", "#252C3B"],
    ("drizzle", True): ["#6C96BE", "#4A6F96", "#2E4866"],
    ("drizzle", False): ["#283552", "#1B2540", "#0F1628"],
    ("rain", True): ["#4A6E97", "#34506E", "#1E3348"],
    ("rain", False): ["#242E4E", "#192139", "#0E1426"],
    ("snow", True): ["#B7DBF7", "#8CB8E2", "#5E8AB5"],
    ("snow", False): ["#46587E", "#354566", "#222C47"],
    ("thunder", True): ["#465266", "#2F3A50", "#1A2230"],
    ("thunder", False): ["#343A50", "#23283A", "#131622"],
}

GLASS_LIGHT = ft.Colors.with_opacity(0.60, "#FFFFFF")
GLASS_DARK = ft.Colors.with_opacity(0.14, "#FFFFFF")
GLASS_BORDER_LIGHT = ft.Colors.with_opacity(0.40, "#FFFFFF")
GLASS_BORDER_DARK = ft.Colors.with_opacity(0.20, "#FFFFFF")

_GLASS_TOP_LIGHT = ft.Colors.with_opacity(0.62, "#FFFFFF")
_GLASS_BOTTOM_LIGHT = ft.Colors.with_opacity(0.24, "#FFFFFF")
_GLASS_TOP_DARK = ft.Colors.with_opacity(0.16, "#FFFFFF")
_GLASS_BOTTOM_DARK = ft.Colors.with_opacity(0.04, "#FFFFFF")

_ON_LIGHT = "#0B1F3F"
_ON_DARK = "#F5F9FF"


def gradient(group: str, is_day: bool) -> list[str]:
    return _GRADIENTS.get((group, bool(is_day)), _GRADIENTS[("clear", True)])


def glass_gradient(light: bool) -> list[str]:
    if light:
        return [_GLASS_TOP_LIGHT, _GLASS_BOTTOM_LIGHT]
    return [_GLASS_TOP_DARK, _GLASS_BOTTOM_DARK]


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
