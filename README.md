# Flet Weather App

A modern, professionally designed cross-platform weather application built with **Python** and **Flet**.
One codebase runs on **Windows / macOS / Linux (desktop)**, **iOS / Android (mobile)** and **web browsers**.

> Data is powered by the free [Open-Meteo](https://open-meteo.com) API — no API key required.
> Open-Meteo data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Features

- **Current conditions** — temperature, feels-like, condition, sunrise/sunset, and an AQI badge
- **24 h + 7-day forecast** — hourly strip, daily list with min/max temperature bars
- **Interactive charts** — 24 h temperature line chart and precipitation bar chart
- **City search** — debounced search over the whole world (Open-Meteo Geocoding)
- **Saved places** — keep a list of favourite locations, with live mini conditions
- **My location** — GPS geolocation via `flet-geolocator` (permission-aware)
- **Settings** — light/dark/system theme, °C/°F, wind speed units, precipitation units, air quality toggle
- **Responsive UI** — bottom navigation on phones, side navigation rail on desktop
- **Dynamic design** — gradient backgrounds keyed to weather + time of day, glassmorphism cards, Material 3
- **Caching** — in-memory TTL cache (5 min) and persisted preferences via `page.client_storage`

## Requirements

- Python **3.10+** (tested on 3.14)
- Platform tooling only needed when building native bundles (Android SDK, Xcode, etc.)

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Run

| Target   | Command                        |
|----------|--------------------------------|
| Desktop  | `python app.py`                |
| Web      | `flet run app.py --web`        |
| Web (port) | `flet run app.py --web --port 8080` |
| Mobile preview | open the repo in the **Flet** app / `flet run --device` |

`flet run app.py` is equivalent to `python app.py` and uses the Flet CLI runner.

## Build & package

```powershell
flet build windows      # Windows .exe
flet build macos        # macOS .app
flet build linux        # Linux .deb/.rpm
flet build apk          # Android .apk   (location permission enabled)
flet build ipa          # iOS            (location usage string configured)
```

Location permissions/entitlements are already configured in `pyproject.toml` under `[tool.flet]`.

### iOS (no Mac? use GitHub Actions)

`flet build ipa` requires a Mac with Xcode. Without one, this repo includes
[`.github/workflows/build-ios.yml`](.github/workflows/build-ios.yml) which builds the `.ipa` on a
free GitHub Actions **macOS runner** and uploads it as a downloadable artifact:

1. Push this project to a GitHub repository (run `git init`, `git add .`, `git commit`, then create a repo on GitHub and `git push`).
2. Go to **Actions → Build iOS IPA → Run workflow**.
3. When the job finishes, download the **flet-weather-ipa** artifact and extract `flet-ipa.zip`.
4. Sideload the `.ipa` onto your iPhone with **Sideloadly / AltStore / Impactor** (sign with your free Apple ID — expires every 7 days, max 3 apps per Apple ID).

## Project structure

```
app.py                  Entry point (flet.run)
main.py                 App bootstrap: theme, resize handling, first load
core/
  models.py             Pydantic models: Location, Current, Daily, AirQuality, WeatherBundle
  weather_codes.py      WMO weather code -> label / icon / gradient group
  controller.py         AppController: state + async actions + shell/nav
  services/
    api_client.py       Async JSON client (httpx) with retries
    cache.py            In-memory TTL cache
    geocoding.py        City search + reverse geocoding (Open-Meteo + BigDataCloud)
    forecast.py         Current/hourly/daily forecast (Open-Meteo)
    air_quality.py      US AQI air quality (Open-Meteo)
    preferences.py      Persisted settings + saved locations
ui/
  theme.py              Material 3 seed theme
  palette.py            Condition/time-of-day gradients + glass tokens
  widgets.py            Glass cards, metric tiles, temp bars, header, screen scaffold
  views/                home, forecast, search, places, settings
tests/                  pytest unit tests
```

## Configuration

- **Default city** on first launch: GPS location (falls back to Accra, Ghana).
- **Units** and **theme** are remembered across sessions.
- No secrets or API keys to manage.

## Attribution

Developed by **Devallix**.

Copyright © Devallix 2026. All rights reserved.

Weather & geocoding data © Open-Meteo.com (CC BY 4.0). Reverse geocoding via BigDataCloud.
