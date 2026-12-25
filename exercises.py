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
        "volume": {
            "sets": "3",
            "reps": "8–12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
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
        "volume": {
            "sets": "3",
            "reps": "10–15",
            "rest": "60 sec",
            "progress": "When you can do every set of 15 with good form, move up to slightly heavier dumbbells.",
        },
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
        "volume": {
            "sets": "3",
            "reps": "10–20",
            "rest": "60 sec",
            "progress": "When 20 reps feel easy, slow down the lowering part or hold a dumbbell at your chest.",
        },
        "safety": "Use a comfortable range of motion and stop if you feel sharp pain or lose balance.",
    },
    {
        "id": "dumbbell-shoulder-press",
        "name": "Dumbbell Shoulder Press",
        "aliases": (
            "shoulder press",
            "overhead press",
            "dumbbell overhead press",
            "standing shoulder press",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Shoulders · Triceps · Upper chest",
        "description": "A standing press that moves the dumbbells from shoulder level to overhead.",
        "steps": (
            (
                "Set your stance",
                "Stand with feet about hip-width apart. Bring the dumbbells up beside your shoulders with your elbows bent and slightly in front of your body.",
            ),
            (
                "Brace your body",
                "Gently tighten your stomach and keep your ribs down. Keep your wrists straight and stacked over your elbows.",
            ),
            (
                "Press overhead",
                "Breathe out and press the weights up until your arms are nearly straight. Keep them over your shoulders without letting them collide.",
            ),
            (
                "Lower with control",
                "Breathe in and bring the dumbbells back to shoulder level at a steady pace.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8–12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Start light. If you have to lean back to finish a rep, use less weight. Stop if you feel sharp pain.",
    },
    {
        "id": "bent-over-dumbbell-row",
        "name": "Bent-Over Dumbbell Row",
        "aliases": (
            "bent over row",
            "bent over rows",
            "dumbbell row",
            "dumbbell bent over row",
            "row",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Upper back · Lats · Biceps",
        "description": "A pulling exercise that works the back while you hold a steady forward lean.",
        "steps": (
            (
                "Hinge forward",
                "Stand with feet about hip-width apart and knees softly bent. Push your hips back and lean forward, keeping your back straight.",
            ),
            (
                "Let your arms hang",
                "Hold the dumbbells below your shoulders with palms facing each other. Look at the floor a little way ahead so your neck stays in line with your back.",
            ),
            (
                "Pull your elbows back",
                "Breathe out and pull the weights toward your lower ribs. Keep your elbows close to your body and your torso still.",
            ),
            (
                "Lower slowly",
                "Breathe in and straighten your arms with control, without rounding your back.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8–12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Keep your back straight throughout. Use less weight if your back rounds or you need to swing, and stop if you feel sharp pain.",
    },
    {
        "id": "bodyweight-lunge",
        "name": "Bodyweight Lunge",
        "aliases": (
            "lunge",
            "lunges",
            "forward lunge",
            "bodyweight lunges",
        ),
        "equipment": "None",
        "targets": "Quadriceps · Glutes · Hamstrings",
        "description": "A forward step and controlled lower that trains one leg at a time.",
        "steps": (
            (
                "Stand tall",
                "Stand with feet about hip-width apart and hands on your hips. Look straight ahead.",
            ),
            (
                "Step forward",
                "Take a comfortable step forward and plant your whole front foot. Let your back heel lift off the floor.",
            ),
            (
                "Lower straight down",
                "Breathe in and bend both knees to about 90 degrees, or as low as is comfortable. Keep your front knee in line with your toes.",
            ),
            (
                "Push back to standing",
                "Breathe out, push through your front foot and step back to the start. Repeat, then switch legs.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8–12 each leg",
            "rest": "60–90 sec",
            "progress": "When 12 reps on each leg feel steady, hold a light dumbbell in each hand.",
        },
        "safety": "Hold a wall or chair if you need help balancing. Take a smaller range of motion if it is uncomfortable, and stop if you feel sharp pain.",
    },
    {
        "id": "barbell-deadlift",
        "name": "Barbell Deadlift",
        "aliases": (
            "deadlift",
            "deadlifts",
            "barbell deadlifts",
            "conventional deadlift",
        ),
        "equipment": "Barbell · Weight plates",
        "targets": "Glutes · Hamstrings · Back",
        "description": "A full-body lift that brings a barbell from the floor to standing.",
        "steps": (
            (
                "Set up over the bar",
                "Stand with feet about hip-width apart and the bar over the middle of your feet, close to your shins.",
            ),
            (
                "Grip and brace",
                "Push your hips back and bend your knees to grip the bar just outside your legs. Straighten your back, breathe in and tighten your stomach.",
            ),
            (
                "Stand up with the bar",
                "Push the floor away, keeping the bar close to your legs. Let your hips and shoulders rise together, and breathe out as you finish the lift.",
            ),
            (
                "Stand tall, then lower",
                "Finish upright without leaning back. Push your hips back first, then bend your knees once the bar passes them, and return it to the floor with control.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "5–8",
            "rest": "2–3 min",
            "progress": "Add a small amount of weight only when every rep keeps a straight back. End the set as soon as your form slips.",
        },
        "safety": "Learn the movement with a light bar, ideally with a trainer. Use less weight if your back rounds, and stop if you feel sharp pain.",
    },
    {
        "id": "push-up",
        "name": "Push-Up",
        "aliases": (
            "push up",
            "push ups",
            "pushup",
            "pushups",
            "press up",
            "press ups",
        ),
        "equipment": "None",
        "targets": "Chest · Shoulders · Triceps · Core",
        "description": "A bodyweight press that also trains your core to hold a straight line.",
        "steps": (
            (
                "Set your hands",
                "Place your hands on the floor slightly wider than your shoulders, with your fingers pointing forward.",
            ),
            (
                "Make a straight line",
                "Step your feet back and tighten your stomach and glutes, so your body is straight from head to heels.",
            ),
            (
                "Lower your chest",
                "Breathe in and bend your elbows to lower your chest close to the floor. Let your elbows angle back rather than straight out.",
            ),
            (
                "Push back up",
                "Breathe out and push the floor away until your arms are nearly straight, keeping your body in one line.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "5–15",
            "rest": "60–90 sec",
            "progress": "When 15 feel easy, slow down the lowering part or raise your feet on a low, stable step.",
        },
        "safety": "Make it easier by putting your hands on a sturdy bench or your knees on the floor. Stop if you feel sharp pain in your wrists, shoulders or back.",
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
