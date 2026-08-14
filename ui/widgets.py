from __future__ import annotations

from datetime import datetime

import flet as ft

from core.weather_codes import condition_for
from ui import palette
from ui.theme import ACCENT, ACCENT_ALT

ELLIPSIS = ft.TextOverflow.ELLIPSIS


def fmt_int(value) -> str:
    try:
        return str(int(round(float(value))))
    except (TypeError, ValueError):
        return "—"


def fmt_temp(value) -> str:
    return f"{fmt_int(value)}°"


def fmt_float(value, decimals: int = 1) -> str:
    try:
        return f"{float(value):.{decimals}f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return "—"


def fmt_hour(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return iso or "—"
    hour = dt.hour % 12 or 12
    suffix = "am" if dt.hour < 12 else "pm"
    return f"{hour} {suffix}"


def fmt_weekday(iso_date: str, is_today: bool = False) -> str:
    try:
        dt = datetime.fromisoformat(iso_date)
    except (TypeError, ValueError):
        return iso_date or "—"
    if is_today:
        return "Today"
    return dt.strftime("%a")


def compass(degrees: float) -> str:
    try:
        value = float(degrees) % 360
    except (TypeError, ValueError):
        return "—"
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return directions[int((value + 22.5) // 45) % 8]


def uv_band(value) -> str:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "Low"
    if value < 3:
        return "Low"
    if value < 6:
        return "Moderate"
    if value < 8:
        return "High"
    if value < 11:
        return "Very high"
    return "Extreme"


def flag_emoji(country_code: str) -> str:
    if not country_code or len(country_code) != 2:
        return ""
    return "".join(chr(127397 + ord(ch.upper())) for ch in country_code)


def condition_icon(code: int, is_day: bool = True, size: int = 32, color: str = "#FFFFFF") -> ft.Icon:
    info = condition_for(code)
    name = info.icon if is_day else info.icon_night
    return ft.Icon(getattr(ft.Icons, name, ft.Icons.CLOUD), size=size, color=color)


def current_group(controller, fallback: tuple[str, int] = ("clear", 1)) -> tuple[str, int]:
    bundle = getattr(controller, "bundle", None)
    if bundle is None or bundle.current is None:
        return fallback
    info = condition_for(bundle.current.weather_code)
    return info.group, int(bundle.current.is_day)


def visible_scrollbar() -> ft.Scrollbar:
    """Scrollbar config that keeps the thumb visible whenever content overflows."""
    return ft.Scrollbar(
        thumb_visibility=True,
        track_visibility=True,
        thickness=4,
        radius=2,
        interactive=True,
    )


def screen(controller, header, body_controls: list, group: str = "clear", is_day: int = 1) -> ft.Container:
    """Full-bleed gradient screen with a centered, width-capped scroll body."""
    light = controller.light
    colors = palette.gradient(group, bool(is_day))
    inner = ft.Column(controls=body_controls, spacing=16)
    box = ft.Container(content=inner, width=controller.content_width)
    row = ft.Row(
        controls=[box],
        alignment=ft.MainAxisAlignment.CENTER,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )
    controls = [header, row] if header is not None else [row]
    list_view = ft.ListView(
        expand=True,
        spacing=8,
        padding=ft.Padding(left=16, top=10, right=16, bottom=24),
        scroll=visible_scrollbar(),
        controls=controls,
    )
    return ft.Container(
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(0, -1),
            end=ft.Alignment(0, 1),
            colors=colors,
        ),
        content=list_view,
    )


def glass(controller, content, padding=14, radius=20, on_click=None) -> ft.Container:
    light = controller.light
    return ft.Container(
        content=content,
        padding=padding,
        border_radius=radius,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(0, -1),
            end=ft.Alignment(0, 1),
            colors=palette.glass_gradient(light),
        ),
        border=ft.Border.all(1, palette.glass_border(light)),
        ink=True,
        on_click=on_click,
        animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
    )


def location_header(controller, subtitle: str | None = None) -> ft.Row:
    light = controller.light
    on = palette.on_color(light)
    loc = controller.location
    title = loc.display if loc else "Select a city"
    if subtitle is None:
        bundle = getattr(controller, "bundle", None)
        if bundle is not None:
            info = condition_for(bundle.current.weather_code)
            subtitle = f"{info.label} · Feels like {fmt_temp(bundle.current.apparent_temperature)}"
        else:
            subtitle = "Fetching forecast…"
    return ft.Row(
        controls=[
            ft.Column(
                spacing=2,
                expand=True,
                controls=[
                    ft.Text(title, size=20, weight=ft.FontWeight.W_700, color=on, max_lines=1, overflow=ELLIPSIS),
                    ft.Text(subtitle, size=12.5, color=palette.muted(light), max_lines=1, overflow=ELLIPSIS),
                ],
            ),
            ft.IconButton(
                ft.Icons.MY_LOCATION,
                icon_color=on,
                tooltip="Use my location",
                on_click=lambda _e: controller.page.run_task(controller.use_my_location),
            ),
            ft.IconButton(
                ft.Icons.REFRESH,
                icon_color=on,
                tooltip="Refresh",
                on_click=lambda _e: controller.page.run_task(controller.refresh),
            ),
        ]
    )


def loading_screen(controller, message: str = "Fetching forecast…") -> ft.Container:
    light = controller.light
    group, day = current_group(controller)
    spinner = ft.Column(
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=14,
        controls=[
            ft.ProgressRing(width=44, height=44, stroke_width=4, color=palette.on_color(light)),
            ft.Text(message, size=14, color=palette.muted(light)),
        ],
    )
    return screen(controller, location_header(controller), [spinner], group, day)


def empty_screen(controller, message: str, action: ft.Control | None = None) -> ft.Container:
    light = controller.light
    group, day = current_group(controller)
    controls = [
        ft.Icon(ft.Icons.CLOUD_OFF, size=48, color=palette.muted(light)),
        ft.Text(message, size=14, color=palette.muted(light), text_align=ft.TextAlign.CENTER),
    ]
    if action is not None:
        controls.append(action)
    box = ft.Column(
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=14,
        controls=controls,
    )
    return screen(controller, location_header(controller), [box], group, day)


def metric_tile(controller, icon: str, label: str, value: str, sub: str = "", accent: str = ACCENT) -> ft.Container:
    light = controller.light
    return glass(
        controller,
        ft.Column(
            spacing=6,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Icon(icon, size=16, color=accent),
                        ft.Text(label.upper(), size=11, weight=ft.FontWeight.W_600, color=palette.muted(light)),
                    ],
                ),
                ft.Text(value, size=22, weight=ft.FontWeight.W_700, color=palette.on_color(light)),
                ft.Text(sub, size=11, color=palette.muted(light), max_lines=1, overflow=ELLIPSIS),
            ],
        ),
        padding=14,
        radius=20,
    )


def section_title(controller, text: str, icon: str | None = None) -> ft.Row:
    light = controller.light
    controls = []
    if icon:
        controls.append(ft.Icon(icon, size=18, color=palette.on_color(light)))
    controls.append(ft.Text(text, size=16, weight=ft.FontWeight.W_700, color=palette.on_color(light)))
    return ft.Row(spacing=8, controls=controls)


def temp_range_bar(controller, tmin, tmax, week_min, week_max, width: int = 130) -> ft.Stack:
    light = controller.light
    try:
        lo, hi = float(week_min), float(week_max)
        low, high = float(tmin), float(tmax)
    except (TypeError, ValueError):
        lo, hi, low, high = 0.0, 30.0, 10.0, 20.0
    span = max(hi - lo, 1.0)
    left = int(width * (low - lo) / span)
    bar_width = max(int(width * (high - low) / span), 8)
    track = ft.Container(
        width=width,
        height=6,
        border_radius=3,
        bgcolor=ft.Colors.with_opacity(0.22, palette.on_color(light)),
    )
    fill = ft.Container(
        width=bar_width,
        height=6,
        border_radius=3,
        gradient=ft.LinearGradient(colors=[ACCENT, ACCENT_ALT]),
    )
    return ft.Stack(controls=[track, ft.Container(left=left, content=fill)])
