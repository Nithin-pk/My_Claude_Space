import re
import unittest

import app
from exercises import (
    EXERCISES,
    EXERCISES_BY_ID,
    WORKOUT_PLAN,
    rest_seconds,
    searchable_names,
    set_tracker,
    suggest_exercises,
)
from front_views import FRONT_VIEWS
from muscles import LABELS, MUSCLES, SHAPES


class GymGuideTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_gym_page_shows_supported_exercises(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dumbbell Bench Press", response.data)
        self.assertIn(b"Bodyweight Squat", response.data)

    def test_bench_press_search_shows_visual_and_form_steps(self):
        response = self.client.post("/", data={"exercise": "dumbbell bench press"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"aria-label=\"Side view of a person on a bench", response.data)
        self.assertIn(b"Lower with control", response.data)
        self.assertIn(b"Press back up", response.data)

    def test_alias_is_normalized(self):
        response = self.client.post("/", data={"exercise": "  BENCH-PRESS "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dumbbell Bench Press", response.data)
        self.assertNotIn("isn’t in the guide yet".encode(), response.data)

    def test_unknown_exercise_is_not_guessed(self):
        response = self.client.post("/", data={"exercise": "unlisted cable machine"})

        self.assertEqual(response.status_code, 200)
        self.assertIn("isn’t in the guide yet".encode(), response.data)
        self.assertNotIn(b"aria-label=\"Side view of a person on a bench", response.data)

    def test_typo_suggests_the_closest_exercise(self):
        response = self.client.post("/", data={"exercise": "dumbell bench pres"})

        self.assertIn(b"Did you mean", response.data)
        self.assertEqual(
            suggest_exercises("dumbell bench pres")[0]["id"], "dumbbell-bench-press"
        )

    def test_partial_name_is_suggested(self):
        self.assertEqual(
            [item["id"] for item in suggest_exercises("curl")],
            ["dumbbell-biceps-curl", "hammer-curl"],
        )

    def test_unrelated_or_symbol_only_search_has_no_suggestions(self):
        for query in ("unlisted cable machine", "!!!"):
            with self.subTest(query=query):
                response = self.client.post("/", data={"exercise": query})
                self.assertEqual(response.status_code, 200)
                self.assertNotIn(b"Did you mean", response.data)

    def test_search_text_is_escaped(self):
        response = self.client.post("/", data={"exercise": "<script>x</script>"})

        self.assertNotIn(b"<script>x", response.data)

    def test_common_names_find_the_right_exercise(self):
        for query, name in (
            ("shoulder press", b"<h2>Dumbbell Shoulder Press</h2>"),
            ("bent-over row", b"<h2>Bent-Over Dumbbell Row</h2>"),
            ("Lunges", b"<h2>Bodyweight Lunge</h2>"),
            ("deadlift", b"<h2>Barbell Deadlift</h2>"),
            ("push-ups", b"<h2>Push-Up</h2>"),
            ("pushup", b"<h2>Push-Up</h2>"),
        ):
            with self.subTest(query=query):
                response = self.client.post("/", data={"exercise": query})
                self.assertIn(name, response.data)

    def test_search_names_belong_to_only_one_exercise(self):
        names = [name for item in EXERCISES for name in searchable_names(item)]

        self.assertEqual(len(names), len(set(names)))

    def test_every_exercise_shows_sets_reps_and_rest(self):
        for exercise in EXERCISES:
            with self.subTest(exercise=exercise["id"]):
                response = self.client.get("/", query_string={"exercise": exercise["name"]})
                page = response.get_data(as_text=True)
                for key in ("sets", "reps", "rest"):
                    self.assertIn(f"<dd>{exercise['volume'][key]}</dd>", page)
                self.assertIn(exercise["volume"]["progress"], page)

    def test_home_page_lists_every_exercise(self):
        page = self.client.get("/").get_data(as_text=True)

        for exercise in EXERCISES:
            self.assertIn(f'<span class="plan-name">{exercise["name"]}', page)

    def test_workout_plan_is_complete_and_matches_the_guides(self):
        self.assertEqual(
            [(name, len(items)) for name, items in WORKOUT_PLAN],
            [
                ("Warm-Up", 5),
                ("Upper Body", 7),
                ("Lower Body", 7),
                ("Full Body and Core", 7),
                ("Hybrid Exercises", 10),
                ("Cool-Down", 5),
            ],
        )
        for _, items in WORKOUT_PLAN:
            for exercise_id, amount, weight in items:
                if weight == "Light":
                    continue
                with self.subTest(exercise=exercise_id):
                    volume = EXERCISES_BY_ID[exercise_id]["volume"]
                    self.assertEqual(amount, f"{volume['sets']} × {volume['reps']}")

    def test_guide_shows_each_place_in_the_plan(self):
        page = self.client.get("/?exercise=goblet+squat").get_data(as_text=True)

        self.assertIn("<strong>Lower Body</strong> 3 × 12", page)
        self.assertIn("<strong>Full Body and Core</strong> 2 × 12 · Light", page)

    def test_apostrophes_do_not_matter_in_search(self):
        for query in ("farmer's walk", "Farmer’s Walk", "farmers walk"):
            with self.subTest(query=query):
                page = self.client.get("/", query_string={"exercise": query}).get_data(as_text=True)
                self.assertIn("<h2>Farmer’s Walk</h2>", page)

    def test_every_listed_exercise_can_be_ticked_off(self):
        page = self.client.get("/").get_data(as_text=True)
        keys = re.findall(r'data-tick="([^"]+)"', page)

        self.assertEqual(len(keys), 46)
        self.assertEqual(len(set(keys)), 46)
        self.assertIn('data-tick="lower-body/goblet-squat" data-sets="3"', page)
        self.assertIn('data-tick="full-body-and-core/goblet-squat" data-sets="2"', page)

    def test_guide_tracks_sets_for_the_chosen_workout(self):
        for workout, key, sets in (
            ("full-body-and-core", "full-body-and-core/goblet-squat", 2),
            ("lower-body", "lower-body/goblet-squat", 3),
            ("not-a-workout", "lower-body/goblet-squat", 3),
        ):
            with self.subTest(workout=workout):
                response = self.client.get(f"/?exercise=goblet+squat&workout={workout}")
                page = response.get_data(as_text=True)
                self.assertIn(f'data-tracker="{key}"', page)
                self.assertEqual(page.count("data-set="), sets)

    def test_exercise_outside_the_plan_can_be_tracked(self):
        tracker = set_tracker(EXERCISES_BY_ID["push-up"])

        self.assertEqual(tracker, {"key": "more/push-up", "sets": 3, "rest": 60})

    def test_rest_times_become_seconds(self):
        self.assertEqual(
            [rest_seconds(rest) for rest in ("90 sec", "60–90 sec", "2–3 min")], [90, 60, 120]
        )

    def test_hybrid_exercises_are_found_by_common_names(self):
        for query, name in (
            ("man makers", "Man Maker"),
            ("thrusters", "Thruster"),
            ("alt plank row", "Alternating Plank Row"),
            ("dead lift", "Barbell Deadlift"),
            ("clean & jerk", "Clean and Jerk"),
            ("sit ups", "Sit-Up"),
        ):
            with self.subTest(query=query):
                page = self.client.get("/", query_string={"exercise": query}).get_data(as_text=True)
                self.assertIn(f"<h2>{name}</h2>", page)

    def test_warm_ups_and_stretches_are_found_by_common_names(self):
        for query, name in (
            ("high knees", "March in Place"),
            ("jumping jacks", "Jumping Jack"),
            ("leg swings", "Leg Swing"),
            ("hamstring stretch", "Standing Forward Fold"),
            ("child's pose", "Child’s Pose"),
            ("cobra", "Cobra Stretch"),
        ):
            with self.subTest(query=query):
                page = self.client.get("/", query_string={"exercise": query}).get_data(as_text=True)
                self.assertIn(f"<h2>{name}</h2>", page)

    def test_stretch_pages_talk_about_stretching(self):
        stretch = self.client.get("/?exercise=cobra").get_data(as_text=True)
        warm_up = self.client.get("/?exercise=arm+circles").get_data(as_text=True)

        self.assertIn("<strong>Main stretch</strong>", stretch)
        self.assertNotIn("Main muscles", stretch)
        self.assertIn("gentle pull", stretch)
        self.assertIn("<strong>Main muscles</strong>", warm_up)
        self.assertIn("not tired", warm_up)

    def test_app_is_named_gym_form_guide(self):
        self.assertIn(b"<title>Gym Form Guide</title>", self.client.get("/").data)
        page = self.client.get("/?exercise=thruster").get_data(as_text=True)
        self.assertIn("<title>Thruster — Gym Form Guide</title>", page)

    def test_every_exercise_highlights_and_names_its_muscles(self):
        self.assertEqual(set(MUSCLES), set(EXERCISES_BY_ID))
        for exercise in EXERCISES:
            page = self.client.get("/", query_string={"exercise": exercise["name"]}).get_data(as_text=True)
            self.assertNotIn("[[", page)
            main, helping = MUSCLES[exercise["id"]]
            for muscles, css in ((main, "fig-muscle"), (helping, "fig-muscle fig-muscle-helping")):
                for muscle in muscles:
                    with self.subTest(exercise=exercise["id"], muscle=muscle):
                        self.assertIn(LABELS[muscle], page)
                        shapes = [part[muscle] for part in SHAPES.values() if muscle in part]
                        self.assertTrue(
                            any(
                                f'class="{css}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"' in page
                                for cx, cy, rx, ry in shapes
                            )
                        )

    def test_every_exercise_has_a_diagram_and_steps(self):
        for exercise in EXERCISES:
            with self.subTest(exercise=exercise["id"]):
                response = self.client.get("/", query_string={"exercise": exercise["name"]})
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"<svg", response.data)
                self.assertIn(b"data-motion-demo", response.data)
                self.assertIn(b"data-motion-toggle", response.data)
                for title, _ in exercise["steps"]:
                    self.assertIn(title.encode(), response.data)

    def test_every_exercise_has_a_front_view(self):
        for exercise in EXERCISES:
            with self.subTest(exercise=exercise["id"]):
                page = self.client.get("/", query_string={"exercise": exercise["name"]}).get_data(as_text=True)
                captions = re.findall(r"<figcaption>([^<]+)", page)
                self.assertTrue({"Front view", "View from the front", "View from the feet"} & {c.strip() for c in captions}, captions)
                self.assertNotIn("[[", page)

    def test_front_views_match_their_side_views(self):
        for exercise_id, front in FRONT_VIEWS.items():
            with self.subTest(exercise=exercise_id):
                page = self.client.get("/", query_string={"exercise": exercise_id.replace("-", " ")}).get_data(as_text=True)
                self.assertIn("Side view</figcaption>", page)
                self.assertNotIn("Side view", front["label"])
                # Each figure needs its own animation names, or one would move like the other.
                names = re.findall(r"@keyframes ([\w-]+)", page)
                self.assertEqual(len(names), len(set(names)))
                self.assertEqual("Main muscles show in the side view" in page, front["main_hidden"])

    def test_empty_exercise_search_shows_validation_message(self):
        response = self.client.post("/", data={"exercise": "  "})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Enter an exercise name", response.data)

    def test_old_gym_url_redirects_with_the_search(self):
        response = self.client.get("/gym?exercise=bench+press")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.location, "/?exercise=bench+press")
        self.assertEqual(self.client.get("/gym?endpoint=x").location, "/")

    def test_visits_are_counted_by_page_without_the_search_text(self):
        def visit(url):
            page = self.client.get(url).get_data(as_text=True)
            self.assertIn("/static/visits.js", page)
            self.assertIn("GoatCounter", page)
            return re.search(r'data-visit-path="([^"]*)"\s+data-visit-title="([^"]*)"', page).groups()

        self.assertEqual(visit("/"), ("/", "Home"))
        self.assertEqual(visit("/?exercise=my+private+words"), ("/", "Home"))
        self.assertEqual(visit("/weather?city=Chennai"), ("/weather", "Weather"))
        for exercise in EXERCISES:
            path, title = visit("/?exercise=" + exercise["id"].replace("-", " "))
            self.assertEqual(title, exercise["name"])
            self.assertEqual(visit(path), (path, title))

    def test_gym_and_weather_pages_link_to_each_other(self):
        self.assertIn(b'href="/weather"', self.client.get("/").data)
        self.assertIn(b'class="gym-link" href="/"', self.client.get("/weather").data)


if __name__ == "__main__":
    unittest.main()
