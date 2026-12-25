import unittest
from unittest.mock import Mock, patch

import requests

import app


SAMPLE_WEATHER = {
    "city": "New York, United States",
    "temperature": 5,
    "feels_like": 2,
    "humidity": 60,
    "precipitation": 0.0,
    "wind_speed": 12,
    "condition": "Clear sky",
    "icon": "☀️",
    "local_time": "2026-12-25T08:00",
}


class WeatherAppTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()
        app.weather_cache.clear()

    def test_home_page_shows_city_search(self):
        response = self.client.get("/weather")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'name="city"', response.data)
        self.assertIn(b"How's the sky?", response.data)

    @patch("app.requests.get")
    def test_city_search_displays_current_conditions(self, get):
        geocoding_response = Mock()
        geocoding_response.json.return_value = {
            "results": [
                {
                    "name": "London",
                    "admin1": "England",
                    "country": "United Kingdom",
                    "latitude": 51.5,
                    "longitude": -0.1,
                }
            ]
        }
        weather_response = Mock()
        weather_response.json.return_value = {
            "current": {
                "temperature_2m": 16.4,
                "relative_humidity_2m": 60,
                "apparent_temperature": 15.8,
                "precipitation": 0,
                "weather_code": 2,
                "wind_speed_10m": 12,
                "time": "2026-06-01T12:00",
            }
        }
        get.side_effect = [geocoding_response, weather_response]

        response = self.client.post("/weather", data={"city": " London "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"London, England, United Kingdom", response.data)
        self.assertIn(b"16", response.data)
        self.assertIn("Partly cloudy".encode(), response.data)
        self.assertEqual(get.call_count, 2)

    @patch("app.requests.get")
    def test_unknown_city_shows_message_without_fetching_forecast(self, get):
        geocoding_response = Mock()
        geocoding_response.json.return_value = {"results": []}
        get.return_value = geocoding_response

        response = self.client.post("/weather", data={"city": "Not a real place"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"We couldn&#39;t find", response.data)
        get.assert_called_once()

    @patch("app.get_current_weather", return_value=SAMPLE_WEATHER)
    def test_repeat_search_reuses_the_recent_result(self, get_weather):
        self.client.post("/weather", data={"city": "New York"})
        response = self.client.post("/weather", data={"city": "  new   YORK "})

        self.assertIn(b"New York, United States", response.data)
        get_weather.assert_called_once()

    @patch("app.time.monotonic")
    @patch("app.get_current_weather", return_value=SAMPLE_WEATHER)
    def test_saved_result_expires(self, get_weather, monotonic):
        for now in (1000, 1000 + app.WEATHER_CACHE_SECONDS):
            monotonic.return_value = now
            self.client.post("/weather", data={"city": "New York"})

        self.assertEqual(get_weather.call_count, 2)

    @patch("app.get_current_weather", return_value=SAMPLE_WEATHER)
    def test_saved_results_stay_within_the_size_limit(self, get_weather):
        with patch("app.WEATHER_CACHE_MAX_CITIES", 2):
            for city in ("a", "b", "c"):
                app.get_cached_weather(city)
                self.assertLessEqual(len(app.weather_cache), 2)

    @patch("app.requests.get")
    def test_usage_limit_is_explained_logged_and_not_saved(self, get):
        limited = requests.Response()
        limited.status_code = 429
        limited.url = "https://api.open-meteo.com/v1/forecast?name=Secretville"
        limited._content = b'{"error":true,"reason":"Limit exceeded"}'
        get.return_value = limited

        with self.assertLogs(app.app.logger, "WARNING") as logs:
            response = self.client.post("/weather", data={"city": "Secretville"})

        self.assertIn(b"usage limit", response.data)
        self.assertIn("HTTP 429 from api.open-meteo.com", logs.output[0])
        self.assertIn("Limit exceeded", logs.output[0])
        self.assertNotIn("Secretville", logs.output[0])
        self.assertEqual(app.weather_cache, {})

    @patch("app.requests.get", side_effect=requests.Timeout)
    def test_weather_service_timeout_shows_recoverable_error(self, get):
        with self.assertLogs(app.app.logger, "WARNING") as logs:
            response = self.client.post("/weather", data={"city": "London"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"temporarily unavailable", response.data)
        self.assertIn("Timeout", logs.output[0])

    def test_empty_city_is_rejected(self):
        response = self.client.post("/weather", data={"city": "   "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter a city", response.data)
