import unittest

import app


class WeatherAppTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_page_shows_city_search(self):
        response = self.client.get("/weather")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'name="city"', response.data)
        self.assertIn(b"How's the sky?", response.data)

    def test_page_has_everything_the_script_needs(self):
        page = self.client.get("/weather").get_data(as_text=True)

        self.assertIn('src="/static/weather.js"', page)
        for hook in ("form", "error", "status", "result"):
            self.assertIn(f"data-weather-{hook}", page)
        for field in (
            "city",
            "local_time",
            "icon",
            "temperature",
            "condition",
            "feels_like",
            "humidity",
            "wind_speed",
            "precipitation",
        ):
            self.assertIn(f'data-field="{field}"', page)

    def test_script_is_served(self):
        with self.client.get("/static/weather.js") as response:
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"api.open-meteo.com", response.data)

    def test_page_says_who_receives_the_search(self):
        response = self.client.get("/weather")

        self.assertIn(b"contacts Open-Meteo directly", response.data)

    def test_city_in_link_is_not_written_into_the_page(self):
        response = self.client.get("/weather?city=<script>x</script>")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"<script>x", response.data)


if __name__ == "__main__":
    unittest.main()
