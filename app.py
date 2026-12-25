import time
from typing import Any
from urllib.parse import urlsplit

import requests
from flask import Flask, redirect, render_template, request, url_for

from exercises import EXERCISES, find_exercise, suggest_exercises

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CACHE_SECONDS = 10 * 60
WEATHER_CACHE_MAX_CITIES = 200
# Maps a city search to (time saved, weather). Each server process has its own copy.
weather_cache: dict[str, tuple[float, dict[str, Any]]] = {}

WEATHER_CONDITIONS = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Drizzle", "🌦️"),
    55: ("Heavy drizzle", "🌧️"),
    56: ("Freezing drizzle", "🌧️"),
    57: ("Heavy freezing drizzle", "🌧️"),
    61: ("Light rain", "🌦️"),
    63: ("Rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Freezing rain", "🌧️"),
    67: ("Heavy freezing rain", "🌧️"),
    71: ("Light snow", "🌨️"),
    73: ("Snow", "🌨️"),
    75: ("Heavy snow", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Light rain showers", "🌦️"),
    81: ("Rain showers", "🌧️"),
    82: ("Heavy rain showers", "🌧️"),
    85: ("Snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}


def fetch_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise ValueError("The weather service returned an unexpected response.")
    return data


def get_current_weather(city: str) -> dict[str, Any] | None:
    locations = fetch_json(
        GEOCODING_URL,
        {"name": city, "count": 1, "language": "en", "format": "json"},
    ).get("results", [])
    if not isinstance(locations, list) or not locations:
        return None

    location = locations[0]
    if not isinstance(location, dict):
        raise ValueError("The location service returned an unexpected response.")

    latitude = location.get("latitude")
    longitude = location.get("longitude")
    if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
        raise ValueError("The location service did not return valid coordinates.")

    weather_data = fetch_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation,weather_code,wind_speed_10m"
            ),
            "timezone": "auto",
        },
    )
    current = weather_data.get("current")
    if not isinstance(current, dict):
        raise ValueError("The weather service did not return current conditions.")

    required_fields = {
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "weather_code",
        "wind_speed_10m",
        "time",
    }
    if not required_fields.issubset(current):
        raise ValueError("The weather service returned incomplete current conditions.")

    code = int(current["weather_code"])
    condition, icon = WEATHER_CONDITIONS.get(code, ("Current conditions", "🌡️"))
    location_parts = [location.get("name"), location.get("admin1"), location.get("country")]
    location_name = ", ".join(
        str(part) for part in location_parts if isinstance(part, str) and part
    )

    return {
        "city": location_name or city,
        "temperature": round(float(current["temperature_2m"])),
        "feels_like": round(float(current["apparent_temperature"])),
        "humidity": round(float(current["relative_humidity_2m"])),
        "precipitation": float(current["precipitation"]),
        "wind_speed": round(float(current["wind_speed_10m"])),
        "condition": condition,
        "icon": icon,
        "local_time": str(current["time"]),
    }


def get_cached_weather(city: str) -> dict[str, Any] | None:
    """Reuse recent results so repeat searches don't use up the service's limit."""
    key = " ".join(city.casefold().split())
    now = time.monotonic()
    saved = weather_cache.get(key)
    if saved and now - saved[0] < WEATHER_CACHE_SECONDS:
        return saved[1]

    weather = get_current_weather(city)
    if weather is not None:
        weather_cache.pop(key, None)
        if len(weather_cache) >= WEATHER_CACHE_MAX_CITIES:
            weather_cache.clear()
        weather_cache[key] = (now, weather)
    return weather


def log_weather_error(error: requests.RequestException) -> None:
    # The full URL is left out because it contains what the visitor searched for.
    response = error.response
    if response is None:
        app.logger.warning("Weather request failed: %s", type(error).__name__)
    else:
        app.logger.warning(
            "Weather request failed: HTTP %s from %s: %r",
            response.status_code,
            urlsplit(response.url).hostname,
            response.text[:200],
        )


@app.route("/weather", methods=["GET", "POST"])
def weather_page():
    city = ""
    weather = None
    error = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if not city:
            error = "Enter a city to see its weather."
        elif len(city) > 100:
            error = "City names must be 100 characters or fewer."
        else:
            try:
                weather = get_cached_weather(city)
                if weather is None:
                    error = f"We couldn't find “{city}”. Check the spelling and try again."
            except requests.RequestException as exc:
                log_weather_error(exc)
                if exc.response is not None and exc.response.status_code == 429:
                    error = "The free weather service has reached its usage limit. Please try again later."
                else:
                    error = "Weather data is temporarily unavailable. Please try again shortly."
            except (TypeError, ValueError) as exc:
                app.logger.warning("Weather data could not be read: %s", type(exc).__name__)
                error = "We couldn't read the weather data. Please try again shortly."

    return render_template("weather.html", city=city, weather=weather, error=error)


@app.route("/", methods=["GET", "POST"])
def gym():
    query = (
        request.form.get("exercise", "")
        if request.method == "POST"
        else request.args.get("exercise", "")
    )
    query = query.strip()
    exercise = None
    suggestions = []
    error = None

    if query:
        if len(query) > 100:
            error = "Exercise names must be 100 characters or fewer."
        else:
            exercise = find_exercise(query)
            if exercise is None:
                error = f"“{query}” isn’t in the guide yet."
                suggestions = suggest_exercises(query)
                if not suggestions:
                    error += " Try one of the supported exercises."
    elif request.method == "POST":
        error = "Enter an exercise name to see its guide."

    return render_template(
        "gym.html",
        query=query,
        exercise=exercise,
        error=error,
        suggestions=suggestions,
        exercises=EXERCISES,
    )


@app.route("/gym")
def old_gym_url():
    """Keep links to the guide's previous address working."""
    return redirect(url_for("gym", exercise=request.args.get("exercise")))


if __name__ == "__main__":
    app.run()
