"""Which muscles each exercise works, and where to draw them on the figure."""

from markupsafe import Markup

LABELS = {
    "chest": "Chest",
    "upper_chest": "Upper chest",
    "upper_back": "Upper back",
    "lats": "Lats",
    "lower_back": "Lower back",
    "core": "Core",
    "obliques": "Side core",
    "glutes": "Glutes",
    "shoulders": "Shoulders",
    "biceps": "Biceps",
    "triceps": "Triceps",
    "forearms": "Forearms and grip",
    "quads": "Quadriceps",
    "hamstrings": "Hamstrings",
    "calves": "Calves",
    "hip_flexors": "Front of hips",
}

# Exercise id: (main muscles, helping muscles)
MUSCLES = {
    "dumbbell-bench-press": (("chest",), ("shoulders", "triceps")),
    "dumbbell-biceps-curl": (("biceps",), ("forearms",)),
    "bodyweight-squat": (("quads", "glutes"), ("core",)),
    "dumbbell-shoulder-press": (("shoulders",), ("triceps", "upper_chest")),
    "bent-over-dumbbell-row": (("upper_back", "lats"), ("biceps",)),
    "bodyweight-lunge": (("quads", "glutes"), ("hamstrings",)),
    "barbell-deadlift": (("glutes", "hamstrings"), ("lower_back", "upper_back")),
    "push-up": (("chest",), ("shoulders", "triceps", "core")),
    "lat-pulldown": (("lats",), ("upper_back", "biceps")),
    "seated-dumbbell-shoulder-press": (("shoulders",), ("triceps",)),
    "single-arm-dumbbell-row": (("lats", "upper_back"), ("biceps",)),
    "cable-triceps-pushdown": (("triceps",), ()),
    "plank": (("core",), ("shoulders", "glutes")),
    "seated-leg-press": (("quads", "glutes"), ("hamstrings",)),
    "goblet-squat": (("quads", "glutes"), ("core",)),
    "romanian-deadlift": (("hamstrings", "glutes"), ("lower_back",)),
    "reverse-lunge": (("quads", "glutes"), ("hamstrings",)),
    "standing-calf-raise": (("calves",), ()),
    "glute-bridge": (("glutes",), ("hamstrings", "core")),
    "dead-bug": (("core",), ()),
    "incline-dumbbell-chest-press": (("upper_chest",), ("shoulders", "triceps")),
    "seated-cable-row": (("upper_back", "lats"), ("biceps",)),
    "dumbbell-lateral-raise": (("shoulders",), ()),
    "hammer-curl": (("biceps",), ("forearms",)),
    "farmers-walk": (("forearms",), ("core", "upper_back", "quads", "calves")),
    "side-plank": (("obliques",), ("shoulders", "glutes")),
    "man-maker": (("chest", "upper_back", "shoulders", "quads"), ("core", "triceps", "glutes")),
    "push-press": (("shoulders",), ("triceps", "quads", "glutes")),
    "thruster": (("quads", "glutes", "shoulders"), ("triceps", "core")),
    "squat-clean": (("quads", "glutes"), ("hamstrings", "upper_back", "shoulders")),
    "alternating-plank-row": (("upper_back", "lats", "core"), ("biceps", "shoulders")),
    "clean-and-jerk": (("quads", "glutes", "shoulders"), ("hamstrings", "upper_back", "triceps")),
    "power-snatch": (("glutes", "hamstrings", "shoulders"), ("upper_back", "quads")),
    "sit-up": (("core",), ()),
    "box-jump": (("quads", "glutes"), ("hamstrings", "calves")),
    "march-in-place": (("hip_flexors", "quads"), ("calves", "core")),
    "jumping-jack": (("shoulders", "calves"), ()),
    "arm-circles": (("shoulders",), ("upper_back",)),
    "leg-swing": (("hip_flexors", "hamstrings"), ("glutes",)),
    "inchworm": (("hamstrings", "core"), ("shoulders", "calves")),
    # For stretches, these are the muscles being stretched.
    "standing-quad-stretch": (("quads",), ("hip_flexors",)),
    "standing-forward-fold": (("hamstrings",), ("calves", "lower_back")),
    "kneeling-hip-flexor-stretch": (("hip_flexors",), ("quads",)),
    "childs-pose": (("lats", "lower_back"), ("glutes",)),
    "cobra-stretch": (("core",), ("hip_flexors",)),
}

# Ellipses (cx, cy, rx, ry) drawn along a body part. x runs from the hip or shoulder
# outward. On the torso +y is the front of the body; on arms and legs +y is the back.
SHAPES = {
    "torso": {
        "chest": (42, 6.5, 11, 6),
        "upper_chest": (47, 6.5, 9, 6),
        "upper_back": (44, -10, 12, 5),
        "lats": (25, -10, 12, 5),
        "lower_back": (9, -8, 10, 4.5),
        "core": (19, 6.5, 14, 5.5),
        "obliques": (20, 1, 15, 8),
        "glutes": (-5, -10, 9.5, 7.5),
    },
    "upper_arm": {
        "shoulders": (1, 0, 9, 7),
        "biceps": (24, -2.2, 11, 3.8),
        "triceps": (24, 2.2, 11, 3.8),
    },
    "forearm": {"forearms": (15, 0, 11, 4)},
    "thigh": {"quads": (26, -3, 16, 4.5), "hamstrings": (26, 3, 16, 4.5), "hip_flexors": (12, -4, 11, 5)},
    "shin": {"calves": (15, 2.5, 12, 4.5)},
    "front_torso": {"chest": (0, 0, 28, 6), "upper_chest": (0, 0, 20, 7)},
}

# The same for figures seen from the front, where back muscles are hidden. On the torso,
# x runs down from the top of the shoulders and y is the distance from the middle.
FRONT_SHAPES: dict[str, dict] = {
    "torso": {
        "chest": ((22, -11, 8, 10), (22, 11, 8, 10)),
        "upper_chest": ((16, -11, 5, 10), (16, 11, 5, 10)),
        "core": ((47, 0, 14, 9),),
        "obliques": ((48, -18, 12, 5), (48, 18, 12, 5)),
    },
    "upper_arm": {"shoulders": ((3, 0, 9, 7),), "biceps": ((24, 0, 11, 4),)},
    "forearm": {"forearms": ((15, 0, 11, 4),)},
    "thigh": {"quads": ((26, 0, 16, 5),), "hip_flexors": ((7, 0, 8, 5),)},
    "shin": {},
}
# Face down, only the chest can be seen from the front.
FRONT_SHAPES["chest"] = {"chest": FRONT_SHAPES["torso"]["chest"]}


def draw_muscles(exercise_id: str, body_part: str) -> Markup:
    main, helping = MUSCLES[exercise_id]
    drawn = []
    for muscles, css in ((helping, "fig-muscle fig-muscle-helping"), (main, "fig-muscle")):
        for muscle in muscles:
            if muscle in SHAPES[body_part]:
                cx, cy, rx, ry = SHAPES[body_part][muscle]
                drawn.append(f'<ellipse class="{css}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')
    return Markup("".join(drawn))


def draw_front_muscles(exercise_id: str, body_part: str) -> Markup:
    main, helping = MUSCLES[exercise_id]
    shapes = FRONT_SHAPES[body_part]
    return Markup("".join(
        f'<ellipse class="{css}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>'
        for muscles, css in ((helping, "fig-muscle fig-muscle-helping"), (main, "fig-muscle"))
        for muscle in muscles
        for cx, cy, rx, ry in shapes.get(muscle, ())
    ))


def muscle_names(exercise_id: str) -> dict[str, str]:
    main, helping = MUSCLES[exercise_id]
    return {
        "main": ", ".join(LABELS[muscle] for muscle in main),
        "helping": ", ".join(LABELS[muscle] for muscle in helping),
    }
