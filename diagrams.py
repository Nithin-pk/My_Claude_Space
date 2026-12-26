"""Animated stick-figure diagrams, drawn from simple poses.

Each pose function takes u (0 = start, 1 = end of the movement) and returns the parts to
draw. The parts are sampled along the movement and turned into CSS animations, so hands
and feet stay where they should. x grows to the right, y grows downward, floor is y=216.
"""

import math
import re
from typing import Any, Callable

from markupsafe import Markup

from muscles import draw_muscles

TORSO, THIGH, SHIN, UPPER_ARM, FOREARM, NECK = 62, 50, 48, 42, 40, 28
SAMPLES = 10
# Percent of each rep at which the movement reaches the end, leaves it, and is back.
TIMINGS = {"lower": (48, 54, 92), "lift": (36, 44, 92), "hold": (22, 80, 96)}

NEAR, FAR, BODY = "fig-limb", "fig-limb fig-limb-far", "fig-leg"
ROUND_WEIGHT = '<circle class="fig-weight" r="13"/><circle class="fig-weight-detail" r="4"/>'
SIDE_WEIGHT = (
    '<path class="fig-handle" d="M-12 0H12"/>'
    '<rect class="fig-weight" x="-22" y="-10" width="11" height="20" rx="3"/>'
    '<rect class="fig-weight" x="11" y="-10" width="11" height="20" rx="3"/>'
)
HANDLE = '<circle class="fig-weight" r="6"/>'

Point = tuple[float, float]
Part = dict[str, Any]


def mix(start: float, end: float, u: float) -> float:
    return start + (end - start) * u


def mix_point(start: Point, end: Point, u: float) -> Point:
    return mix(start[0], end[0], u), mix(start[1], end[1], u)


def swing(origin: Point, length: float, angle: float) -> Point:
    """End of a limb: 0 hangs down, 90 points right, 180 points up."""
    a = math.radians(angle)
    return origin[0] + length * math.sin(a), origin[1] + length * math.cos(a)


def bend(start: Point, end: Point, first: float, second: float, side: int) -> tuple[Point, Point]:
    """Place the middle joint of a two-part limb. Returns the joint and the reachable end."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = math.hypot(dx, dy)
    reach = min(distance, first + second - 0.01)
    ux, uy = dx / distance, dy / distance
    along = (first**2 - second**2 + reach**2) / (2 * reach)
    out = side * math.sqrt(max(first**2 - along**2, 0))
    joint = start[0] + ux * along + uy * out, start[1] + uy * along - ux * out
    return joint, (start[0] + ux * reach, start[1] + uy * reach)


def bone(css: str, start: Point, end: Point, body_part: str = "") -> Part:
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    # The marker is swapped for highlighted muscles later. Far limbs stay plain.
    marker = f"[[{body_part}]]" if body_part and "fig-limb-far" not in css else ""
    svg = f'<path class="{css}" d="M0 0H{length:.1f}"/>{marker}'
    return place(svg, start, math.degrees(math.atan2(dy, dx)))


def cable(start: Point, end: Point) -> Part:
    part = bone("fig-cable", start, end)
    part["svg"] = '<path class="fig-cable" d="M0 0H100"/>'
    part["stretch"] = math.dist(start, end) / 100
    return part


def place(svg: str, at: Point = (0, 0), angle: float = 0) -> Part:
    return {"svg": svg, "at": at, "angle": angle, "stretch": None}


def leg(hip: Point, foot: Point, css: str = BODY, toe: float = 0, side: int = 1) -> list[Part]:
    knee, ankle = bend(hip, foot, THIGH, SHIN, side)
    return leg_through(hip, knee, ankle, css, toe)


def leg_through(hip: Point, knee: Point, ankle: Point, css: str, toe: float) -> list[Part]:
    thigh = f"{css} fig-limb-thick" if css.startswith("fig-limb") else css
    return [
        place(f'<path class="{css}" d="M-4 5H22"/>', ankle, toe),
        bone(css, knee, ankle, "shin"),
        bone(thigh, hip, knee, "thigh"),
    ]


def arm(shoulder: Point, hand: Point, css: str = NEAR, side: int = -1, weight: str = "", turn: float = 0) -> list[Part]:
    elbow, wrist = bend(shoulder, hand, UPPER_ARM, FOREARM, side)
    parts = [bone(css, elbow, wrist, "forearm"), bone(css, shoulder, elbow, "upper_arm")]
    return parts + [place(weight, wrist, turn)] if weight else parts


def swung_arm(shoulder: Point, upper: float, lower: float, css: str = NEAR, weight: str = "", turn: float = 0) -> list[Part]:
    elbow = swing(shoulder, UPPER_ARM, upper)
    wrist = swing(elbow, FOREARM, lower)
    parts = [bone(css, elbow, wrist, "forearm"), bone(css, shoulder, elbow, "upper_arm")]
    return parts + [place(weight, wrist, turn)] if weight else parts


def shoulder_of(hip: Point, lean: float) -> Point:
    return swing(hip, TORSO, 180 - lean)


def trunk(hip: Point, shoulder: Point, head: Point | None = None, muscles: bool = True) -> list[Part]:
    ux, uy = (shoulder[0] - hip[0]) / TORSO, (shoulder[1] - hip[1]) / TORSO
    head = head or (shoulder[0] + ux * NECK, shoulder[1] + uy * NECK)
    low = hip[0] + ux * 3, hip[1] + uy * 3
    high = shoulder[0] - ux * 3, shoulder[1] - uy * 3
    return [
        bone("fig-torso", low, high, "torso" if muscles else ""),
        place('<circle class="fig-head" r="15"/>', head),
    ]


def back_muscles(hip: Point, shoulder: Point) -> Part:
    """Torso muscles as a top layer, for rows where the arm would hide them."""
    dx, dy = shoulder[0] - hip[0], shoulder[1] - hip[1]
    return place("[[torso]]", hip, math.degrees(math.atan2(dy, dx)))


def floor(left: int, right: int) -> str:
    return f'<path class="floor-line" d="M{left} 216H{right}"/>'


def pad(x: float, y: float, width: float, height: float = 12, turn: str = "") -> str:
    return f'<rect class="bench-pad" x="{x}" y="{y}" width="{width}" height="{height}" rx="6" {turn}/>'


def frame(path: str) -> str:
    return f'<path class="equipment-line" d="{path}"/>'


# --- Poses ---------------------------------------------------------------------------


def lat_pulldown(u: float) -> list[Part]:
    hip = (120, 146)
    shoulder = shoulder_of(hip, mix(-4, -10, u))
    hand = mix_point((130, 8), (133, 78), u)
    return [cable((132, -38), hand), *leg(hip, (168, 203)), *trunk(hip, shoulder), *arm(shoulder, hand, weight=HANDLE)]


def seated_shoulder_press(u: float) -> list[Part]:
    hip = (120, 146)
    shoulder = shoulder_of(hip, -4)
    hand = mix_point((136, 70), (119, 4), u)
    return [*leg(hip, (166, 203)), *trunk(hip, shoulder), *arm(shoulder, hand, weight=ROUND_WEIGHT)]


def single_arm_row(u: float) -> list[Part]:
    hip = (95, 108)
    shoulder = shoulder_of(hip, 60)
    hand = mix_point((148, 157), (112, 124), u)
    return [
        *leg(hip, (52, 151), "fig-leg fig-limb-far", toe=70),
        *arm(shoulder, (172, 152), "fig-leg fig-limb-far"),
        *leg(hip, (80, 203)),
        *trunk(hip, shoulder, muscles=False),
        *arm(shoulder, hand, weight=SIDE_WEIGHT),
        back_muscles(hip, shoulder),
    ]


def triceps_pushdown(u: float) -> list[Part]:
    hip = (118, 105.2)
    shoulder = shoulder_of(hip, 6)
    lower = mix(125, 14, u)
    hand = swing(swing(shoulder, UPPER_ARM, -4), FOREARM, lower)
    return [cable((168, -20), hand), *leg(hip, (118, 203)), *trunk(hip, shoulder), *swung_arm(shoulder, -4, lower, weight=HANDLE)]


def plank_body(u: float, elbow_x: float) -> tuple[Point, Point, Point, Point]:
    ankle = (50, 198)
    rise = mix(0, 1, u)
    hip_y = mix(200, 180, rise)
    hip = ankle[0] + math.sqrt(97.5**2 - (hip_y - ankle[1]) ** 2), hip_y
    shoulder_y = 168
    shoulder = hip[0] + math.sqrt(TORSO**2 - (hip_y - shoulder_y) ** 2), shoulder_y
    return ankle, hip, shoulder, (elbow_x, 208)


def plank(u: float) -> list[Part]:
    ankle, hip, shoulder, elbow = plank_body(u, 206)
    return [
        *leg(hip, ankle, toe=62, side=1),
        *trunk(hip, shoulder),
        place('<path class="fig-limb" d="M0 0H36"/>', elbow),
        bone(NEAR, shoulder, elbow, "upper_arm"),
    ]


def side_plank(u: float) -> list[Part]:
    ankle, hip, shoulder, elbow = plank_body(u, 206)
    return [
        *leg(hip, ankle, toe=20, side=1),
        *trunk(hip, shoulder),
        place('<path class="fig-limb" d="M0 0H14"/>', elbow),
        bone(NEAR, shoulder, elbow, "upper_arm"),
        *arm(shoulder, (hip[0] + 4, hip[1] - 9), "fig-limb fig-limb-support", side=1),
    ]


def leg_press(u: float) -> list[Part]:
    hip = (95, 150)
    shoulder = shoulder_of(hip, -35)
    foot = mix_point((158, 122), (181, 114), u)
    plate = '<path class="fig-machine" d="M11-34V20M11-7H26"/>'
    return [
        *trunk(hip, shoulder),
        *arm(shoulder, (102, 162), "fig-limb fig-limb-support"),
        place(plate, foot),
        *leg(hip, foot, NEAR, toe=-82),
    ]


def goblet_squat(u: float) -> list[Part]:
    hip = mix_point((140, 105.3), (114, 152), u)
    shoulder = shoulder_of(hip, mix(2, 28, u))
    hand = shoulder[0] + 25, shoulder[1] + 17
    return [
        *trunk(hip, shoulder),
        *leg(hip, (140, 203), NEAR),
        place(SIDE_WEIGHT, (hand[0] + 5, hand[1] + 2), 90),
        *arm(shoulder, hand, "fig-limb fig-limb-support"),
    ]


def romanian_deadlift(u: float) -> list[Part]:
    hip = mix_point((140, 105.3), (110, 117), u)
    shoulder = shoulder_of(hip, mix(2, 70, u))
    reach = mix(10, -7, u)
    return [*leg(hip, (140, 203)), *trunk(hip, shoulder), *swung_arm(shoulder, reach, reach, weight=ROUND_WEIGHT)]


def reverse_lunge(u: float) -> list[Part]:
    hip = mix_point((151, 105.3), (104, 154), u)
    shoulder = shoulder_of(hip, 3)
    back = mix(148, 52, u), mix(203, 186, u) - 8 * math.sin(math.pi * u)
    return [
        *leg(hip, back, FAR, toe=mix(0, 60, u)),
        *trunk(hip, shoulder),
        *leg(hip, (152, 203), NEAR),
        *swung_arm(shoulder, -35, 45, "fig-limb fig-limb-support"),
    ]


def calf_raise(u: float) -> list[Part]:
    turn = mix(0, 42, u)
    a = math.radians(turn)
    ankle = 162 - 22 * math.cos(a) + 5 * math.sin(a), 208 - 22 * math.sin(a) - 5 * math.cos(a)
    hip = ankle[0], ankle[1] - 97.8
    shoulder = shoulder_of(hip, 1)
    return [*trunk(hip, shoulder), *leg(hip, ankle, NEAR, toe=turn), *swung_arm(shoulder, -4, 6, "fig-limb fig-limb-support")]


def glute_bridge(u: float) -> list[Part]:
    shoulder = (85, 200)
    hip = swing(shoulder, TORSO, mix(90, 117, u))
    return [
        *trunk(hip, shoulder, head=(56, 199)),
        *leg(hip, (188, 203), NEAR),
        place('<path class="fig-limb fig-limb-support" d="M0 0L78 8"/>', shoulder),
    ]


def dead_bug(u: float) -> list[Part]:
    shoulder, hip = (105, 199), (167, 199)
    still_knee = swing(hip, THIGH, 176)
    knee = swing(hip, THIGH, mix(176, 102, u))
    return [
        *leg_through(hip, still_knee, swing(still_knee, SHIN, 90), "fig-leg fig-limb-far", -80),
        *swung_arm(shoulder, mix(180, 258, u), mix(180, 262, u)),
        *trunk(hip, shoulder, head=(76, 198)),
        *leg_through(hip, knee, swing(knee, SHIN, mix(90, 100, u)), NEAR, -80),
        *swung_arm(shoulder, 176, 180, "fig-limb fig-limb-support"),
    ]


def incline_press(u: float) -> list[Part]:
    hip = (125, 148)
    shoulder = shoulder_of(hip, -50)
    hand = mix_point((104, 90), (84, 29), u)
    return [*leg(hip, (174, 203)), *trunk(hip, shoulder), *arm(shoulder, hand, weight=ROUND_WEIGHT)]


def cable_row(u: float) -> list[Part]:
    hip = (95, 146)
    shoulder = shoulder_of(hip, mix(10, -4, u))
    hand = mix_point((180, 106), (122, 118), u)
    return [
        cable((232, 112), hand),
        *leg(hip, (181, 172), toe=-75),
        *trunk(hip, shoulder, muscles=False),
        *arm(shoulder, hand, weight=HANDLE),
        back_muscles(hip, shoulder),
    ]


def lateral_raise(u: float) -> list[Part]:
    angle = mix(10, 84, u)
    parts = [
        bone(BODY, (137, 110), (133, 208)),
        bone(BODY, (163, 110), (167, 208)),
        place('<rect class="fig-chest" x="124" y="42" width="52" height="74" rx="17"/>'),
        place('<circle class="fig-head" cx="150" cy="22" r="15"/>'),
    ]
    for side in (-1, 1):
        parts += swung_arm((150 + 25 * side, 56), side * angle, side * (angle + 5), weight=ROUND_WEIGHT)
    return parts


def hammer_curl(u: float) -> list[Part]:
    hip = (145, 105.2)
    shoulder = shoulder_of(hip, 0)
    lower = mix(10, 138, u)
    return [*leg(hip, (145, 203)), *trunk(hip, shoulder), *swung_arm(shoulder, 0, lower, weight=SIDE_WEIGHT, turn=-lower)]


def farmers_walk(u: float) -> list[Part]:
    def step(phase: float) -> tuple[Point, float]:
        phase %= 1
        if phase < 0.6:
            return (150 + mix(24, -24, phase / 0.6), 203), 0
        s = (phase - 0.6) / 0.4
        return (150 + mix(-24, 24, s), 203 - 13 * math.sin(math.pi * s)), 25 * math.sin(math.pi * s)

    hip = 150, 110 - 1.5 * math.cos(4 * math.pi * u)
    shoulder = shoulder_of(hip, 2)
    (near, near_toe), (far, far_toe) = step(u), step(u + 0.5)
    return [
        place('<path class="fig-ground" d="M40 224H360"/>', (-80 * u, 0)),
        *swung_arm(shoulder, 6, 8, FAR, SIDE_WEIGHT),
        *leg(hip, far, FAR, toe=far_toe),
        *trunk(hip, shoulder),
        *leg(hip, near, NEAR, toe=near_toe),
        *swung_arm(shoulder, -4, 2, NEAR, SIDE_WEIGHT),
    ]


# --- Turning poses into SVG ----------------------------------------------------------


def transform(part: Part) -> str:
    text = f"translate({part['at'][0]:.1f}px, {part['at'][1]:.1f}px) rotate({part['angle']:.1f}deg)"
    return text if part["stretch"] is None else f"{text} scaleX({part['stretch']:.3f})"


def animate(pose: Callable[[float], list[Part]], timing: str) -> tuple[str, str]:
    """Return the figure's SVG and the CSS that moves it."""
    cycle = timing == "cycle"
    count = SAMPLES * 2 if cycle else SAMPLES
    steps = [i / count for i in range(count + 1)]
    frames = [pose(t if cycle else t * t * (3 - 2 * t)) for t in steps]

    # Turn the short way round between samples instead of jumping by a full circle.
    for before, after in zip(frames, frames[1:]):
        for old, new in zip(before, after):
            new["angle"] = old["angle"] + (new["angle"] - old["angle"] + 180) % 360 - 180

    svg, css = [], []
    for index, part in enumerate(frames[0]):
        moves = [transform(frame_parts[index]) for frame_parts in frames]
        name = f"move-{index}"
        svg.append(f'<g class="{name}">{part["svg"]}</g>')
        if len(set(moves)) == 1:
            css.append(f".{name} {{ transform: {moves[0]}; }}")
            continue
        css.append(f".{name} {{ transform: {moves[0]}; animation: {name} var(--rep-time) linear infinite; }}")
        rows = []
        for t, move in zip(steps, moves):
            if cycle:
                at = f"{100 * t:g}%"
            else:
                arrive, leave, back = TIMINGS[timing]
                at = f"{arrive * t:.4g}%, {back - (back - leave) * t:.4g}%" + (", 100%" if t == 0 else "")
            rows.append(f"{at} {{ transform: {move}; }}")
        css.append(f"@keyframes {name} {{ {' '.join(rows)} }}")

    ghost = ""
    if not cycle:
        shapes = "".join(f'<g style="transform: {transform(p)}">{p["svg"]}</g>' for p in frames[-1])
        ghost = f'<g class="fig-ghost">{shapes}</g>'
    return ghost + "".join(svg), "\n".join(css)


def diagram(pose, timing, view_box, scenery, label, checkpoints, first, second, ghost="", view="Side view") -> dict[str, Any]:
    svg, css = animate(pose, timing)
    return {
        "svg": Markup(scenery + svg),
        "css": Markup(css),
        "view_box": view_box,
        "timing": timing,
        "label": label,
        "checkpoints": checkpoints,
        "first": first,
        "second": second,
        "ghost": ghost,
        "view": view,
    }


SEAT = pad(92, 160, 56) + frame("M120 172V214M100 214H140")

DIAGRAMS = {
    "lat-pulldown": diagram(
        lat_pulldown, "lift", "45 -52 200 276",
        floor(70, 225) + SEAT + frame("M212 214V-42H132") + pad(146, 130, 30, 10),
        "Side view of a seated person pulling a cable bar from overhead down to the upper chest",
        ("Chest stays lifted", "Elbows pull down, not back", "No swinging to move the bar"),
        ("Breathe out", "Pull to upper chest"), ("Breathe in", "Let it rise slowly"), "Lowest position",
    ),
    "seated-dumbbell-shoulder-press": diagram(
        seated_shoulder_press, "lift", "35 -18 200 242",
        floor(65, 215) + SEAT + pad(88, 68, 12, 92),
        "Side view of a person sitting upright and pressing dumbbells from shoulder level to overhead",
        ("Back stays against the pad", "Wrists stay over elbows", "Feet stay flat on the floor"),
        ("Breathe out", "Press overhead"), ("Breathe in", "Lower with control"), "Top position",
    ),
    "single-arm-dumbbell-row": diagram(
        single_arm_row, "lift", "20 30 215 194",
        floor(35, 215) + pad(40, 162, 155) + frame("M62 174V214M178 174V214"),
        "Side view of a person with one knee and hand on a bench, pulling a dumbbell up toward the hip",
        ("Back stays flat and level", "Elbow travels back toward your hip", "Shoulders stay square to the floor"),
        ("Breathe out", "Pull toward your hip"), ("Breathe in", "Lower slowly"), "Top position",
    ),
    "cable-triceps-pushdown": diagram(
        triceps_pushdown, "lift", "35 -40 200 264",
        floor(70, 225) + frame("M212 214V-24H168"),
        "Side view of a standing person pushing a cable handle down by straightening the elbows",
        ("Elbows stay by your sides", "Only your forearms move", "Shoulders stay down"),
        ("Breathe out", "Push down"), ("Breathe in", "Return slowly"), "Lowest position",
    ),
    "plank": diagram(
        plank, "hold", "15 125 260 99", floor(25, 262),
        "Side view of a person lifting into a forearm plank and holding a straight line from head to heels",
        ("Straight line from head to heels", "Elbows under your shoulders", "Stomach and glutes stay tight"),
        ("Lift", "Raise your hips"), ("Hold", "Keep breathing"), "Hold position",
    ),
    "seated-leg-press": diagram(
        leg_press, "lift", "15 50 225 174",
        floor(30, 225)
        + '<path class="fig-pad-line" d="M35 92L78 164H112"/>'
        + frame("M92 172V214M200 214V150M92 194H200"),
        "Side view of a person in a leg press machine pushing the foot plate away",
        ("Lower back stays on the pad", "Knees follow your toes", "Stop before your knees lock"),
        ("Breathe out", "Push the plate away"), ("Breathe in", "Return with control"), "Legs extended",
    ),
    "goblet-squat": diagram(
        goblet_squat, "lower", "40 -8 210 232", floor(65, 235),
        "Side view of a person holding a dumbbell at the chest while squatting down and standing back up",
        ("Weight stays close to your chest", "Heels stay on the floor", "Knees follow your toes"),
        ("Breathe in", "Sit down"), ("Breathe out", "Stand back up"), "Lowest position",
    ),
    "romanian-deadlift": diagram(
        romanian_deadlift, "lower", "40 -8 215 232", floor(65, 235),
        "Side view of a person hinging at the hips with a straight back while dumbbells slide down in front of the legs",
        ("Hips push back, knees stay soft", "Back stays straight", "Weights stay close to your legs"),
        ("Breathe in", "Push hips back"), ("Breathe out", "Stand tall"), "Lowest position",
    ),
    "reverse-lunge": diagram(
        reverse_lunge, "lower", "15 -8 215 232", floor(30, 210),
        "Side view of a person stepping one foot back and lowering until both knees are bent, then returning to standing",
        ("Front heel stays on the floor", "Back knee lowers toward the floor", "Torso stays tall"),
        ("Breathe in", "Step back and lower"), ("Breathe out", "Push back up"), "Lowest position",
    ),
    "standing-calf-raise": diagram(
        calf_raise, "lift", "40 -22 210 246", floor(70, 230),
        "Side view of a standing person rising onto the balls of the feet and lowering the heels",
        ("Rise straight up, not forward", "Pause at the top", "Lower your heels slowly"),
        ("Breathe out", "Rise onto your toes"), ("Breathe in", "Lower your heels"), "Top position",
    ),
    "glute-bridge": diagram(
        glute_bridge, "lift", "25 115 215 109", floor(35, 225),
        "Side view of a person lying on their back with knees bent, lifting the hips until the body is straight from shoulders to knees",
        ("Push through your heels", "Squeeze your glutes at the top", "Ribs stay down, no arching"),
        ("Breathe out", "Lift your hips"), ("Breathe in", "Lower slowly"), "Top position",
    ),
    "dead-bug": diagram(
        dead_bug, "lower", "2 98 298 126", floor(15, 288),
        "Side view of a person lying on their back, extending one arm overhead and the opposite leg, then returning",
        ("Lower back stays pressed down", "Opposite arm and leg move together", "Move slowly"),
        ("Breathe out", "Reach away"), ("Breathe in", "Return to center"), "Arm and leg extended",
    ),
    "incline-dumbbell-chest-press": diagram(
        incline_press, "lift", "15 5 215 219",
        floor(40, 215) + '<path class="fig-pad-line" d="M55 104L118 164H146"/>' + frame("M84 138V214M132 170V214"),
        "Side view of a person on an inclined bench pressing dumbbells from the upper chest to above the shoulders",
        ("Shoulder blades stay back on the pad", "Forearms stay close to vertical", "Feet stay flat on the floor"),
        ("Breathe out", "Press up"), ("Breathe in", "Lower with control"), "Top position",
    ),
    "seated-cable-row": diagram(
        cable_row, "lift", "30 25 225 199",
        floor(45, 245) + pad(60, 160, 76) + frame("M98 172V214M236 214V104M198 214V142"),
        "Side view of a seated person pulling a cable handle toward the stomach while the back stays upright",
        ("Chest stays tall", "Elbows stay close to your body", "Squeeze your shoulder blades together"),
        ("Breathe out", "Pull to your stomach"), ("Breathe in", "Reach forward slowly"), "Handle pulled in",
    ),
    "dumbbell-lateral-raise": diagram(
        lateral_raise, "lift", "30 -2 240 226", floor(70, 230),
        "Front view of a standing person raising dumbbells out to the sides up to shoulder height",
        ("Elbows stay softly bent", "Stop at shoulder height", "Shoulders stay away from your ears"),
        ("Breathe out", "Raise to the sides"), ("Breathe in", "Lower slowly"), "Top position", "Front view",
    ),
    "hammer-curl": diagram(
        hammer_curl, "lift", "45 -8 210 232", floor(65, 235),
        "Side view of a standing person curling dumbbells with palms facing in and upper arms still",
        ("Palms face each other", "Upper arms stay still", "No swinging"),
        ("Breathe out", "Curl up"), ("Breathe in", "Lower slowly"), "Top position",
    ),
    "farmers-walk": diagram(
        farmers_walk, "cycle", "50 -4 200 236", floor(40, 260),
        "Side view of a person walking tall with a heavy dumbbell in each hand",
        ("Stand tall, shoulders back", "Take short, steady steps", "Weights don’t swing"),
        ("Walk", "Short, steady steps"), ("Breathe", "Keep a steady rhythm"),
    ),
    "side-plank": diagram(
        side_plank, "hold", "15 125 260 99", floor(25, 262),
        "View of a person lifting into a side plank on one forearm and holding a straight line from head to feet",
        ("Elbow directly under your shoulder", "Hips stay lifted", "Head in line with your body"),
        ("Lift", "Raise your hips"), ("Hold", "Keep breathing"), "Hold position", "View from the front",
    ),
}

for exercise_id, details in DIAGRAMS.items():
    details["svg"] = Markup(
        re.sub(r"\[\[(\w+)\]\]", lambda marker: draw_muscles(exercise_id, marker[1]), details["svg"])
    )
