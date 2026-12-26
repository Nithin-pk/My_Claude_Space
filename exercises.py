import re
from difflib import SequenceMatcher
from typing import Any

# Each exercise needs a diagram: a pose in diagrams.py or templates/exercises/<id>.html.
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
)

# The workouts, in order: (exercise id, sets × reps, weight note).
WORKOUT_PLAN = (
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
