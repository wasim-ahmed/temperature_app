# Current Temperature

A small Flask web app that shows the current temperature, weather conditions and local time for any city in the world. The page's colour changes with the temperature, from icy blue when it's cold to hot red when it's warm, and a snowman appears when it's below 10 °C.

Weather data comes from [Open-Meteo](https://open-meteo.com/), a free, open-source API, so **no API key is needed**.

![Screenshot of the app greeting "Good morning" and showing the temperature and live local time in London](docs/screenshot.png)

## Features

- Search for any city by name
- Current temperature, "feels like" temperature, humidity, wind speed and conditions (clear, rain, snow and so on)
- A live clock showing the city's current local time and date, which ticks every second
- A greeting ("Good morning", "Good afternoon" or "Good evening") based on the city's local time
- Background colour that follows the temperature, in both light and dark mode
- A JSON API endpoint for use in scripts or other apps
- Clear error messages for unknown cities or when the weather service can't be reached

## Requirements

- Python 3.10 or newer
- An internet connection (the app calls the Open-Meteo API)

## Getting started

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/temperature_app.git
cd temperature_app

# 2. Create and activate a virtual environment
python3 -m venv appenv
source appenv/bin/activate        # On Windows: appenv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Usage

### Web page

| URL | Shows |
|-----|-------|
| `/` | Weather for the default city (London) |
| `/?city=Tokyo` | Weather for Tokyo |

### JSON API

```
GET /api/temperature?city=<city name>
```

Example:

```bash
curl "http://127.0.0.1:5000/api/temperature?city=London"
```

```json
{
  "name": "London",
  "country": "United Kingdom",
  "latitude": 51.50853,
  "longitude": -0.12574,
  "temperature": 12.3,
  "feels_like": 9.0,
  "unit": "°C",
  "humidity": 73,
  "wind_speed": 18.0,
  "wind_unit": "km/h",
  "condition": "Overcast",
  "observed_at": "2026-12-10 13:00",
  "timezone": "GMT",
  "local_time": "13:07:42",
  "local_date": "Thu 10 Dec",
  "local_datetime": "2026-12-10T13:07:42",
  "utc_offset_seconds": 0,
  "greeting": "Good afternoon"
}
```

`observed_at` is when the weather was last measured; Open-Meteo rounds it to 15 minutes. The `local_*` fields give the city's current time when you make the request, and `utc_offset_seconds` is the city's offset from UTC. `greeting` is "Good morning" from 5:00 to 11:59, "Good afternoon" from 12:00 to 16:59 and "Good evening" otherwise, in the city's local time.

| Status | Meaning |
|--------|---------|
| `200` | Success |
| `404` | City not found (`{"error": "..."}`) |
| `502` | The weather service couldn't be reached |

## Project structure

```
temperature_app/
├── app.py              # Flask app: routes, Open-Meteo calls, temperature colour
├── templates/
│   └── index.html      # The web page (HTML, CSS, snowman SVG and live-clock script)
├── docs/
│   └── screenshot.png  # Screenshot used in this README
└── requirements.txt    # Python dependencies (Flask, requests)
```

## How it works

1. The city name is turned into coordinates with the [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api).
2. Those coordinates are sent to the [Open-Meteo Forecast API](https://open-meteo.com/en/docs) to get the current weather.
3. The temperature is mapped to a colour hue (−20 °C = blue, 40 °C = red), which sets the page's whole colour scheme.
4. The city's local time is worked out from the UTC offset the Forecast API returns. The server puts it in the page, then a small inline script keeps it ticking every second in the city's time zone. Without JavaScript, the page shows the time from when it loaded.

## Notes

- `python app.py` starts Flask's development server with debug mode on. Don't use it in production; use a WSGI server such as [Gunicorn](https://gunicorn.org/) instead, for example `gunicorn app:app`.
- The `appenv/` virtual environment is not meant to be committed. It contains its own `.gitignore`, so Git ignores it automatically.

## Credits

Weather data by [Open-Meteo.com](https://open-meteo.com/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
