import re
from difflib import SequenceMatcher
from typing import Any

# Each exercise needs a diagram: a pose in diagrams.py or templates/exercises/<id>.html.
# An optional "kind" of "warm-up" or "stretch" changes the wording on its page.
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
            "reps": "12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Start light and use a spotter for challenging weights. Stop if you feel sharp pain.",
    },
    {
        "id": "dumbbell-biceps-curl",
        "name": "Dumbbell Biceps Curl",
        "aliases": ("dumbbell biceps curl", "biceps curl", "dumbbell curl", "bicep curl", "bicep curls", "biceps curls"),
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
            "sets": "2",
            "reps": "12",
            "rest": "60 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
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
            "deadlifts", "dead lift", "dead lifts",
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
    {
        "id": "lat-pulldown",
        "name": "Lat Pulldown",
        "aliases": (
            "lat pulldowns",
            "lat pull down",
            "cable pulldown",
        ),
        "equipment": "Lat pulldown machine",
        "targets": "Lats · Upper back · Biceps",
        "description": "A seated machine pull that works the back, and a good step toward pull-ups.",
        "steps": (
            (
                "Set up the seat",
                "Adjust the thigh pad so it holds your legs down. Take the bar slightly wider than your shoulders, then sit with your feet flat.",
            ),
            (
                "Lift your chest",
                "Sit tall with your arms reaching up. Lean back only slightly and pull your shoulders down, away from your ears.",
            ),
            (
                "Pull the bar down",
                "Breathe out and pull your elbows down until the bar reaches your upper chest.",
            ),
            (
                "Let it rise slowly",
                "Breathe in and straighten your arms with control. Don’t let the weight pull you off the seat.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "60–90 sec",
            "progress": "When you can do every set of 12 with good form, move up one weight setting.",
        },
        "safety": "Pull the bar to the front of your chest, never behind your neck. Stop if you feel sharp pain.",
    },
    {
        "id": "seated-dumbbell-shoulder-press",
        "name": "Seated Dumbbell Shoulder Press",
        "aliases": (
            "seated shoulder press",
            "seated dumbbell press",
            "seated overhead press",
        ),
        "equipment": "Upright bench · Pair of dumbbells",
        "targets": "Shoulders · Triceps",
        "description": "An overhead press with back support, which makes it easier to keep steady.",
        "steps": (
            (
                "Sit against the pad",
                "Set the bench upright. Sit with your back on the pad and your feet flat on the floor.",
            ),
            (
                "Raise the dumbbells",
                "Bring the dumbbells to shoulder level with your palms facing forward and your elbows slightly in front of your body.",
            ),
            (
                "Press overhead",
                "Breathe out and press the weights up until your arms are nearly straight, without letting them collide.",
            ),
            (
                "Lower with control",
                "Breathe in and bring the dumbbells back to shoulder level.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "10",
            "rest": "90 sec",
            "progress": "When you can do every set of 10 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Start light. If your lower back arches off the pad, use less weight. Stop if you feel sharp pain.",
    },
    {
        "id": "single-arm-dumbbell-row",
        "name": "Single-Arm Dumbbell Row",
        "aliases": (
            "single arm row",
            "one arm dumbbell row",
            "one arm row",
            "single arm dumbbell rows",
        ),
        "equipment": "Flat bench · One dumbbell",
        "targets": "Lats · Upper back · Biceps",
        "description": "A one-sided row with the bench supporting your body.",
        "steps": (
            (
                "Set up on the bench",
                "Put one knee and the same-side hand on the bench. Keep your other foot flat on the floor and your back flat.",
            ),
            (
                "Let your arm hang",
                "Hold the dumbbell below your shoulder with your palm facing the bench.",
            ),
            (
                "Pull toward your hip",
                "Breathe out and pull your elbow back toward your hip, without twisting your body.",
            ),
            (
                "Lower slowly",
                "Breathe in and straighten your arm. Finish the set, then switch sides.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "10",
            "rest": "60–90 sec",
            "progress": "When you can do every set of 10 on each side with good form, use a slightly heavier dumbbell.",
        },
        "safety": "Keep your back flat, and use less weight if you need to twist. Stop if you feel sharp pain.",
    },
    {
        "id": "cable-triceps-pushdown",
        "name": "Cable Triceps Pushdown",
        "aliases": (
            "triceps pushdown",
            "tricep pushdown",
            "cable tricep pushdown",
            "cable pushdown",
            "triceps pushdowns",
        ),
        "equipment": "Cable machine · Bar or rope",
        "targets": "Triceps",
        "description": "A cable exercise that works the back of the upper arms.",
        "steps": (
            (
                "Face the machine",
                "Set the cable above head height. Hold the bar or rope and stand with your feet about hip-width apart.",
            ),
            (
                "Tuck your elbows",
                "Bring your elbows to your sides and keep them there. Lean forward very slightly.",
            ),
            (
                "Push down",
                "Breathe out and straighten your elbows until your arms are nearly straight.",
            ),
            (
                "Return slowly",
                "Breathe in and let your forearms rise without your elbows moving forward.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "12",
            "rest": "60 sec",
            "progress": "When you can do every set of 12 with good form, move up one weight setting.",
        },
        "safety": "Use less weight if your shoulders roll forward or your elbows move. Stop if you feel sharp pain.",
    },
    {
        "id": "plank",
        "name": "Plank",
        "aliases": (
            "planks",
            "forearm plank",
            "front plank",
        ),
        "equipment": "None",
        "targets": "Core · Shoulders · Glutes",
        "description": "A hold that trains your core to keep your body straight.",
        "steps": (
            (
                "Set your forearms",
                "Lie face down with your elbows under your shoulders and your forearms on the floor.",
            ),
            (
                "Lift your body",
                "Tuck your toes under and raise your hips until you are straight from head to heels.",
            ),
            (
                "Hold and breathe",
                "Tighten your stomach and glutes. Look at the floor and keep breathing steadily.",
            ),
            (
                "Lower gently",
                "Bring your knees to the floor when the time is up, or as soon as your hips start to sag.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "30 sec",
            "rest": "60 sec",
            "progress": "When 30 seconds feels steady, add 5–10 seconds to each hold.",
            "reps_label": "Hold",
        },
        "safety": "For an easier version, keep your knees on the floor. Stop if you feel pain in your lower back or shoulders.",
    },
    {
        "id": "seated-leg-press",
        "name": "Seated Leg Press",
        "aliases": (
            "leg press",
            "leg press machine",
        ),
        "equipment": "Leg press machine",
        "targets": "Quadriceps · Glutes · Hamstrings",
        "description": "A machine exercise that works the legs while your back is supported.",
        "steps": (
            (
                "Adjust the seat",
                "Sit with your back and hips against the pads. Place your feet about hip-width apart on the plate.",
            ),
            (
                "Start with bent knees",
                "Set the seat so your knees start at about 90 degrees, without your lower back lifting off the pad.",
            ),
            (
                "Push the plate away",
                "Breathe out and push through your whole foot until your legs are nearly straight.",
            ),
            (
                "Return with control",
                "Breathe in and bend your knees slowly, without letting the weights slam down.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up one weight setting.",
        },
        "safety": "Don’t lock your knees at the end of the push. Shorten the movement if your lower back lifts off the pad. Stop if you feel sharp pain.",
    },
    {
        "id": "goblet-squat",
        "name": "Goblet Squat",
        "aliases": (
            "goblet squats",
            "light goblet squat",
            "dumbbell goblet squat",
        ),
        "equipment": "One dumbbell",
        "targets": "Quadriceps · Glutes · Core",
        "description": "A squat with one dumbbell held at the chest, which helps you stay upright.",
        "steps": (
            (
                "Hold the dumbbell",
                "Hold one dumbbell upright against your chest with both hands. Stand with your feet about shoulder-width apart.",
            ),
            (
                "Sit down",
                "Breathe in and bend your hips and knees, keeping the weight close to your chest.",
            ),
            (
                "Reach a comfortable depth",
                "Lower as far as you can with your heels down and your back straight.",
            ),
            (
                "Stand back up",
                "Breathe out and push through your whole foot to stand tall.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, use a slightly heavier dumbbell.",
        },
        "safety": "Use a lighter dumbbell if your back rounds or your heels lift. Stop if you feel sharp pain.",
    },
    {
        "id": "romanian-deadlift",
        "name": "Romanian Deadlift",
        "aliases": (
            "romanian deadlifts",
            "dumbbell romanian deadlift",
            "rdl",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Hamstrings · Glutes · Lower back",
        "description": "A hip hinge that works the back of the legs.",
        "steps": (
            (
                "Stand tall",
                "Hold the dumbbells in front of your thighs with your feet about hip-width apart and your knees slightly bent.",
            ),
            (
                "Push your hips back",
                "Breathe in and push your hips back, sliding the weights down close to your legs.",
            ),
            (
                "Stop at a stretch",
                "Lower until you feel a stretch behind your thighs, usually around the middle of your shins. Keep your back straight.",
            ),
            (
                "Stand back up",
                "Breathe out and push your hips forward to stand tall, without leaning back.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "10",
            "rest": "90 sec",
            "progress": "When you can do every set of 10 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Don’t lower further than you can with a straight back. Stop if you feel sharp pain.",
    },
    {
        "id": "reverse-lunge",
        "name": "Reverse Lunge",
        "aliases": (
            "reverse lunges",
            "backward lunge",
            "bodyweight reverse lunge",
        ),
        "equipment": "None",
        "targets": "Quadriceps · Glutes · Hamstrings",
        "description": "A lunge that steps backward, which many people find easier to balance.",
        "steps": (
            (
                "Stand tall",
                "Stand with your feet about hip-width apart and your hands on your hips.",
            ),
            (
                "Step back",
                "Take a comfortable step back and land on the ball of your back foot.",
            ),
            (
                "Lower straight down",
                "Breathe in and bend both knees to about 90 degrees, or as low as is comfortable.",
            ),
            (
                "Push back up",
                "Breathe out and push through your front foot to return to standing. Finish the reps, then switch legs.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "10 each leg",
            "rest": "60–90 sec",
            "progress": "When 10 reps on each leg feel steady, hold a light dumbbell in each hand.",
        },
        "safety": "Hold a wall or chair if you need help balancing. Stop if you feel sharp pain.",
    },
    {
        "id": "standing-calf-raise",
        "name": "Standing Calf Raise",
        "aliases": (
            "standing calf raises",
            "calf raise",
            "calf raises",
        ),
        "equipment": "None",
        "targets": "Calves",
        "description": "A simple rise onto the toes that works the lower legs.",
        "steps": (
            (
                "Stand tall",
                "Stand with your feet about hip-width apart, near a wall if you want help balancing.",
            ),
            (
                "Rise up",
                "Breathe out and lift your heels until you are on the balls of your feet.",
            ),
            (
                "Pause at the top",
                "Hold for a moment with your ankles straight, not rolling outward.",
            ),
            (
                "Lower slowly",
                "Breathe in and bring your heels back to the floor.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "15",
            "rest": "45–60 sec",
            "progress": "When 15 feel easy, hold dumbbells or do one leg at a time near a wall.",
        },
        "safety": "Keep a hand on a wall if you feel unsteady. Stop if you feel sharp pain in your calf or heel.",
    },
    {
        "id": "glute-bridge",
        "name": "Glute Bridge",
        "aliases": (
            "glute bridges",
            "hip bridge",
        ),
        "equipment": "None",
        "targets": "Glutes · Hamstrings · Core",
        "description": "A floor exercise that works the glutes without loading your back.",
        "steps": (
            (
                "Lie on your back",
                "Bend your knees and place your feet flat, about hip-width apart. Rest your arms by your sides.",
            ),
            (
                "Tighten your stomach",
                "Press your lower back gently toward the floor.",
            ),
            (
                "Lift your hips",
                "Breathe out and push through your heels until you are straight from shoulders to knees.",
            ),
            (
                "Lower slowly",
                "Breathe in and bring your hips down with control.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "60 sec",
            "progress": "When 12 feel easy, pause for 2 seconds at the top or rest a dumbbell across your hips.",
        },
        "safety": "Lift only as high as you can without arching your lower back. Stop if you feel sharp pain.",
    },
    {
        "id": "dead-bug",
        "name": "Dead Bug",
        "aliases": (
            "dead bugs",
            "deadbug",
        ),
        "equipment": "None",
        "targets": "Core",
        "description": "A slow core exercise that teaches you to keep your back steady as your arms and legs move.",
        "steps": (
            (
                "Set your position",
                "Lie on your back with your arms pointing up and your knees bent above your hips.",
            ),
            (
                "Press your back down",
                "Tighten your stomach so your lower back stays in contact with the floor.",
            ),
            (
                "Reach away",
                "Breathe out and slowly lower one arm overhead and the opposite leg toward the floor.",
            ),
            (
                "Return and switch",
                "Breathe in, come back to the start, then repeat with the other arm and leg.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "10 each side",
            "rest": "45–60 sec",
            "progress": "When 10 on each side feel easy, move more slowly or pause while your arm and leg are extended.",
        },
        "safety": "If your lower back lifts, don’t lower your leg as far. Stop if you feel sharp pain.",
    },
    {
        "id": "incline-dumbbell-chest-press",
        "name": "Incline Dumbbell Chest Press",
        "aliases": (
            "incline dumbbell press",
            "incline dumbbell bench press",
            "incline chest press",
            "incline bench press",
            "incline press",
        ),
        "equipment": "Incline bench · Pair of dumbbells",
        "targets": "Upper chest · Shoulders · Triceps",
        "description": "A chest press on a sloped bench that works the upper chest more.",
        "steps": (
            (
                "Set the bench",
                "Set the bench to about 30–45 degrees. Sit back with the dumbbells on your thighs, then bring them to your chest.",
            ),
            (
                "Find your starting position",
                "Keep your feet flat and your shoulder blades back. Hold the weights beside your upper chest.",
            ),
            (
                "Press up",
                "Breathe out and press the weights up until they are above your shoulders.",
            ),
            (
                "Lower with control",
                "Breathe in and bring the weights back beside your upper chest.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "90 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Start lighter than your flat bench press, and use a spotter for challenging weights. Stop if you feel sharp pain.",
    },
    {
        "id": "seated-cable-row",
        "name": "Seated Cable Row",
        "aliases": (
            "seated cable rows",
            "cable row",
            "seated row",
        ),
        "equipment": "Cable row machine",
        "targets": "Upper back · Lats · Biceps",
        "description": "A seated pull that works the middle of the back.",
        "steps": (
            (
                "Set up on the seat",
                "Place your feet on the platform with your knees slightly bent. Hold the handle and sit tall.",
            ),
            (
                "Start with your arms long",
                "Reach forward with your arms nearly straight and your back straight.",
            ),
            (
                "Pull to your stomach",
                "Breathe out and pull the handle in, keeping your elbows close to your body.",
            ),
            (
                "Reach forward slowly",
                "Breathe in and straighten your arms, without rounding your back.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "12",
            "rest": "60–90 sec",
            "progress": "When you can do every set of 12 with good form, move up one weight setting.",
        },
        "safety": "Use less weight if you need to rock back and forth. Stop if you feel sharp pain.",
    },
    {
        "id": "dumbbell-lateral-raise",
        "name": "Dumbbell Lateral Raise",
        "aliases": (
            "dumbbell lateral raises",
            "lateral raise",
            "lateral raises",
            "side raise",
            "side raises",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Side shoulders",
        "description": "A light raise to the sides that works the shoulders.",
        "steps": (
            (
                "Stand tall",
                "Hold the dumbbells by your sides with your palms facing in and your elbows softly bent.",
            ),
            (
                "Raise to the sides",
                "Breathe out and lift your arms out to the sides.",
            ),
            (
                "Stop at shoulder height",
                "Pause briefly when your hands are level with your shoulders.",
            ),
            (
                "Lower slowly",
                "Breathe in and bring the weights down with control.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "12",
            "rest": "60 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Use light weights. If you have to swing or shrug, go lighter. Stop if you feel sharp pain.",
    },
    {
        "id": "hammer-curl",
        "name": "Hammer Curl",
        "aliases": (
            "hammer curls",
            "dumbbell hammer curl",
            "dumbbell hammer curls",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Biceps · Forearms",
        "description": "A curl with palms facing in, which works the forearms more.",
        "steps": (
            (
                "Stand tall",
                "Hold the dumbbells by your sides with your palms facing each other.",
            ),
            (
                "Curl up",
                "Breathe out and bend your elbows to lift the weights, keeping your palms facing in.",
            ),
            (
                "Pause at the top",
                "Stop near your shoulders with your upper arms still.",
            ),
            (
                "Lower slowly",
                "Breathe in and straighten your arms with control.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "12",
            "rest": "60 sec",
            "progress": "When you can do every set of 12 with good form, move up to slightly heavier dumbbells.",
        },
        "safety": "Choose a weight you can lift without swinging. Stop if you feel sharp pain.",
    },
    {
        "id": "farmers-walk",
        "name": "Farmer’s Walk",
        "aliases": (
            "farmers walks",
            "farmer walk",
            "farmers carry",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Grip · Core · Upper back · Legs",
        "description": "A walk with a weight in each hand that trains your grip and posture.",
        "steps": (
            (
                "Pick up the weights",
                "Bend your hips and knees with a straight back to lift the dumbbells from the floor.",
            ),
            (
                "Stand tall",
                "Let the weights hang by your sides. Keep your shoulders back and your stomach tight.",
            ),
            (
                "Walk steadily",
                "Take short, even steps and keep breathing. Look ahead, not at the floor.",
            ),
            (
                "Set them down safely",
                "Stop, then bend your hips and knees to lower the weights.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "30 sec",
            "rest": "60–90 sec",
            "progress": "When 30 seconds feels steady, use slightly heavier dumbbells or walk 10 seconds longer.",
            "reps_label": "Time",
        },
        "safety": "Clear your path first. Put the weights down before your grip gives out, and stop if you feel sharp pain.",
    },
    {
        "id": "side-plank",
        "name": "Side Plank",
        "aliases": (
            "side planks",
            "side forearm plank",
        ),
        "equipment": "None",
        "targets": "Side core · Shoulders · Hips",
        "description": "A hold on one forearm that works the sides of your core.",
        "steps": (
            (
                "Lie on your side",
                "Place your elbow directly under your shoulder and stack your legs.",
            ),
            (
                "Lift your hips",
                "Raise your hips until your body is straight from head to feet.",
            ),
            (
                "Hold and breathe",
                "Keep your hips high and your top hand on your hip. Breathe steadily.",
            ),
            (
                "Lower and switch",
                "Lower your hips gently, then repeat on the other side.",
            ),
        ),
        "volume": {
            "sets": "2",
            "reps": "20 sec each side",
            "rest": "45–60 sec",
            "progress": "When 20 seconds feels steady, add 5 seconds to each hold.",
            "reps_label": "Hold",
        },
        "safety": "For an easier version, bend your knees and keep the lower one on the floor. Stop if your shoulder hurts.",
    },
    {
        "id": "man-maker",
        "name": "Man Maker",
        "aliases": (
            "man makers",
            "manmaker",
            "manmakers",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Chest · Upper back · Shoulders · Quadriceps · Core",
        "description": "A full-body sequence that joins a push-up, rows, a squat and a press into one rep.",
        "steps": (
            (
                "Push up",
                "Start in a high plank with your hands on the dumbbells and feet wide. Lower your chest, then push back up.",
            ),
            (
                "Row each side",
                "Pull one dumbbell to your ribs, lower it, then row the other. Keep your hips level.",
            ),
            (
                "Jump in and lift",
                "Jump your feet toward your hands. With a straight back, bring the dumbbells to your shoulders and stand up from the squat.",
            ),
            (
                "Press and return",
                "Press the dumbbells overhead, bring them down with control, then step or jump back to the plank.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "6",
            "rest": "90 sec",
            "progress": "When every set of 6 stays controlled, add 1–2 reps before using heavier dumbbells.",
        },
        "safety": "Use light dumbbells with flat sides that won’t roll. Step your feet instead of jumping to make it easier. Stop if you feel sharp pain.",
    },
    {
        "id": "push-press",
        "name": "Push Press",
        "aliases": (
            "push presses",
            "barbell push press",
        ),
        "equipment": "Barbell",
        "targets": "Shoulders · Triceps · Quadriceps · Glutes",
        "description": "An overhead press that uses a push from the legs to move the bar.",
        "steps": (
            (
                "Hold the bar at your shoulders",
                "Rest the bar across the front of your shoulders with your feet about hip-width apart. Tighten your stomach.",
            ),
            (
                "Dip",
                "Bend your knees slightly, keeping your chest up and heels down.",
            ),
            (
                "Drive and press",
                "Straighten your legs fast and use that push to press the bar overhead.",
            ),
            (
                "Lower with control",
                "Bring the bar back to your shoulders and bend your knees slightly to absorb it.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8",
            "rest": "90 sec",
            "progress": "Add a small amount of weight only when every rep looks the same.",
        },
        "safety": "Start with an empty bar. Don’t lean back to finish the press. Stop if you feel sharp pain.",
    },
    {
        "id": "thruster",
        "name": "Thruster",
        "aliases": (
            "thrusters",
            "barbell thruster",
            "barbell thrusters",
        ),
        "equipment": "Barbell",
        "targets": "Quadriceps · Glutes · Shoulders · Triceps",
        "description": "A front squat that flows straight into an overhead press.",
        "steps": (
            (
                "Hold the bar at your shoulders",
                "Rest the bar across the front of your shoulders with your elbows up and feet shoulder-width apart.",
            ),
            (
                "Squat down",
                "Breathe in and lower as far as you can with your heels down and chest up.",
            ),
            (
                "Drive up",
                "Push through your whole foot and stand up fast.",
            ),
            (
                "Press overhead",
                "As you reach the top, press the bar overhead and breathe out. Bring it back to your shoulders for the next rep.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "10",
            "rest": "90 sec",
            "progress": "Add a small amount of weight only when every rep looks the same.",
        },
        "safety": "Start with an empty bar or light dumbbells. End the set if your back rounds or your elbows drop. Stop if you feel sharp pain.",
    },
    {
        "id": "squat-clean",
        "name": "Squat Clean",
        "aliases": (
            "squat cleans",
            "clean",
            "full clean",
        ),
        "equipment": "Barbell · Weight plates",
        "targets": "Quadriceps · Glutes · Hamstrings · Upper back",
        "description": "A fast lift from the floor to the shoulders, caught in a full squat.",
        "steps": (
            (
                "Set up over the bar",
                "Stand with the bar over the middle of your feet. Grip it just outside your legs, back straight and chest up.",
            ),
            (
                "Pull from the floor",
                "Push the floor away, keeping the bar close. Once it passes your knees, stand up fast.",
            ),
            (
                "Catch in a squat",
                "Pull yourself under the bar, whip your elbows forward and catch it on your shoulders in a squat.",
            ),
            (
                "Stand up",
                "Keep your elbows high and stand tall, then lower the bar with control.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "5",
            "rest": "2 min",
            "progress": "Add a small amount of weight only when every rep looks the same.",
        },
        "safety": "Learn this lift with an empty bar and a coach first. Leave clear space around you, and stop if you feel sharp pain.",
    },
    {
        "id": "alternating-plank-row",
        "name": "Alternating Plank Row",
        "aliases": (
            "alt plank row",
            "alt plank rows",
            "alternating plank rows",
            "plank row",
            "renegade row",
            "renegade rows",
        ),
        "equipment": "Pair of dumbbells",
        "targets": "Upper back · Lats · Core · Biceps",
        "description": "A high plank with alternating rows that trains your back while your core stops you twisting.",
        "steps": (
            (
                "Set a high plank",
                "Hold a dumbbell in each hand under your shoulders. Place your feet wider than your hips.",
            ),
            (
                "Tighten your body",
                "Squeeze your stomach and glutes so you are straight from head to heels.",
            ),
            (
                "Row one side",
                "Breathe out and pull one dumbbell to your ribs without turning your hips.",
            ),
            (
                "Switch sides",
                "Lower it with control, then row with the other arm.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8 each side",
            "rest": "60–90 sec",
            "progress": "When 8 on each side feel steady, use slightly heavier dumbbells or bring your feet closer together.",
        },
        "safety": "Use dumbbells with flat sides that won’t roll. Drop your knees to the floor if your hips twist. Stop if you feel sharp pain.",
    },
    {
        "id": "clean-and-jerk",
        "name": "Clean and Jerk",
        "aliases": (
            "clean jerk",
            "clean and jerks",
            "barbell clean and jerk",
        ),
        "equipment": "Barbell · Weight plates",
        "targets": "Quadriceps · Glutes · Shoulders · Upper back",
        "description": "An Olympic lift that takes the bar from the floor to the shoulders, then overhead.",
        "steps": (
            (
                "Pull from the floor",
                "Start with the bar over the middle of your feet and your back straight. Lift it close to your legs, then stand up fast.",
            ),
            (
                "Catch at your shoulders",
                "Drop under the bar and catch it on the front of your shoulders with your elbows high.",
            ),
            (
                "Stand and get set",
                "Stand up fully, take a breath and tighten your stomach.",
            ),
            (
                "Jerk overhead",
                "Dip slightly, drive up with your legs and drop under the bar with straight arms. Stand tall before lowering it.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "5",
            "rest": "2 min",
            "progress": "Add a small amount of weight only when every rep looks the same.",
        },
        "safety": "Learn this lift with an empty bar and a coach first. Leave clear space around you, and stop if you feel sharp pain.",
    },
    {
        "id": "power-snatch",
        "name": "Power Snatch",
        "aliases": (
            "power snatches",
            "snatch",
            "barbell power snatch",
        ),
        "equipment": "Barbell · Weight plates",
        "targets": "Glutes · Hamstrings · Shoulders · Upper back",
        "description": "An Olympic lift that takes the bar from the floor to overhead in one movement.",
        "steps": (
            (
                "Set up with a wide grip",
                "Stand with the bar over the middle of your feet. Take a wide grip, with your back straight and chest up.",
            ),
            (
                "Pull from the floor",
                "Push the floor away and keep the bar close as it passes your knees.",
            ),
            (
                "Extend and pull under",
                "Stand up fast, then pull the bar up close to your body as you drop slightly.",
            ),
            (
                "Catch overhead",
                "Catch the bar with straight arms and soft knees. Stand tall, then lower it with control.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "5",
            "rest": "2 min",
            "progress": "Add a small amount of weight only when every rep looks the same.",
        },
        "safety": "Learn this lift with an empty bar and a coach first. Leave clear space around you, and stop if you feel sharp pain.",
    },
    {
        "id": "sit-up",
        "name": "Sit-Up",
        "aliases": (
            "sit up",
            "sit ups",
            "situp",
            "situps",
        ),
        "equipment": "None",
        "targets": "Core",
        "description": "A floor exercise that works the front of your core.",
        "steps": (
            (
                "Lie on your back",
                "Bend your knees, place your feet flat and cross your arms over your chest.",
            ),
            (
                "Curl up",
                "Breathe out and lift your head and shoulders, then your back, until you are sitting up.",
            ),
            (
                "Pause at the top",
                "Sit tall for a moment without pulling on your neck.",
            ),
            (
                "Lower slowly",
                "Breathe in and roll back down with control.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "15",
            "rest": "45–60 sec",
            "progress": "When 15 feel easy, lower more slowly or hold a light weight on your chest.",
        },
        "safety": "If your lower back hurts, stop and try the dead bug or plank instead.",
    },
    {
        "id": "box-jump",
        "name": "Box Jump",
        "aliases": (
            "box jumps",
        ),
        "equipment": "Sturdy box or step",
        "targets": "Quadriceps · Glutes · Hamstrings · Calves",
        "description": "A jump onto a box that builds leg power.",
        "steps": (
            (
                "Set up",
                "Stand about a small step away from a sturdy, non-slip box, with your feet hip-width apart.",
            ),
            (
                "Load",
                "Bend your hips and knees and swing your arms back.",
            ),
            (
                "Jump and land softly",
                "Swing your arms forward, jump and land with your whole feet on the box and your knees bent.",
            ),
            (
                "Stand, then step down",
                "Stand tall on the box, then step down one foot at a time.",
            ),
        ),
        "volume": {
            "sets": "3",
            "reps": "8",
            "rest": "60–90 sec",
            "progress": "When every landing is soft and quiet, try a slightly higher box.",
        },
        "safety": "Start with a low box, and stop when you get tired, because missed jumps cause injuries. Choose step-ups if you have knee or ankle pain.",
    },
    {
        "id": "march-in-place",
        "name": "March in Place",
        "kind": "warm-up",
        "aliases": (
            "marching",
            "marching in place",
            "march on the spot",
            "high knees",
            "high knee march",
        ),
        "equipment": "None",
        "targets": "Front of hips · Quadriceps · Calves · Core",
        "description": "An easy way to raise your heart rate and wake up your hips and legs.",
        "steps": (
            (
                "Stand tall",
                "Place your feet hip-width apart and relax your shoulders.",
            ),
            (
                "Lift one knee",
                "Raise one knee toward hip height as the opposite arm swings forward.",
            ),
            (
                "Switch sides",
                "Lower that foot softly and lift the other knee.",
            ),
            (
                "Build up slowly",
                "Start gently, then march a little faster as you warm up.",
            ),
        ),
        "volume": {
            "reps_label": "Time",
            "sets": "1",
            "reps": "60 sec",
            "rest": "15 sec",
            "progress": "March faster or turn it into a light jog on the spot.",
        },
        "safety": "Hold a wall or chair if you feel unsteady. Stop if you feel sharp pain.",
    },
    {
        "id": "jumping-jack",
        "name": "Jumping Jack",
        "kind": "warm-up",
        "aliases": (
            "jumping jacks",
            "star jump",
            "star jumps",
        ),
        "equipment": "None",
        "targets": "Shoulders · Calves",
        "description": "A quick full-body move that gets your heart rate up.",
        "steps": (
            (
                "Start together",
                "Stand with your feet together and your arms by your sides.",
            ),
            (
                "Jump out",
                "Jump your feet apart and swing your arms up overhead.",
            ),
            (
                "Jump in",
                "Jump your feet back together as your arms come down.",
            ),
            (
                "Find a rhythm",
                "Keep your knees soft and breathe steadily.",
            ),
        ),
        "volume": {
            "sets": "1",
            "reps": "20",
            "rest": "15 sec",
            "progress": "Do 30 reps, or go a little faster.",
        },
        "safety": "For a no-jump version, step one foot out at a time. Choose that if your knees or ankles hurt.",
    },
    {
        "id": "arm-circles",
        "name": "Arm Circles",
        "kind": "warm-up",
        "aliases": (
            "arm circle",
            "shoulder circles",
        ),
        "equipment": "None",
        "targets": "Shoulders · Upper back",
        "description": "A simple move that loosens your shoulders before you press or pull.",
        "steps": (
            (
                "Stand tall",
                "Place your feet hip-width apart with your arms by your sides.",
            ),
            (
                "Circle backward",
                "Swing your arms up in front, past your ears and down behind you.",
            ),
            (
                "Circle forward",
                "After 10 circles, reverse the direction.",
            ),
            (
                "Go bigger",
                "Start with small circles and make them larger as your shoulders loosen.",
            ),
        ),
        "volume": {
            "sets": "1",
            "reps": "10 each way",
            "rest": "15 sec",
            "progress": "Make the circles larger and slower.",
        },
        "safety": "Keep the circles small if your shoulders pinch or click painfully.",
    },
    {
        "id": "leg-swing",
        "name": "Leg Swing",
        "kind": "warm-up",
        "aliases": (
            "leg swings",
            "front leg swing",
        ),
        "equipment": "Wall or rail",
        "targets": "Front of hips · Hamstrings · Glutes",
        "description": "A smooth swing that loosens your hips and hamstrings before leg exercises.",
        "steps": (
            (
                "Hold on",
                "Stand side-on to a wall or rail and rest one hand on it.",
            ),
            (
                "Swing forward",
                "Swing the outside leg forward, keeping it almost straight.",
            ),
            (
                "Swing back",
                "Let it swing behind you without arching your back.",
            ),
            (
                "Switch legs",
                "Finish your reps, turn around and use the other leg.",
            ),
        ),
        "volume": {
            "sets": "1",
            "reps": "10 each leg",
            "rest": "15 sec",
            "progress": "Let the swings get a little higher as you loosen up.",
        },
        "safety": "Keep the swings low and relaxed. Don’t force the height. Stop if you feel sharp pain.",
    },
    {
        "id": "inchworm",
        "name": "Inchworm",
        "kind": "warm-up",
        "aliases": (
            "inchworms",
            "inch worm",
            "walkout",
            "walkouts",
        ),
        "equipment": "None",
        "targets": "Hamstrings · Core · Shoulders · Calves",
        "description": "A slow walk-out that warms up your whole body in one move.",
        "steps": (
            (
                "Fold forward",
                "Stand tall, then bend at your hips and place your hands on the floor. Bend your knees if you need to.",
            ),
            (
                "Walk your hands out",
                "Take small steps with your hands until you are in a high plank.",
            ),
            (
                "Hold briefly",
                "Tighten your stomach so your hips don’t sag.",
            ),
            (
                "Walk back and stand",
                "Walk your hands back to your feet, then stand up slowly.",
            ),
        ),
        "volume": {
            "sets": "1",
            "reps": "5",
            "rest": "15 sec",
            "progress": "Add a push-up when you reach the plank.",
        },
        "safety": "Stand up slowly so you don’t get dizzy. Skip this if your wrists hurt.",
    },
    {
        "id": "standing-quad-stretch",
        "name": "Standing Quad Stretch",
        "kind": "stretch",
        "aliases": (
            "quad stretch",
            "quads stretch",
            "thigh stretch",
        ),
        "equipment": "Wall for balance",
        "targets": "Quadriceps · Front of hips",
        "description": "A standing stretch for the front of your thighs.",
        "steps": (
            (
                "Hold on",
                "Stand tall with one hand on a wall.",
            ),
            (
                "Lift your foot",
                "Bend one knee and hold that foot or ankle behind you.",
            ),
            (
                "Line up your knees",
                "Keep your knees close together and gently bring your heel toward your glutes.",
            ),
            (
                "Hold and switch",
                "Breathe slowly, then change legs.",
            ),
        ),
        "volume": {
            "reps_label": "Hold",
            "sets": "2",
            "reps": "30 sec each leg",
            "rest": "15 sec",
            "progress": "Gently push your hips forward a little.",
        },
        "safety": "Don’t pull hard on your foot. Ease off if your knee hurts.",
    },
    {
        "id": "standing-forward-fold",
        "name": "Standing Forward Fold",
        "kind": "stretch",
        "aliases": (
            "forward fold",
            "hamstring stretch",
            "toe touch",
            "toe touches",
        ),
        "equipment": "None",
        "targets": "Hamstrings · Calves · Lower back",
        "description": "A relaxed bend that stretches the backs of your legs.",
        "steps": (
            (
                "Stand tall",
                "Place your feet hip-width apart and soften your knees.",
            ),
            (
                "Fold from your hips",
                "Breathe out and bend forward slowly.",
            ),
            (
                "Let your arms hang",
                "Rest your hands on your shins or the floor and relax your neck.",
            ),
            (
                "Come up slowly",
                "Bend your knees and roll up to standing.",
            ),
        ),
        "volume": {
            "reps_label": "Hold",
            "sets": "2",
            "reps": "30 sec",
            "rest": "15 sec",
            "progress": "Straighten your knees a little more, without locking them.",
        },
        "safety": "Don’t bounce. Bend your knees more if your lower back hurts, and come up slowly so you don’t get dizzy.",
    },
    {
        "id": "kneeling-hip-flexor-stretch",
        "name": "Kneeling Hip Flexor Stretch",
        "kind": "stretch",
        "aliases": (
            "hip flexor stretch",
            "kneeling lunge stretch",
            "hip stretch",
        ),
        "equipment": "Mat or soft floor",
        "targets": "Front of hips · Quadriceps",
        "description": "A kneeling stretch for the front of your hips, which can get tight from sitting.",
        "steps": (
            (
                "Kneel on one knee",
                "Place the other foot flat in front of you, with a mat or towel under your knee.",
            ),
            (
                "Stand your chest tall",
                "Rest your hands on your front thigh and tighten your stomach.",
            ),
            (
                "Shift forward",
                "Squeeze the glute of your back leg and move your hips forward until you feel a gentle stretch.",
            ),
            (
                "Hold and switch",
                "Breathe slowly, then change sides.",
            ),
        ),
        "volume": {
            "reps_label": "Hold",
            "sets": "2",
            "reps": "30 sec each side",
            "rest": "15 sec",
            "progress": "Raise the arm on your back-leg side overhead.",
        },
        "safety": "Put extra padding under your knee if it hurts. Don’t arch your lower back.",
    },
    {
        "id": "childs-pose",
        "name": "Child’s Pose",
        "kind": "stretch",
        "aliases": (
            "child pose",
            "childs pose stretch",
        ),
        "equipment": "Mat or soft floor",
        "targets": "Lats · Lower back · Glutes",
        "description": "A restful stretch for your back that helps you slow your breathing.",
        "steps": (
            (
                "Start on hands and knees",
                "Place your knees about hip-width apart on a mat.",
            ),
            (
                "Sit back",
                "Breathe out and move your hips back toward your heels.",
            ),
            (
                "Reach forward",
                "Stretch your arms out in front and rest your forehead toward the floor.",
            ),
            (
                "Breathe",
                "Take slow breaths and let your back relax.",
            ),
        ),
        "volume": {
            "reps_label": "Hold",
            "sets": "2",
            "reps": "30 sec",
            "rest": "15 sec",
            "progress": "Walk your hands a little further forward.",
        },
        "safety": "Put a cushion between your hips and heels if your knees hurt.",
    },
    {
        "id": "cobra-stretch",
        "name": "Cobra Stretch",
        "kind": "stretch",
        "aliases": (
            "cobra",
            "cobra pose",
            "abs stretch",
            "ab stretch",
        ),
        "equipment": "Mat or soft floor",
        "targets": "Core · Front of hips",
        "description": "A gentle stretch for the front of your body.",
        "steps": (
            (
                "Lie face down",
                "Stretch your legs out behind you and place your hands under your shoulders.",
            ),
            (
                "Lift your chest",
                "Breathe in and press gently through your hands to raise your chest.",
            ),
            (
                "Keep your hips down",
                "Leave your hips on the floor and your elbows slightly bent.",
            ),
            (
                "Hold, then lower",
                "Breathe slowly, then lower your chest with control.",
            ),
        ),
        "volume": {
            "reps_label": "Hold",
            "sets": "2",
            "reps": "20 sec",
            "rest": "15 sec",
            "progress": "Straighten your arms a little more, as long as your hips stay down.",
        },
        "safety": "Stay low on your forearms if your lower back pinches, and stop if it still hurts.",
    },
)

# The workouts, in order: (exercise id, sets × reps, weight note).
WORKOUT_PLAN = (
    (
        "Warm-Up",
        (
            ("march-in-place", "1 × 60 sec", ""),
            ("jumping-jack", "1 × 20", ""),
            ("arm-circles", "1 × 10 each way", ""),
            ("leg-swing", "1 × 10 each leg", ""),
            ("inchworm", "1 × 5", ""),
        ),
    ),
    (
        "Upper Body",
        (
            ("dumbbell-bench-press", "3 × 12", ""),
            ("lat-pulldown", "3 × 12", "Lightest setting"),
            ("seated-dumbbell-shoulder-press", "3 × 10", ""),
            ("single-arm-dumbbell-row", "3 × 10", ""),
            ("dumbbell-biceps-curl", "2 × 12", ""),
            ("cable-triceps-pushdown", "2 × 12", "Lightest setting"),
            ("plank", "3 × 30 sec", "Bodyweight"),
        ),
    ),
    (
        "Lower Body",
        (
            ("seated-leg-press", "3 × 12", "Lightest setting"),
            ("goblet-squat", "3 × 12", ""),
            ("romanian-deadlift", "3 × 10", ""),
            ("reverse-lunge", "2 × 10 each leg", "Bodyweight"),
            ("standing-calf-raise", "3 × 15", "Bodyweight"),
            ("glute-bridge", "3 × 12", "Bodyweight"),
            ("dead-bug", "2 × 10 each side", "Bodyweight"),
        ),
    ),
    (
        "Full Body and Core",
        (
            ("incline-dumbbell-chest-press", "3 × 12", ""),
            ("seated-cable-row", "3 × 12", "Lightest setting"),
            ("dumbbell-lateral-raise", "2 × 12", ""),
            ("goblet-squat", "2 × 12", "Light"),
            ("hammer-curl", "2 × 12", ""),
            ("farmers-walk", "3 × 30 sec", ""),
            ("side-plank", "2 × 20 sec each side", "Bodyweight"),
        ),
    ),
    (
        "Hybrid Exercises",
        (
            ("man-maker", "3 × 6", ""),
            ("push-press", "3 × 8", ""),
            ("thruster", "3 × 10", ""),
            ("squat-clean", "3 × 5", ""),
            ("alternating-plank-row", "3 × 8 each side", ""),
            ("clean-and-jerk", "3 × 5", ""),
            ("barbell-deadlift", "3 × 5–8", ""),
            ("power-snatch", "3 × 5", ""),
            ("sit-up", "3 × 15", "Bodyweight"),
            ("box-jump", "3 × 8", "Bodyweight"),
        ),
    ),
    (
        "Cool-Down",
        (
            ("standing-quad-stretch", "2 × 30 sec each leg", ""),
            ("standing-forward-fold", "2 × 30 sec", ""),
            ("kneeling-hip-flexor-stretch", "2 × 30 sec each side", ""),
            ("childs-pose", "2 × 30 sec", ""),
            ("cobra-stretch", "2 × 20 sec", ""),
        ),
    ),
)

EXERCISES_BY_ID = {exercise["id"]: exercise for exercise in EXERCISES}


def workout_slug(workout: str) -> str:
    return normalize(workout).replace(" ", "-")


def rest_seconds(rest: str) -> int:
    """Turn a rest time such as "60–90 sec" or "2–3 min" into its shorter number of seconds."""
    shortest = int(re.match(r"\d+", rest)[0])
    return shortest * 60 if rest.endswith("min") else shortest


def set_tracker(exercise: dict[str, Any], workout: str = "") -> dict[str, Any]:
    """Describe the sets to tick off, for the chosen workout if the exercise is in it."""
    entries = {workout_slug(entry["workout"]): entry for entry in plan_entries(exercise["id"])}
    slug = workout if workout in entries else next(iter(entries), "more")
    sets = entries[slug]["amount"].split(" × ")[0] if slug in entries else exercise["volume"]["sets"]
    return {
        "key": f"{slug}/{exercise['id']}",
        "sets": int(sets),
        "rest": rest_seconds(exercise["volume"]["rest"]),
    }


def plan_entries(exercise_id: str) -> list[dict[str, str]]:
    """List where an exercise appears in the workout plan."""
    return [
        {"workout": workout, "amount": amount, "weight": weight}
        for workout, items in WORKOUT_PLAN
        for item_id, amount, weight in items
        if item_id == exercise_id
    ]


def exercises_outside_plan() -> list[dict[str, Any]]:
    planned = {item[0] for _, items in WORKOUT_PLAN for item in items}
    return [exercise for exercise in EXERCISES if exercise["id"] not in planned]


SUGGESTION_CUTOFF = 0.65


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"['’]", "", text.lower())).strip()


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
