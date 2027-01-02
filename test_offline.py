import json
import re
import unittest

import app
from exercises import EXERCISES, plan_entries, workout_slug


class OfflineTests(unittest.TestCase):
    def setUp(self):
        app.app.config["TESTING"] = True
        self.client = app.app.test_client()
        response = self.client.get("/service-worker.js")
        self.assertEqual(response.status_code, 200)
        self.assertIn("javascript", response.content_type)
        self.assertEqual(response.headers["Cache-Control"], "no-cache")
        script = response.get_data(as_text=True)
        self.settings = json.loads(re.search(r"names } = (\{.*\});", script)[1])

    def test_everything_saved_can_be_downloaded(self):
        saved = self.settings
        for url in (saved["home"], saved["fallback"], *saved["files"], *saved["pages"].values()):
            with self.subTest(url=url), self.client.get(url) as response:
                self.assertEqual(response.status_code, 200)

    def test_every_exercise_and_workout_link_is_saved(self):
        for exercise in EXERCISES:
            page = self.client.get(self.settings["pages"][exercise["id"]]).data
            self.assertIn(f"<title>{exercise['name']} —".encode(), page)
            for entry in plan_entries(exercise["id"]):
                slug = workout_slug(entry["workout"])
                # The saved page must be the same as the one the link opens.
                saved = self.settings["pages"].get(f"{exercise['id']}/{slug}", self.settings["pages"][exercise["id"]])
                linked = self.client.get("/", query_string={"exercise": exercise["name"], "workout": slug}).data
                self.assertEqual(self.client.get(saved).data, linked)

    def test_every_file_the_guide_uses_is_saved(self):
        page = self.client.get("/?exercise=plank").get_data(as_text=True)
        used = set(re.findall(r'(?:src|href)="(/static/[^"]+)"', page))
        with self.client.get("/static/gym.css") as response:
            css = response.get_data(as_text=True)
        used |= {f"/static/{path}" for path in re.findall(r'url\("([^"]+)"\)', css)}
        self.assertLessEqual(used, set(self.settings["files"]))
        self.assertNotIn("https://", css)

    def test_nicknames_can_be_searched_offline(self):
        self.assertEqual(self.settings["names"]["rdl"], "romanian-deadlift")

    def test_app_can_be_installed(self):
        with self.client.get("/static/manifest.json") as response:
            manifest = json.loads(response.data)
        self.assertEqual(manifest["name"], "Gym Form Guide")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual({"192x192", "512x512"}, {icon["sizes"] for icon in manifest["icons"]})
        for icon in manifest["icons"]:
            with self.client.get(f"/static/{icon['src']}") as response:
                self.assertEqual(response.data[:4], b"\x89PNG")
                width = int.from_bytes(response.data[16:20], "big")
                self.assertEqual(icon["sizes"], f"{width}x{width}")

    def test_install_card_can_be_brought_back(self):
        for url in ("/", "/?exercise=zzz"):
            page = self.client.get(url).data
            self.assertIn(b"data-install-show", page)
            self.assertIn(b"data-install hidden", page)
        self.assertNotIn(b"data-install-show", self.client.get("/?exercise=plank").data)


if __name__ == "__main__":
    unittest.main()
