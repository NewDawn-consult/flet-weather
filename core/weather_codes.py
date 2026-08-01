from __future__ import annotations

from dataclasses import dataclass

_CONDITIONS: dict[int, tuple[str, str, str]] = {
    # code: (label, day icon name, gradient group)
    0: ("Clear sky", "WB_SUNNY", "clear"),
    1: ("Mainly clear", "WB_SUNNY", "clear"),
    2: ("Partly cloudy", "WB_CLOUDY", "partly_cloudy"),
    3: ("Overcast", "CLOUD", "cloudy"),
    45: ("Fog", "FOGGY", "fog"),
    48: ("Rime fog", "FOGGY", "fog"),
    51: ("Light drizzle", "GRAIN", "drizzle"),
    53: ("Drizzle", "GRAIN", "drizzle"),
    55: ("Dense drizzle", "GRAIN", "drizzle"),
    56: ("Freezing drizzle", "GRAIN", "drizzle"),
    57: ("Freezing drizzle", "GRAIN", "drizzle"),
    61: ("Light rain", "WATER_DROP", "rain"),
    63: ("Rain", "WATER_DROP", "rain"),
    65: ("Heavy rain", "WATER_DROP", "rain"),
    66: ("Freezing rain", "WATER_DROP", "rain"),
    67: ("Freezing rain", "WATER_DROP", "rain"),
    71: ("Light snow", "AC_UNIT", "snow"),
    73: ("Snow", "AC_UNIT", "snow"),
    75: ("Heavy snow", "AC_UNIT", "snow"),
    77: ("Snow grains", "AC_UNIT", "snow"),
    80: ("Light showers", "WATER_DROP", "rain"),
    81: ("Showers", "WATER_DROP", "rain"),
    82: ("Violent showers", "WATER_DROP", "rain"),
    85: ("Snow showers", "AC_UNIT", "snow"),
    86: ("Heavy snow showers", "AC_UNIT", "snow"),
    95: ("Thunderstorm", "THUNDERSTORM", "thunder"),
    96: ("Storm with hail", "THUNDERSTORM", "thunder"),
    99: ("Storm with heavy hail", "THUNDERSTORM", "thunder"),
}

_NIGHT_ICONS = {"WB_SUNNY": "NIGHTS_STAY", "WB_CLOUDY": "NIGHTS_STAY"}


@dataclass(frozen=True)
class Condition:
    code: int
    label: str
    icon: str
    icon_night: str
    group: str


def condition_for(code: int) -> Condition:
    entry = _CONDITIONS.get(int(code))
    if entry is None:
        return Condition(int(code), "Unknown", "CLOUD", "CLOUD", "cloudy")
    label, icon, group = entry
    return Condition(int(code), label, icon, _NIGHT_ICONS.get(icon, icon), group)
