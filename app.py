import re
from typing import Any

import requests
from flask import Flask, render_template, request

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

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

EXERCISES = (
    {
        "id": "dumbbell-bench-press",
        "name": "Dumbbell Bench Press",
        "aliases": ("dumbbell bench press", "dumbbell press", "bench press"),
        "equipment": "Flat bench · Pair of dumbbells",
        "targets": "Chest · Shoulders · Triceps",
        "description": "A controlled chest press using a separate dumbbell in each hand.",
        "steps": (
            (
                "Set up your bench",
                "Sit on a flat bench with the dumbbells resting on your thighs. Lie back and guide the weights up to chest level. Use a spotter if the weights are heavy.",
            ),
            (
                "Find your starting position",
                "Plant your feet, gently draw your shoulder blades back, and hold the dumbbells above your chest. Keep your wrists straight and elbows softly bent.",
            ),
            (
                "Lower with control",
                "Breathe in as you bend your elbows and lower the weights toward either side of your chest. Keep your forearms roughly vertical.",
            ),
            (
                "Press back up",
                "Breathe out and press the weights up over your chest. Stop before locking your elbows, then repeat smoothly without letting the weights collide.",
            ),
        ),
        "safety": "Start light and use a spotter for challenging weights. Stop if you feel sharp pain.",
    },
    {
        "id": "dumbbell-biceps-curl",
        "name": "Dumbbell Biceps Curl",
        "aliases": ("dumbbell biceps curl", "biceps curl", "dumbbell curl"),
        "equipment": "Pair of dumbbells",
        "targets": "Biceps · Forearms",
        "description": "A standing curl that keeps the upper arms steady as the weights move.",
        "steps": (
            (
                "Stand tall",
                "Stand with feet about hip-width apart, a dumbbell in each hand, and palms facing forward. Keep your shoulders relaxed.",
            ),
            (
                "Curl the weights",
                "Breathe out and bend your elbows to bring the dumbbells toward your shoulders. Keep your upper arms close to your sides.",
            ),
            (
                "Pause briefly",
                "Pause near the top without shrugging or swinging your body.",
            ),
            (
                "Lower slowly",
                "Breathe in as you lower the dumbbells back to your sides with control. Keep a small bend in your elbows at the bottom.",
            ),
        ),
        "safety": "Choose a weight you can control without swinging. Stop if you feel sharp pain.",
    },
    {
        "id": "bodyweight-squat",
        "name": "Bodyweight Squat",
        "aliases": ("bodyweight squat", "bodyweight squats", "air squat", "squat"),
        "equipment": "None",
        "targets": "Quadriceps · Glutes · Core",
        "description": "A bodyweight lower-body movement performed at a comfortable depth.",
        "steps": (
            (
                "Set your stance",
                "Stand with feet around shoulder-width apart and toes turned out slightly. Keep your chest comfortable and gaze forward.",
            ),
            (
                "Sit down under control",
                "Bend your hips and knees as if sitting into a chair. Keep your knees tracking in the same direction as your toes.",
            ),
            (
                "Reach a comfortable depth",
                "Lower only as far as you can while keeping your heels grounded and balance steady. Your depth may vary.",
            ),
            (
                "Stand back up",
                "Press through your whole foot and straighten your hips and knees. Finish tall without forcefully locking your knees.",
            ),
        ),
        "safety": "Use a comfortable range of motion and stop if you feel sharp pain or lose balance.",
    },
)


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


@app.route("/", methods=["GET", "POST"])
def index():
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
                weather = get_current_weather(city)
                if weather is None:
                    error = f"We couldn't find “{city}”. Check the spelling and try again."
            except requests.RequestException:
                error = "Weather data is temporarily unavailable. Please try again shortly."
            except (TypeError, ValueError):
                error = "We couldn't read the weather data. Please try again shortly."

    return render_template("weather.html", city=city, weather=weather, error=error)


def find_exercise(query: str) -> dict[str, Any] | None:
    normalized_query = re.sub(r"[^a-z0-9]+", " ", query.lower()).strip()
    for exercise in EXERCISES:
        searchable_names = (exercise["name"], *exercise["aliases"])
        if any(
            normalized_query
            == re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
            for name in searchable_names
        ):
            return exercise
    return None


@app.route("/gym", methods=["GET", "POST"])
def gym():
    query = (
        request.form.get("exercise", "")
        if request.method == "POST"
        else request.args.get("exercise", "")
    )
    query = query.strip()
    exercise = None
    error = None

    if query:
        if len(query) > 100:
            error = "Exercise names must be 100 characters or fewer."
        else:
            exercise = find_exercise(query)
            if exercise is None:
                error = f"“{query}” isn’t in the guide yet. Try one of the supported exercises below."
    elif request.method == "POST":
        error = "Enter an exercise name to see its guide."

    return render_template(
        "gym.html",
        query=query,
        exercise=exercise,
        error=error,
        exercises=EXERCISES,
    )


if __name__ == "__main__":
    app.run()
