import unittest
from unittest.mock import Mock, patch

import requests

import app


class WeatherAppTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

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

    @patch("app.requests.get", side_effect=requests.Timeout)
    def test_weather_service_timeout_shows_recoverable_error(self, get):
        response = self.client.post("/weather", data={"city": "London"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"temporarily unavailable", response.data)

    def test_empty_city_is_rejected(self):
        response = self.client.post("/weather", data={"city": "   "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter a city", response.data)
