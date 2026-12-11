# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A single-file Flask app (`app.py` + `templates/index.html`) that shows the current temperature for a city, using the free Open-Meteo geocoding and forecast APIs (no API key). No tests, linter or build step exist.

## Commands

The virtualenv lives in `appenv/` (Python 3.14); don't edit or commit it.

```bash
source appenv/bin/activate
pip install -r requirements.txt   # flask, requests
python app.py                     # dev server with debug=True on http://127.0.0.1:5000
# or: flask --app app run --debug
```

Quick checks against the running server:
- `http://127.0.0.1:5000/?city=Tokyo` — HTML page
- `http://127.0.0.1:5000/api/temperature?city=Tokyo` — JSON

## Architecture

- **Request flow:** `geocode(city)` → coordinates → `get_current_weather(city)` calls the forecast API with `current=...` fields and returns one flat dict (place info + temperature, feels_like, humidity, wind, units, condition text, observed time, and the place's current local time as `local_time`/`local_date`/`local_datetime`/`utc_offset_seconds`, computed from the API's `utc_offset_seconds`). Both routes (`/` and `/api/temperature`) use this dict; the template reads its keys directly, so renaming a key means updating `templates/index.html` too.
- **Errors:** `WeatherError` means a user-facing problem (city not found) → HTML shows the message (200) / JSON returns 404. `requests.RequestException` means the upstream API failed → 502 in both routes.
- **Units:** temperature and wind units come from the API's `current_units`, not hard-coded; the code assumes Celsius (Open-Meteo's default) for `temperature_hue` and the template's snowman threshold (`temperature < 10`).
- **Theming:** `temperature_hue()` maps −20…40 °C to an HSL hue (210 blue → 5 red), passed to the template as `hue` and used as the `--hue` CSS variable that drives the whole palette, in both light and dark modes. Error pages use a fixed hue of 200.
- **Weather conditions:** `WEATHER_CODES` maps WMO weather codes to text; unknown codes show "Unknown".
- All CSS and the inline snowman SVG are inside `templates/index.html`; there is no static folder. The only JS is a small inline script at the end that keeps "Local time" ticking every second from `utc_offset_seconds` (passed as `data-offset`); the server-rendered time is the no-JS fallback.
