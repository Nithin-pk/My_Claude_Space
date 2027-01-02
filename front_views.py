"""Front views of the figures in diagrams.py.

A front view keeps the height of every joint from the side pose and adds how far it sits
from the middle of the body, so both views always move together. In a side pose the person
faces right, so a bigger x there means closer to the viewer here. Here x=0 is the middle of
the body, and the limbs nearest in the side view are on the left.
"""

import math
import re
from typing import Any, Callable

from markupsafe import Markup

import diagrams as side
from diagrams import DIAGRAMS, ROUND_WEIGHT, SAMPLES, SIDE_WEIGHT, Part, Point, bend, floor, frame, mix, pad, place
from muscles import draw_front_muscles

SHOULDER, HIP = 25, 12
LENGTHS = {"upper_arm": 42, "forearm": 40, "thigh": 50, "shin": 48, "foot": 26}
# Parts at the same depth are drawn in this order, last on top.
LAYERS = {"torso": 0, "head": 2, "foot": 6, "shin": 7, "thigh": 8, "upper_arm": 12, "forearm": 13, "weight": 30}

BARBELL = (
    '<path class="fig-handle" d="M-94 0H94"/>'
    '<rect class="fig-weight" x="-84" y="-22" width="9" height="44" rx="3"/>'
    '<rect class="fig-weight" x="75" y="-22" width="9" height="44" rx="3"/>'
)

UPRIGHT_WEIGHT = f'<g transform="rotate(90)">{SIDE_WEIGHT}</g>'


def handle(half_width: int) -> str:
    return f'<path class="fig-handle" d="M-{half_width} 0H{half_width}"/>'


# --- Side poses for the exercises whose side view is drawn by hand in a template -------


def squat(u: float) -> list[Part]:
    knee = side.swing((140, 203), 48, 180 - mix(2, 32, u))
    hip = side.swing(knee, 50, 180 - mix(-2, -80, u))
    shoulder = side.shoulder_of(hip, mix(2, 38, u))
    reach = mix(10, 95, u)
    return [
        *side.leg_through(hip, knee, (140, 203), side.NEAR, 0),
        *side.trunk(hip, shoulder),
        *side.swung_arm(shoulder, reach, reach, "fig-limb fig-limb-support"),
    ]


def lunge(u: float) -> list[Part]:
    t = 0.5 - math.sin(math.asin(1 - 2 * u) / 3)  # Undo the easing: this lunge eases each half.
    step, drop = (min(max(2 * t - i, 0), 1) for i in (0, 1))
    step, drop = (s * s * (3 - 2 * s) for s in (step, drop))
    hip = 97 + 50 * step + 4 * drop, 106 + 17 * step + 30 * drop
    back = 95 + 5.5 * step + 9 * drop, 203 - 10.3 * step - 5.7 * drop
    return [
        *side.leg(hip, back, side.FAR, toe=30 * step + 28 * drop),
        *side.trunk(hip, side.shoulder_of(hip, 0)),
        *side.leg(hip, (95 + 104 * step, 203 - 14 * math.sin(math.pi * step)), side.NEAR),
        *side.swung_arm(side.shoulder_of(hip, 0), -35, 45, "fig-limb fig-limb-support"),
    ]


def deadlift(u: float) -> list[Part]:
    floor_pull, knees, standing = (18, -62, 64), (3, -30, 58), (0, 0, 0)
    before, after, part = (floor_pull, knees, 2 * u) if u < 0.5 else (knees, standing, 2 * u - 1)
    shin, thigh, lean = (mix(a, b, part) for a, b in zip(before, after))
    knee = side.swing((140, 203), 48, 180 - shin)
    hip = side.swing(knee, 50, 180 - thigh)
    shoulder = side.shoulder_of(hip, lean)
    hang = mix(-9, 9, u)
    return [
        *side.leg_through(hip, knee, (140, 203), side.BODY, 0),
        *side.trunk(hip, shoulder),
        *side.swung_arm(shoulder, hang, hang),
    ]


def curl(u: float) -> list[Part]:
    shoulder = (150, 43.3)
    return [
        *side.leg((150, 105.3), (150, 203)),
        *side.trunk((150, 105.3), shoulder),
        *side.swung_arm(shoulder, 0, mix(10, 140, u)),
    ]


def bent_over_row(u: float) -> list[Part]:
    hip, shoulder = (121.7, 112.2), (174, 82)
    return [
        *side.leg(hip, (140, 203)),
        *side.trunk(hip, shoulder),
        *side.swung_arm(shoulder, -75 * u, mix(5, 0, u)),
    ]


def push_up(u: float) -> list[Part]:
    turn = math.radians(20.3 * u)

    def turned(x: float, y: float) -> Point:
        """The whole body tips forward around the toes, which are at (0, 207)."""
        return x * math.cos(turn) - y * math.sin(turn), 207 + x * math.sin(turn) + y * math.cos(turn)

    hip, shoulder = turned(97, -61), turned(155, -86)
    return [
        *side.leg(hip, turned(5, -22), toe=75),
        *side.trunk(hip, shoulder, head=turned(183, -98)),
        *side.arm(shoulder, (152, 205)),
    ]


# --- Turning a side pose to face the viewer --------------------------------------------


def limb(name: str, css: str, start: Point, end: Point, marker: bool) -> Part:
    """A limb that gets shorter as it points at the viewer."""
    length = LENGTHS[name]
    svg = f'<path class="{css}" d="M0 0H{length}"/>' + (f"[[{name}]]" if marker and name != "foot" else "")
    part = place(svg, start, math.degrees(math.atan2(end[1] - start[1], end[0] - start[0])))
    return part | {"stretch": math.dist(start, end) / length}


def joint(css: str, at: Point) -> Part:
    return place(f'<path class="{css}" d="M0 0h.01"/>', at)


def turn_to_front(
    pose: Callable[[float], list[Part]],
    hand: Any = 30,
    elbow_out: float = 0,
    elbow_at: float | None = None,
    flare: bool = False,
    foot: Any = 15,
    knee_out: float = 10,
    weight: str = "",
    one_weight: bool = False,
    bar: str = "",
    cable_from: float | None = None,
    both: bool = False,
    leg_css: str = "",
    torso_muscles: str = "torso",
) -> Callable[[float], list[Part]]:
    """Distances are from the middle of the body. hand and foot can be a (near, far) pair.

    flare bends the arms out to the sides instead of forward. elbow_at keeps the elbows at one
    distance; elbow_out moves them out as the arms bend. both gives the far limbs the
    same colours and muscles as the near ones. torso_muscles is the set of shapes to show, if any.
    """

    def width(value: Any, u: float, far: bool) -> float:
        value = value(u) if callable(value) else value
        return value[far] if isinstance(value, tuple) else value

    def layered(u: float) -> list[tuple[float, Part]]:
        parts: dict[Any, Part] = {}
        for part in pose(u):
            if name := part.get("name"):
                parts[name, "fig-limb-far" in part.get("css", "")] = part

        drawn = []

        def add(name: str, depth: float, *new: Part) -> None:
            drawn.extend((depth + LAYERS[name], part) for part in new)

        torso, head = parts["torso", False], parts["head", False]
        (low_x, low_y), (high_x, high_y) = torso["at"], torso["end"]
        top, tall = min(low_y, high_y) - 14, abs(low_y - high_y) + 25
        marker = f"[[{torso_muscles}]]" if torso_muscles else ""
        chest = place(f'<rect class="fig-chest" y="-26" width="74" height="52" rx="17"/>{marker}', (0, top), 90)
        add("torso", (low_x + high_x) / 2, chest | {"stretch": tall / 74})
        add("head", head["at"][0], place(head["svg"], (0, head["at"][1])))

        hands = []
        for far in (False, True):
            sign = 1 if far else -1

            def find(name: str) -> tuple[Part, str, bool]:
                own = (name, far) in parts
                part = parts[name, far if own else not far]
                css = part["css"].replace(" fig-limb-far", "") if both else part["css"]
                return part, css, both or not far or not own

            thigh, thigh_css, lit = find("thigh")
            shin, shin_css, _ = find("shin")
            thigh_css, shin_css = leg_css or thigh_css, leg_css or shin_css
            shoe, _, _ = find("foot")
            hip_y, knee_y, ankle_y = thigh["at"][1], thigh["end"][1], shin["end"][1]
            foot_x = width(foot, u, far)
            bent = 1 - math.dist(thigh["at"], shin["end"]) / 98
            hip_at = sign * HIP, hip_y
            knee = sign * ((HIP + foot_x) / 2 + knee_out * bent), knee_y
            ankle = sign * foot_x, ankle_y
            a = math.radians(shoe["angle"])
            # Feet turn out a little. 208 is where a foot rests on the floor.
            heel = ankle[0] - sign * 2, min(ankle_y - 4 * math.sin(a) + 5 * math.cos(a), 208)
            toe = ankle[0] + sign * 9, min(ankle_y + 22 * math.sin(a) + 5 * math.cos(a), 208)
            shin_depth = (shin["at"][0] + shin["end"][0]) / 2
            add("foot", shin["end"][0], limb("foot", shin_css, heel, toe, False))
            add("shin", shin_depth, limb("shin", shin_css, knee, ankle, lit), joint(shin_css, ankle))
            add("thigh", (thigh["at"][0] + thigh["end"][0]) / 2, joint(thigh_css, knee), limb("thigh", thigh_css, hip_at, knee, lit))

            upper, arm_css, lit = find("upper_arm")
            shoulder = sign * SHOULDER, upper["at"][1]
            upper_depth = (upper["at"][0] + upper["end"][0]) / 2
            hand_x = width(hand, u, far)
            if ("forearm", False) not in parts:
                end = sign * hand_x, upper["end"][1]
                add("upper_arm", upper_depth, joint(arm_css, shoulder), limb("upper_arm", arm_css, shoulder, end, lit), joint(arm_css, end))
                continue
            lower, _, _ = find("forearm")
            wrist_y = lower["end"][1]
            if flare:
                start, end = (SHOULDER, shoulder[1]), (hand_x, wrist_y)
                elbow = max((bend(start, end, 42, 40, way)[0] for way in (-1, 1)), key=sum)
                elbow = sign * elbow[0], elbow[1]
            else:
                bent = 1 - math.dist(upper["at"], lower["end"]) / 82
                out = (SHOULDER + hand_x) / 2 + elbow_out * bent if elbow_at is None else elbow_at
                elbow = sign * out, upper["end"][1]
            wrist = sign * hand_x, wrist_y
            lower_depth = (lower["at"][0] + lower["end"][0]) / 2
            add("upper_arm", upper_depth, joint(arm_css, shoulder), limb("upper_arm", arm_css, shoulder, elbow, lit))
            add("forearm", lower_depth, joint(arm_css, elbow), limb("forearm", arm_css, elbow, wrist, lit), joint(arm_css, wrist))
            hands.append((lower["end"][0], wrist))

        if weight:
            for depth, at in hands[:1] if one_weight else hands:
                add("weight", depth, place(weight, at))
        if bar:
            depth, (_, y) = hands[0]
            if cable_from is not None:
                add("weight", depth, side.cable((0, cable_from), (0, y)))
            add("weight", depth, place(bar, (0, y)))
        return drawn

    # Whatever is closest to the viewer for most of the movement goes on top.
    frames = [layered(i / SAMPLES) for i in range(SAMPLES + 1)]
    depths = [sum(frame_parts[i][0] for frame_parts in frames) for i in range(len(frames[0]))]
    order = sorted(range(len(depths)), key=lambda i: depths[i])

    def front(u: float) -> list[Part]:
        parts = layered(u)
        return [parts[i][1] for i in order]

    return front


def front_view(exercise_id, pose, behind="", before="", view="Front view", timing="", view_box="", label="", **widths) -> dict[str, Any]:
    """behind and before are equipment drawn behind and in front of the figure."""
    details = DIAGRAMS.get(exercise_id) or {"timing": timing, "view_box": view_box, "label": label}
    _, top, wide, tall = details["view_box"].split()
    svg, css = side.animate(turn_to_front(pose, **widths), details["timing"], "front")
    svg = re.sub(r"\[\[(\w+)\]\]", lambda marker: draw_front_muscles(exercise_id, marker[1]), svg)
    return {
        "svg": Markup(floor(-75, 75) + behind + svg + before),
        "css": Markup(css),
        "view_box": f"{-float(wide) / 2:g} {top} {wide} {tall}",
        "label": details["label"].replace("Side view of", f"{view} of", 1),
        "view": view,
        # The colour key promises highlighted muscles, so say where to find hidden ones.
        "main_hidden": 'class="fig-muscle"' not in svg,
    }


SEAT = pad(-28, 160, 56) + frame("M0 172V214M-20 214H20")
FEET = "View from the feet"
LEGS_IN_FRONT = "fig-limb fig-limb-support"  # Lighter, to stand out from the body behind them.
HANDS_ON_HIPS = {"hand": 17, "elbow_out": 90}
BAR_AT_SHOULDERS = {"hand": 31, "elbow_out": 6, "foot": 19, "knee_out": 24, "bar": BARBELL}


def pressing(u: float) -> float:
    return mix(54, 32, u)


FRONT_VIEWS = {
    "bodyweight-squat": front_view(
        "bodyweight-squat", squat, hand=22, foot=20, knee_out=24, timing="lower", view_box="45 -8 230 230",
        label="Side view of a person squatting with the knees in line with the toes, then standing back up",
    ),
    "bodyweight-lunge": front_view(
        "bodyweight-lunge", lunge, **HANDS_ON_HIPS, timing="lower", view_box="40 -6 230 228",
        label="Side view of a person stepping forward and lowering with the feet hip-width apart, then pushing back to standing",
    ),
    "barbell-deadlift": front_view(
        "barbell-deadlift", deadlift, hand=30, knee_out=12, bar=BARBELL, timing="lift", view_box="35 -8 230 230",
        label="Side view of a person lifting a barbell from the floor to standing, hands just outside the knees",
    ),
    "dumbbell-biceps-curl": front_view(
        "dumbbell-biceps-curl", curl, hand=32, elbow_at=30, weight=SIDE_WEIGHT, timing="lift", view_box="45 -8 230 230",
        label="Side view of a standing person curling dumbbells with the elbows close to the sides",
    ),
    "bent-over-dumbbell-row": front_view(
        "bent-over-dumbbell-row", bent_over_row, hand=33, elbow_at=35, weight=SIDE_WEIGHT, timing="lift", view_box="35 32 230 190",
        label="Side view of a person leaning forward and pulling dumbbells up beside the ribs",
    ),
    "push-up": front_view(
        "push-up", push_up, hand=36, elbow_out=36, torso_muscles="chest", timing="lower", view_box="-25 85 255 145",
        label="Side view of a person doing a push-up with the hands just wider than the shoulders",
    ),
    "lat-pulldown": front_view(
        "lat-pulldown", side.lat_pulldown, frame("M-84 214V-42H84V214") + SEAT, pad(-30, 130, 60, 10),
        hand=54, flare=True, foot=22, bar=handle(68), cable_from=-38,
    ),
    "seated-dumbbell-shoulder-press": front_view(
        "seated-dumbbell-shoulder-press", side.seated_shoulder_press, pad(-20, 62, 40, 98) + SEAT,
        hand=pressing, flare=True, foot=22, weight=SIDE_WEIGHT,
    ),
    "single-arm-dumbbell-row": front_view(
        "single-arm-dumbbell-row", side.single_arm_row, pad(-4, 162, 40) + frame("M4 174V214M28 174V214"),
        hand=(32, 18), elbow_at=32, foot=(22, 14), weight=ROUND_WEIGHT, one_weight=True,
    ),
    "cable-triceps-pushdown": front_view(
        "cable-triceps-pushdown", side.triceps_pushdown, frame("M-70 214V-24H70V214"),
        hand=15, elbow_at=30, bar=handle(24), cable_from=-20,
    ),
    "plank": front_view("plank", side.plank, hand=22, elbow_at=25, torso_muscles=""),
    "seated-leg-press": front_view(
        "seated-leg-press", side.leg_press, '<rect class="bench-pad" x="-32" y="72" width="64" height="98" rx="10"/>' + frame("M-24 172V214M24 172V214"),
        hand=36, foot=20, knee_out=14,
    ),
    "goblet-squat": front_view("goblet-squat", side.goblet_squat, hand=8, elbow_out=20, foot=20, knee_out=24, bar=UPRIGHT_WEIGHT),
    "romanian-deadlift": front_view("romanian-deadlift", side.romanian_deadlift, hand=28, weight=SIDE_WEIGHT),
    "reverse-lunge": front_view("reverse-lunge", side.reverse_lunge, **HANDS_ON_HIPS),
    "standing-calf-raise": front_view("standing-calf-raise", side.calf_raise),
    "glute-bridge": front_view("glute-bridge", side.glute_bridge, hand=40, knee_out=4, view=FEET),
    "dead-bug": front_view("dead-bug", side.dead_bug, hand=32, foot=12, knee_out=0, view=FEET),
    "incline-dumbbell-chest-press": front_view(
        "incline-dumbbell-chest-press", side.incline_press, pad(-20, 78, 40, 92) + frame("M0 172V214M-20 214H20"),
        hand=pressing, flare=True, foot=24, weight=SIDE_WEIGHT,
    ),
    "seated-cable-row": front_view(
        "seated-cable-row", side.cable_row, pad(-28, 160, 56) + frame("M-20 172V214M20 172V214"),
        hand=10, elbow_at=33, foot=18, leg_css=LEGS_IN_FRONT, bar=handle(18),
    ),
    "hammer-curl": front_view("hammer-curl", side.hammer_curl, hand=31, elbow_at=30, weight=ROUND_WEIGHT),
    "farmers-walk": front_view("farmers-walk", side.farmers_walk, hand=35, foot=12, both=True, weight=ROUND_WEIGHT),
    "man-maker": front_view("man-maker", side.man_maker, hand=32, elbow_out=12, foot=19, knee_out=20, both=True, torso_muscles="chest", weight=ROUND_WEIGHT),
    "push-press": front_view("push-press", side.push_press, **BAR_AT_SHOULDERS),
    "thruster": front_view("thruster", side.thruster, **BAR_AT_SHOULDERS),
    "squat-clean": front_view("squat-clean", side.squat_clean, **BAR_AT_SHOULDERS),
    "clean-and-jerk": front_view("clean-and-jerk", side.clean_and_jerk, **BAR_AT_SHOULDERS),
    "power-snatch": front_view("power-snatch", side.power_snatch, **(BAR_AT_SHOULDERS | {"hand": 52})),
    "alternating-plank-row": front_view(
        "alternating-plank-row", side.plank_row, hand=30, elbow_at=32, foot=34, both=True, torso_muscles="", weight=ROUND_WEIGHT,
    ),
    "sit-up": front_view("sit-up", side.sit_up, hand=-10, elbow_at=30, foot=20, leg_css=LEGS_IN_FRONT, view=FEET),
    "box-jump": front_view(
        "box-jump", side.box_jump, before='<rect class="fig-box" x="-42" y="166" width="84" height="47" rx="4"/>',
        knee_out=14, both=True,
    ),
    "march-in-place": front_view("march-in-place", side.march, elbow_at=31, both=True),
    "arm-circles": front_view("arm-circles", side.arm_circles),
    "leg-swing": front_view("leg-swing", side.leg_swing, frame("M24 116H76M62 116V214"), hand=(18, 38), elbow_out=80),
    "inchworm": front_view("inchworm", side.inchworm, hand=27, both=True, torso_muscles=""),
    "standing-quad-stretch": front_view("standing-quad-stretch", side.quad_stretch, hand=(16, 34)),
    "standing-forward-fold": front_view("standing-forward-fold", side.forward_fold, hand=22),
    "kneeling-hip-flexor-stretch": front_view(
        "kneeling-hip-flexor-stretch", side.hip_flexor_stretch, hand=(-6, 18), elbow_out=60, foot=(14, 14),
    ),
    "childs-pose": front_view("childs-pose", side.childs_pose, hand=25, foot=12),
    "cobra-stretch": front_view("cobra-stretch", side.cobra, hand=34, elbow_out=20),
}
