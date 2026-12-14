"""
Current Temperature - a small Flask app.

Uses the free, open-source Open-Meteo APIs (no API key needed):
  - Geocoding: https://geocoding-api.open-meteo.com/v1/search
  - Forecast:  https://api.open-meteo.com/v1/forecast
"""

from datetime import datetime, timedelta, timezone

from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_CITY = "London"
TIMEOUT = 10  # seconds

# WMO weather interpretation codes used by Open-Meteo
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Freezing drizzle", 57: "Heavy freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Freezing rain", 67: "Heavy freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Violent showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm with hail",
}


class WeatherError(Exception):
    """Raised when the city can't be found or the API fails."""


def geocode(city: str) -> dict:
    """Turn a city name into coordinates."""
    resp = requests.get(
        GEOCODE_URL,
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        raise WeatherError(f'No place called "{city}" was found. Check the spelling and try again.')
    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_current_weather(city: str) -> dict:
    """Fetch the current temperature and conditions for a city."""
    place = geocode(city)
    resp = requests.get(
        FORECAST_URL,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                       "wind_speed_10m,weather_code",
            "timezone": "auto",
        },
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    current = data["current"]
    units = data["current_units"]
    # Current wall-clock time at the place, from the UTC offset the API reports
    # for it (timezone=auto). Unlike current["time"], this isn't rounded to 15 min.
    utc_offset = data.get("utc_offset_seconds", 0)
    local_now = datetime.now(timezone.utc) + timedelta(seconds=utc_offset)

    return {
        **place,
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "wind_unit": units["wind_speed_10m"],
        "unit": units["temperature_2m"],
        "condition": WEATHER_CODES.get(current["weather_code"], "Unknown"),
        "observed_at": current["time"].replace("T", " "),
        "timezone": data.get("timezone_abbreviation", ""),
        "local_time": local_now.strftime("%H:%M:%S"),
        "local_date": local_now.strftime("%a %d %b"),
        "local_datetime": local_now.strftime("%Y-%m-%dT%H:%M:%S"),
        "utc_offset_seconds": utc_offset,
        "greeting": greeting_for_hour(local_now.hour),
    }


def greeting_for_hour(hour: int) -> str:
    """Greeting for a local hour (0-23). Keep in sync with greetingFor() in index.html."""
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


def temperature_hue(temp_c: float) -> int:
    """Map temperature to a colour hue: -20 °C = icy blue (210), 40 °C = hot red (5)."""
    t = max(-20.0, min(40.0, temp_c))
    return round(210 - (t + 20) / 60 * 205)


@app.route("/")
def index():
    city = request.args.get("city", DEFAULT_CITY).strip() or DEFAULT_CITY
    try:
        weather = get_current_weather(city)
        hue = temperature_hue(weather["temperature"])
        return render_template("index.html", weather=weather, hue=hue, city=city, error=None)
    except WeatherError as e:
        return render_template("index.html", weather=None, hue=200, city=city, error=str(e))
    except requests.RequestException:
        msg = "The weather service couldn't be reached. Check your internet connection and refresh."
        return render_template("index.html", weather=None, hue=200, city=city, error=msg), 502


@app.route("/api/temperature")
def api_temperature():
    """JSON endpoint, e.g. /api/temperature?city=Tokyo"""
    city = request.args.get("city", DEFAULT_CITY)
    try:
        return jsonify(get_current_weather(city))
    except WeatherError as e:
        return jsonify({"error": str(e)}), 404
    except requests.RequestException:
        return jsonify({"error": "Weather service unavailable"}), 502


if __name__ == "__main__":
    app.run(debug=True)
