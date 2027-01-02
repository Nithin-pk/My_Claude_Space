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
FLOW_SAMPLES = 48
# Percent of each rep at which the movement reaches the end, leaves it, and is back.
TIMINGS = {"lower": (48, 54, 92), "lift": (36, 44, 92), "hold": (22, 80, 96)}

NEAR, FAR, BODY = "fig-limb", "fig-limb fig-limb-far", "fig-leg"
ROUND_WEIGHT = '<circle class="fig-weight" r="13"/><circle class="fig-weight-detail" r="4"/>'
SIDE_WEIGHT = (
    '<path class="fig-handle" d="M-12 0H12"/>'
    '<rect class="fig-weight" x="-22" y="-10" width="11" height="20" rx="3"/>'
    '<rect class="fig-weight" x="11" y="-10" width="11" height="20" rx="3"/>'
)
BARBELL = '<circle class="fig-plate" r="22"/><circle class="fig-weight" r="5"/>'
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
    part = place(svg, start, math.degrees(math.atan2(dy, dx)))
    # front_views.py uses these to draw the same pose from the front.
    return part | {"name": "torso" if css == "fig-torso" else body_part, "css": css, "end": end}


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
        place(f'<path class="{css}" d="M-4 5H22"/>', ankle, toe) | {"name": "foot", "css": css},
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
        place('<circle class="fig-head" r="15"/>', head) | {"name": "head"},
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
        bone(NEAR, elbow, (elbow[0] + 36, elbow[1]), "forearm"),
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
        bone("fig-limb fig-limb-support", shoulder, (163, 208), "upper_arm"),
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


# --- Movements with several stages ---------------------------------------------------


def stage(hip: Point, lean: float, hand: Point, foot: Point = (140, 203), toe: float = 0, **far: Any) -> dict[str, Any]:
    """One key moment. hand is measured from the shoulder; far limbs copy the near ones."""
    shoulder = shoulder_of(hip, lean)
    near_hand = shoulder[0] + hand[0], shoulder[1] + hand[1]
    return {
        "hip": hip,
        "lean": lean,
        "hand": near_hand,
        "foot": foot,
        "toe": toe,
        "far_hand": near_hand,
        "far_foot": foot,
        **far,
    }


def flow(moments: list[tuple[float, dict[str, Any]]], weight: str = "", far_limbs: bool = False) -> Callable[[float], list[Part]]:
    """Move smoothly through (time, stage) pairs. Time runs from 0 to 1 and ends where it began."""

    def pose(t: float) -> list[Part]:
        index = max(i for i, (start, _) in enumerate(moments[:-1]) if start <= t)
        (start, before), (end, after) = moments[index], moments[index + 1]
        u = (t - start) / (end - start)
        u = u * u * (3 - 2 * u)
        now = {
            key: mix_point(before[key], after[key], u) if isinstance(before[key], tuple) else mix(before[key], after[key], u)
            for key in before
        }
        hip, shoulder = now["hip"], shoulder_of(now["hip"], now["lean"])
        far = []
        if far_limbs:
            far = [*leg(hip, now["far_foot"], FAR, toe=now["toe"]), *arm(shoulder, now["far_hand"], FAR, weight=weight)]
        return [
            *far,
            *leg(hip, now["foot"], NEAR, toe=now["toe"]),
            *trunk(hip, shoulder),
            *arm(shoulder, now["hand"], weight=weight),
        ]

    return pose


RACK, OVERHEAD, HANG = (13, -5), (1, -81), (11, 81)
FLOOR_PULL = stage((101, 134), 62, (-4, 81))
KNEE_PULL = stage((114, 114), 58, (-13, 80))
HIP_PULL = stage((143, 98), -3, (13, 62), (140, 196), 25)
STAND_HANG = stage((140, 105.3), 2, HANG)
STAND_RACK = stage((140, 105.3), -2, RACK)
DIP_RACK = stage((134, 119), 0, RACK)
SQUAT_RACK = stage((113, 152), 18, RACK)
DRIVE_RACK = stage((142, 98), -2, RACK, (140, 196), 25)
STAND_OVERHEAD = stage((140, 105.3), 0, OVERHEAD)
DIP_OVERHEAD = stage((129, 122), 7, (0, -81))

push_press = flow(
    [(0, STAND_RACK), (0.12, STAND_RACK), (0.3, DIP_RACK), (0.4, DRIVE_RACK), (0.54, STAND_OVERHEAD),
     (0.7, STAND_OVERHEAD), (0.9, STAND_RACK), (1, STAND_RACK)],
    BARBELL,
)
thruster = flow(
    [(0, STAND_RACK), (0.06, STAND_RACK), (0.34, SQUAT_RACK), (0.4, SQUAT_RACK), (0.58, STAND_RACK),
     (0.7, STAND_OVERHEAD), (0.8, STAND_OVERHEAD), (0.95, STAND_RACK), (1, STAND_RACK)],
    BARBELL,
)
squat_clean = flow(
    [(0, FLOOR_PULL), (0.06, FLOOR_PULL), (0.2, KNEE_PULL), (0.3, HIP_PULL), (0.42, SQUAT_RACK), (0.48, SQUAT_RACK),
     (0.64, STAND_RACK), (0.72, STAND_RACK), (0.82, STAND_HANG), (0.9, KNEE_PULL), (1, FLOOR_PULL)],
    BARBELL,
)
clean_and_jerk = flow(
    [(0, FLOOR_PULL), (0.05, FLOOR_PULL), (0.15, KNEE_PULL), (0.22, HIP_PULL), (0.31, SQUAT_RACK), (0.34, SQUAT_RACK),
     (0.45, STAND_RACK), (0.5, STAND_RACK), (0.56, DIP_RACK), (0.6, DRIVE_RACK), (0.67, DIP_OVERHEAD),
     (0.74, STAND_OVERHEAD), (0.8, STAND_OVERHEAD), (0.87, STAND_RACK), (0.92, STAND_HANG), (0.96, KNEE_PULL), (1, FLOOR_PULL)],
    BARBELL,
)
power_snatch = flow(
    [(0, FLOOR_PULL), (0.07, FLOOR_PULL), (0.23, KNEE_PULL), (0.34, HIP_PULL),
     (0.4, stage((139, 102), 0, (24, -8), (140, 199), 14)), (0.47, DIP_OVERHEAD), (0.52, DIP_OVERHEAD),
     (0.62, STAND_OVERHEAD), (0.72, STAND_OVERHEAD), (0.84, STAND_HANG), (0.92, KNEE_PULL), (1, FLOOR_PULL)],
    BARBELL,
)

ON_BOX, BESIDE_BOX = (205, 153), (110, 203)
box_jump = flow(
    [
        (0, stage((110, 105.3), 2, (4, 81), BESIDE_BOX)),
        (0.16, stage((90, 141), 42, (-52, 55), BESIDE_BOX)),
        (0.2, stage((90, 141), 42, (-52, 55), BESIDE_BOX)),
        (0.28, stage((120, 98), 8, (72, -30), (113, 194), 35)),
        (0.36, stage((165, 78), 22, (68, -8), (176, 128), 5)),
        (0.44, stage((188, 104), 36, (60, 30), ON_BOX)),
        (0.48, stage((188, 104), 36, (60, 30), ON_BOX)),
        (0.6, stage((205, 55.3), 1, (4, 81), ON_BOX)),
        (0.68, stage((205, 55.3), 1, (4, 81), ON_BOX)),
        (0.74, stage((182, 76), 12, (10, 78), (150, 140), 0, far_foot=ON_BOX)),
        (0.82, stage((148, 113), 14, (10, 78), (118, 203), 0, far_foot=ON_BOX)),
        (0.88, stage((130, 109), 8, (8, 79), (116, 203), 0, far_foot=(150, 160))),
        (0.94, stage((110, 105.6), 2, (4, 81), BESIDE_BOX)),
        (1, stage((110, 105.3), 2, (4, 81), BESIDE_BOX)),
    ],
    far_limbs=True,
)

# On the floor, the ankles are at (46, 188) and the dumbbells rest at y=203.
PLANK_FEET, PLANK_LEAN = (46, 188), 61.5
PLANK_HIP = (135.7, 151.5)
FLOOR_HANDS = (192, 203)


def on_floor(hip: Point, lean: float, foot: Point, toe: float, hand: Point = FLOOR_HANDS, far_hand: Point = FLOOR_HANDS) -> dict[str, Any]:
    return {**stage(hip, lean, (0, 0), foot, toe), "hand": hand, "far_hand": far_hand}


PLANK = on_floor(PLANK_HIP, PLANK_LEAN, PLANK_FEET, 62)
ROW_NEAR = on_floor(PLANK_HIP, PLANK_LEAN, PLANK_FEET, 62, hand=(158, 160))
ROW_FAR = on_floor(PLANK_HIP, PLANK_LEAN, PLANK_FEET, 62, far_hand=(158, 160))
plank_row = flow(
    [(0, PLANK), (0.08, PLANK), (0.24, ROW_NEAR), (0.3, ROW_NEAR), (0.46, PLANK), (0.56, PLANK),
     (0.72, ROW_FAR), (0.78, ROW_FAR), (0.94, PLANK), (1, PLANK)],
    SIDE_WEIGHT,
    far_limbs=True,
)

FEET_IN = (160, 203)
CROUCH = on_floor((122, 146), 58, FEET_IN, 0)
MAKER_RACK = stage((160, 105.3), -1, RACK, FEET_IN)
man_maker = flow(
    [
        (0, PLANK),
        (0.03, PLANK),
        (0.1, on_floor((143, 185), 82, PLANK_FEET, 70)),
        (0.17, PLANK),
        (0.24, ROW_NEAR),
        (0.3, PLANK),
        (0.37, ROW_FAR),
        (0.43, PLANK),
        (0.5, CROUCH),
        (0.53, CROUCH),
        (0.62, stage((133, 152), 18, RACK, FEET_IN)),
        (0.7, MAKER_RACK),
        (0.76, stage((160, 105.3), 0, OVERHEAD, FEET_IN)),
        (0.82, stage((160, 105.3), 0, OVERHEAD, FEET_IN)),
        (0.88, MAKER_RACK),
        (0.95, CROUCH),
        (1, PLANK),
    ],
    SIDE_WEIGHT,
    far_limbs=True,
)


def sit_up(u: float) -> list[Part]:
    hip = (150, 200)
    lean = mix(-90, 8, u)
    shoulder = shoulder_of(hip, lean)
    return [
        *trunk(hip, shoulder),
        *leg(hip, (206, 203)),
        *swung_arm(shoulder, 32 - lean, 150 - lean, "fig-limb fig-limb-support"),
    ]


# --- Warm-up and cool-down -------------------------------------------------------------


def march(u: float) -> list[Part]:
    hip = (140, 105.3)
    shoulder = shoulder_of(hip, 2)
    turn = math.sin(2 * math.pi * u)

    def side(lift: float, reach: float, css: str) -> tuple[list[Part], list[Part]]:
        knee = swing(hip, THIGH, 88 * lift)
        return (
            leg_through(hip, knee, swing(knee, SHIN, -8 * lift), css, 8 * lift),
            swung_arm(shoulder, reach, reach + 80, css),
        )

    near_leg, near_arm = side(max(turn, 0) ** 2, -32 * turn, NEAR)
    far_leg, far_arm = side(max(-turn, 0) ** 2, 32 * turn, FAR)
    return [*far_arm, *far_leg, *trunk(hip, shoulder), *near_leg, *near_arm]


def jumping_jack(t: float) -> list[Part]:
    u = (1 - math.cos(2 * math.pi * t)) / 2
    spread, raised = mix(3, 21, u), mix(10, 166, u)
    hop = 9 * abs(math.sin(2 * math.pi * t))
    y = 96 * (1 - math.cos(math.radians(spread))) - hop
    parts = []
    for side in (-1, 1):
        hip = (150 + 13 * side, 112 + y)
        knee = swing(hip, 48, side * spread)
        parts += [bone(BODY, knee, swing(knee, 48, side * spread), "shin"), bone(BODY, hip, knee)]
    parts += [
        place('<rect class="fig-chest" x="124" y="42" width="52" height="74" rx="17"/>', (0, y)),
        place('<circle class="fig-head" cx="150" cy="22" r="15"/>', (0, y)),
    ]
    for side in (-1, 1):
        parts += swung_arm((150 + 25 * side, 56 + y), side * raised, side * (raised + 5))
    return parts


def arm_circles(t: float) -> list[Part]:
    """One full circle up the front and over, then the same circle in reverse."""
    hip = (140, 105.3)
    shoulder = shoulder_of(hip, 0)
    angle = 180 * (1 - math.cos(2 * math.pi * t))
    return [*leg(hip, (140, 203)), *trunk(hip, shoulder), *swung_arm(shoulder, angle, angle + 4)]


def leg_swing(u: float) -> list[Part]:
    hip = (140, 105.3)
    shoulder = shoulder_of(hip, 0)
    angle = 8 + 36 * math.sin(2 * math.pi * u)
    knee = swing(hip, THIGH, angle)
    return [
        *arm(shoulder, (184, 108), FAR),
        *leg(hip, (140, 203), FAR),
        *trunk(hip, shoulder),
        *leg_through(hip, knee, swing(knee, SHIN, angle - 9), NEAR, 9 - angle),
        *arm(shoulder, (146, 100), "fig-limb fig-limb-support"),
    ]


WORM_FEET = (60, 203)
WORM_STAND = stage((60, 105.3), 2, (6, 81), WORM_FEET)
WORM_FOLD = on_floor((52, 107), 124, WORM_FEET, 0, hand=(118, 206), far_hand=(112, 206))
WORM_OUT = on_floor((106, 117), 104, (54, 197), 28, hand=(184, 206), far_hand=(158, 206))
WORM_BACK = on_floor((106, 117), 104, (54, 197), 28, hand=(158, 206), far_hand=(184, 206))
WORM_PLANK = on_floor((136, 155), 63, PLANK_FEET, 62, hand=(192, 206), far_hand=(192, 206))
inchworm = flow(
    [(0, WORM_STAND), (0.06, WORM_STAND), (0.2, WORM_FOLD), (0.32, WORM_OUT), (0.44, WORM_PLANK), (0.56, WORM_PLANK),
     (0.68, WORM_BACK), (0.8, WORM_FOLD), (0.95, WORM_STAND), (1, WORM_STAND)],
    far_limbs=True,
)


def quad_stretch(u: float) -> list[Part]:
    hip = (140, 105.3)
    shoulder = shoulder_of(hip, 1)
    knee = swing(hip, THIGH, mix(1, -5, u))
    ankle = swing(knee, SHIN, mix(0, -158, u))
    return [
        *arm(shoulder, (199, 66), FAR),
        *leg(hip, (140, 203), FAR),
        *trunk(hip, shoulder),
        *leg_through(hip, knee, ankle, NEAR, mix(0, 215, u)),
        *arm(shoulder, mix_point((146, 122), (ankle[0] - 3, ankle[1] - 4), u)),
    ]


def forward_fold(u: float) -> list[Part]:
    hip = mix_point((140, 105.3), (128, 107), u)
    shoulder = shoulder_of(hip, mix(2, 120, u))
    hand = mix_point((148, 124), (171, 204), u)
    return [*leg(hip, (140, 203), NEAR), *trunk(hip, shoulder), *arm(shoulder, hand, "fig-limb fig-limb-support")]


def hip_flexor_stretch(u: float) -> list[Part]:
    back_knee = (95, 207)
    hip = swing(back_knee, THIGH, 180 - mix(4, 40, u))
    shoulder = shoulder_of(hip, 0)
    front_knee, foot = bend(hip, (172, 203), THIGH, SHIN, 1)
    return [
        *leg_through(hip, front_knee, foot, FAR, 0),
        *trunk(hip, shoulder),
        *leg_through(hip, back_knee, (47, 206), NEAR, 180),
        *arm(shoulder, (front_knee[0] - 5, front_knee[1] - 8), "fig-limb fig-limb-support"),
    ]


def childs_pose(u: float) -> list[Part]:
    knee = (150, 207)
    hip = swing(knee, THIGH, mix(180, 246, u))
    shoulder = shoulder_of(hip, mix(88, 98, u))
    return [
        *leg_through(hip, knee, (102, 206), NEAR, 180),
        *trunk(hip, shoulder),
        *arm(shoulder, (243, 207), "fig-limb fig-limb-support"),
    ]


def cobra(u: float) -> list[Part]:
    hip = (120, 203)
    shoulder = shoulder_of(hip, mix(86, 44, u))
    return [
        *leg(hip, (22, 206), NEAR, toe=180),
        *trunk(hip, shoulder),
        *arm(shoulder, (178, 206), "fig-limb fig-limb-support"),
    ]


# --- Turning poses into SVG ----------------------------------------------------------


def transform(part: Part) -> str:
    text = f"translate({part['at'][0]:.1f}px, {part['at'][1]:.1f}px) rotate({part['angle']:.1f}deg)"
    return text if part["stretch"] is None else f"{text} scaleX({part['stretch']:.3f})"


def animate(pose: Callable[[float], list[Part]], timing: str, prefix: str = "move") -> tuple[str, str]:
    """Return the figure's SVG and the CSS that moves it. Each figure on a page needs its own prefix."""
    cycle = timing in ("cycle", "flow")
    count = {"cycle": SAMPLES * 2, "flow": FLOW_SAMPLES}.get(timing, SAMPLES)
    steps = [i / count for i in range(count + 1)]
    frames = [pose(t if cycle else t * t * (3 - 2 * t)) for t in steps]

    # Turn the short way round between samples instead of jumping by a full circle.
    for before, after in zip(frames, frames[1:]):
        for old, new in zip(before, after):
            new["angle"] = old["angle"] + (new["angle"] - old["angle"] + 180) % 360 - 180

    svg, css = [], []
    for index, part in enumerate(frames[0]):
        moves = [transform(frame_parts[index]) for frame_parts in frames]
        name = f"{prefix}-{index}"
        svg.append(f'<g class="{name}">{part["svg"]}</g>')
        if len(set(moves)) == 1:
            css.append(f".{name} {{ transform: {moves[0]}; }}")
            continue
        css.append(f".{name} {{ transform: {moves[0]}; animation: {name} var(--rep-time) linear infinite; }}")
        rows = []
        for i, (t, move) in enumerate(zip(steps, moves)):
            if 0 < i < count and moves[i - 1] == move == moves[i + 1]:
                continue  # Nothing moves here, so the keyframes either side are enough.
            if cycle:
                at = f"{100 * t:.4g}%"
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


def flow_diagram(pose, seconds, view_box, scenery, label, checkpoints, phases, view="Side view") -> dict[str, Any]:
    """Like diagram, but with a named cue for each stage: (percent when it starts, bold text, text)."""
    details = diagram(pose, "flow", view_box, scenery, label, checkpoints, None, None, "", view)
    css = [f".timing-flow {{ --rep-time: {seconds}s; }}"]
    for index, (start, *_) in enumerate(phases):
        end = phases[index + 1][0] if index + 1 < len(phases) else 100
        before = "0% { opacity: 0.4; } " if start else ""
        after = f"{end}%, 100% {{ opacity: 0.4; }}" if end < 100 else "100% { opacity: 1; }"
        css.append(f".phase-{index} {{ animation: phase-{index} var(--rep-time) step-end infinite; }}")
        css.append(f"@keyframes phase-{index} {{ {before}{start}% {{ opacity: 1; }} {after} }}")
    details["css"] += Markup("\n" + "\n".join(css))
    details["phases"] = [(bold, text) for _, bold, text in phases]
    return details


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
    "man-maker": flow_diagram(
        man_maker, 11, "15 -62 235 286", floor(25, 240),
        "Side view of a person doing a push-up on dumbbells, rowing each one, jumping the feet in, then lifting the dumbbells to the shoulders and overhead",
        ("Hips stay level during the rows", "Back stays straight as you lift", "Slow down when your form slips"),
        ((0, "1", "Push-up"), (17, "2", "Row each side"), (43, "3", "Jump feet in"), (53, "4", "Squat and stand"), (70, "5", "Press overhead"), (82, "6", "Back to the floor")),
    ),
    "push-press": flow_diagram(
        push_press, 5, "35 -64 215 288", floor(65, 220),
        "Side view of a person dipping slightly at the knees, then driving a barbell from the shoulders to overhead",
        ("Torso stays upright in the dip", "Legs start the press, arms finish it", "Bar finishes over the middle of your feet"),
        ((0, "Dip", "Bend knees slightly"), (30, "Drive", "Push up fast"), (54, "Hold", "Arms straight"), (70, "Lower", "Back to shoulders")),
    ),
    "thruster": flow_diagram(
        thruster, 5.5, "35 -64 215 288", floor(65, 220),
        "Side view of a person squatting with a barbell at the shoulders, then standing and pressing it overhead in one movement",
        ("Elbows stay up in the squat", "Heels stay on the floor", "Use the drive from your legs to press"),
        ((0, "Squat", "Bar at shoulders"), (40, "Drive", "Stand up fast"), (58, "Press", "Straight overhead"), (80, "Lower", "Back to shoulders")),
    ),
    "squat-clean": flow_diagram(
        squat_clean, 7, "35 -14 215 238", floor(65, 220),
        "Side view of a person lifting a barbell from the floor, catching it at the shoulders in a squat, then standing up",
        ("Back stays straight off the floor", "Bar stays close to your body", "Elbows whip forward to catch the bar"),
        ((0, "Pull", "Floor to hips"), (30, "Catch", "Drop into a squat"), (48, "Stand", "Elbows up"), (72, "Lower", "Back to the floor")),
    ),
    "alternating-plank-row": flow_diagram(
        plank_row, 6, "15 90 245 134", floor(25, 250),
        "Side view of a person in a high plank on two dumbbells, rowing one dumbbell and then the other",
        ("Hips stay level, no twisting", "Feet wide for balance", "Elbow travels back, close to your body"),
        ((0, "Row", "First arm"), (46, "Row", "Other arm")),
    ),
    "clean-and-jerk": flow_diagram(
        clean_and_jerk, 9, "35 -64 215 288", floor(65, 220),
        "Side view of a person lifting a barbell from the floor to the shoulders, then driving it overhead",
        ("Bar stays close to your body", "Stand fully before the jerk", "Finish with arms straight and body steady"),
        ((0, "Pull", "Floor to hips"), (22, "Catch", "Bar at shoulders"), (34, "Stand", "Get set"), (50, "Jerk", "Dip and drive overhead"), (80, "Lower", "Back to the floor")),
    ),
    "power-snatch": flow_diagram(
        power_snatch, 7, "35 -64 215 288", floor(65, 220),
        "Side view of a person lifting a barbell from the floor to overhead in one movement, catching it with slightly bent knees",
        ("Back stays straight off the floor", "Bar stays close to your body", "Catch with arms straight, knees soft"),
        ((0, "Pull", "Floor to hips"), (34, "Catch", "Straight overhead"), (52, "Stand", "Hold it steady"), (72, "Lower", "Back to the floor")),
    ),
    "sit-up": diagram(
        sit_up, "lift", "25 82 220 142", floor(35, 235),
        "Side view of a person lying with bent knees and arms crossed on the chest, curling up to sitting and lowering back down",
        ("Feet stay on the floor", "Chin stays off your chest", "Lower slowly, don’t drop"),
        ("Breathe out", "Curl up"), ("Breathe in", "Lower slowly"), "Top position",
    ),
    "box-jump": flow_diagram(
        box_jump, 6, "45 -58 225 282",
        floor(55, 260) + '<rect class="fig-box" x="176" y="166" width="72" height="47" rx="4"/>',
        "Side view of a person jumping from the floor onto a box, standing tall, then stepping back down",
        ("Land softly with knees bent", "Whole foot lands on the box", "Step down, don’t jump down"),
        ((0, "Load", "Swing arms back"), (20, "Jump", "Land softly"), (48, "Stand", "Tall on the box"), (68, "Step down", "One foot at a time")),
    ),
    "march-in-place": diagram(
        march, "cycle", "35 -10 210 234", floor(70, 215),
        "Side view of a person marching on the spot, lifting one knee at a time and swinging the arms",
        ("Stand tall, don’t lean back", "Lift each knee toward hip height", "Land softly on each foot"),
        ("Breathe", "Slow and steady"), ("Swing", "Opposite arm and leg"),
    ),
    "jumping-jack": flow_diagram(
        jumping_jack, 2.4, "35 -48 230 272", floor(70, 230),
        "Front view of a person jumping the feet apart while raising the arms overhead, then jumping back in",
        ("Land softly with soft knees", "Arms go all the way up", "Keep a steady rhythm"),
        ((0, "Out", "Feet wide, arms up"), (50, "In", "Feet together, arms down")), "Front view",
    ),
    "arm-circles": flow_diagram(
        arm_circles, 6, "35 -48 210 272", floor(70, 215),
        "Side view of a standing person making a full circle with a straight arm, then reversing it",
        ("Stand tall and stay still", "Shoulders stay relaxed", "Start small, then go bigger"),
        ((0, "Backward", "Up in front, down behind"), (50, "Forward", "Now reverse it")),
    ),
    "leg-swing": diagram(
        leg_swing, "cycle", "35 -10 220 234", floor(60, 235) + frame("M168 116H232M212 116V214"),
        "Side view of a person holding a rail and swinging one straight leg forward and back",
        ("Body stays upright and still", "Swing from the hip", "Keep it smooth, don’t kick"),
        ("Swing", "Forward and back"), ("Hold on", "Use a wall or rail"),
    ),
    "inchworm": flow_diagram(
        inchworm, 8, "10 -12 260 236", floor(20, 255),
        "Side view of a person folding forward, walking the hands out to a high plank, then walking them back and standing up",
        ("Bend your knees if you need to", "Take small steps with your hands", "Hips don’t sag in the plank"),
        ((0, "Fold", "Hands to the floor"), (20, "Walk out", "To a high plank"), (56, "Walk back", "Hands to your feet"), (80, "Stand", "Roll up slowly")),
    ),
    "standing-quad-stretch": diagram(
        quad_stretch, "hold", "35 -10 210 234", floor(70, 215) + frame("M207 214V20"),
        "Side view of a person with one hand on a wall, holding one foot up behind them to stretch the front of the thigh",
        ("Knees stay close together", "Knee points at the floor", "Stand tall, don’t arch your back"),
        ("Ease in", "Lift your foot"), ("Hold", "Breathe slowly"), "Hold position",
    ),
    "standing-forward-fold": diagram(
        forward_fold, "hold", "35 -10 210 234", floor(70, 225),
        "Side view of a person bending forward at the hips and letting the hands hang toward the floor",
        ("Knees stay slightly bent", "Bend from your hips", "Let your head and neck relax"),
        ("Breathe out", "Fold forward"), ("Hold", "Breathe slowly"), "Hold position",
    ),
    "kneeling-hip-flexor-stretch": diagram(
        hip_flexor_stretch, "hold", "10 45 220 179", floor(25, 215),
        "Side view of a person kneeling on one knee and shifting the hips forward to stretch the front of the hip",
        ("Chest stays tall", "Squeeze the glute of your back leg", "Front heel stays down"),
        ("Ease in", "Shift hips forward"), ("Hold", "Breathe slowly"), "Hold position",
    ),
    "childs-pose": diagram(
        childs_pose, "hold", "60 110 215 114", floor(75, 262),
        "Side view of a person moving from hands and knees to sitting back on the heels with the arms stretched forward",
        ("Hips sink toward your heels", "Arms reach long in front", "Forehead rests toward the floor"),
        ("Breathe out", "Sit back"), ("Hold", "Breathe slowly"), "Hold position",
    ),
    "cobra-stretch": diagram(
        cobra, "hold", "-10 100 250 124", floor(0, 230),
        "Side view of a person lying face down and gently pushing the chest up to stretch the front of the body",
        ("Hips stay on the floor", "Shoulders stay away from your ears", "Only rise as far as feels easy"),
        ("Breathe in", "Lift your chest"), ("Hold", "Breathe slowly"), "Hold position",
    ),
}

for exercise_id, details in DIAGRAMS.items():
    details["svg"] = Markup(
        re.sub(r"\[\[(\w+)\]\]", lambda marker: draw_muscles(exercise_id, marker[1]), details["svg"])
    )
