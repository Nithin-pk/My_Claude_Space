import re
from difflib import SequenceMatcher
from typing import Any

# Each exercise needs a matching diagram in templates/exercises/<id>.html.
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


SUGGESTION_CUTOFF = 0.65


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def searchable_names(exercise: dict[str, Any]) -> set[str]:
    return {normalize(name) for name in (exercise["name"], *exercise["aliases"])}


def find_exercise(query: str) -> dict[str, Any] | None:
    normalized_query = normalize(query)
    for exercise in EXERCISES:
        if normalized_query in searchable_names(exercise):
            return exercise
    return None


def suggest_exercises(query: str, limit: int = 3) -> list[dict[str, Any]]:
    """Return likely matches for a misspelled or partial name, best first."""
    normalized_query = normalize(query)
    query_words = set(normalized_query.split())
    if not query_words:
        return []

    scored = []
    for exercise in EXERCISES:
        names = searchable_names(exercise)
        score = max(
            SequenceMatcher(None, normalized_query, name).ratio() for name in names
        )
        is_partial_name = any(query_words <= set(name.split()) for name in names)
        if is_partial_name or score >= SUGGESTION_CUTOFF:
            scored.append((score, exercise))

    scored.sort(key=lambda match: match[0], reverse=True)
    return [exercise for _, exercise in scored[:limit]]
