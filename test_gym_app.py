import unittest

import app


class GymGuideTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_gym_page_shows_supported_exercises(self):
        response = self.client.get("/gym")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dumbbell Bench Press", response.data)
        self.assertIn(b"Bodyweight Squat", response.data)

    def test_bench_press_search_shows_visual_and_form_steps(self):
        response = self.client.post("/gym", data={"exercise": "dumbbell bench press"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"aria-label=\"Side view of a person on a bench", response.data)
        self.assertIn(b"Lower with control", response.data)
        self.assertIn(b"Press back up", response.data)

    def test_alias_is_normalized(self):
        response = self.client.post("/gym", data={"exercise": "  BENCH-PRESS "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dumbbell Bench Press", response.data)
        self.assertNotIn("isn’t in the guide yet".encode(), response.data)

    def test_unknown_exercise_is_not_guessed(self):
        response = self.client.post("/gym", data={"exercise": "unlisted cable machine"})

        self.assertEqual(response.status_code, 200)
        self.assertIn("isn’t in the guide yet".encode(), response.data)
        self.assertNotIn(b"aria-label=\"Side view of a person on a bench", response.data)

    def test_empty_exercise_search_shows_validation_message(self):
        response = self.client.post("/gym", data={"exercise": "  "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter an exercise name", response.data)

    def test_weather_home_page_remains_available_with_gym_navigation(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'href="/gym"', response.data)


if __name__ == "__main__":
    unittest.main()
