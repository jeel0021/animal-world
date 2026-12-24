"""Places the Suryanagar skyline: one dense glass cluster north of the main road
and a second smaller group west of the stadium, with heights tapering outwards."""

import math
import numpy as np


# Core-to-edge skyline rings in concept pixels (x, y).
_CORE = [
    ("tower_spire", (741, 550)),
    ("tower_slant", (714, 540)),
    ("tower_slant", (766, 562)),
    ("tower_glass", (714, 568)),
    ("tower_glass", (768, 536)),
    ("tower_fins", (790, 558)),
    ("tower_fins", (694, 556)),
    ("tower_fins", (744, 582)),
]

_MID = [
    ("tower_round", (778, 586)),
    ("tower_round", (702, 592)),
    ("tower_slab", (676, 570)),
    ("tower_slab", (798, 530)),
    ("tower_flats", (682, 526)),
    ("tower_flats", (752, 516)),
    ("tower_flats", (804, 588)),
    ("tower_round", (775, 640)),
    ("tower_round", (672, 640)),
    ("tower_flats", (806, 640)),
    ("tower_flats", (806, 716)),
]

# Second small cluster west of the stadium (640-690, 700-770).
_WEST = [
    ("tower_slab", (646, 718)),
    ("tower_flats", (684, 712)),
    ("tower_fins", (641, 610)),
    ("tower_slab", (640, 574)),
]

_EDGE_OFFICES = [
    ("office_wing", (690, 812)),
    ("office", (742, 588)),
    ("office", (640, 573)),
    ("office", (670, 545)),
    ("office", (766, 530)),
    ("office", (806, 612)),
    ("office", (640, 775)),
    ("office", (648, 812)),
    ("office", (640, 655)),
    ("office_small", (724, 655)),
    ("office_small", (742, 604)),
    ("office_small", (800, 622)),
    ("office_small", (816, 630)),
    ("office_small", (660, 770)),
    ("office_small", (655, 796)),
    ("office_small", (672, 545)),
    ("office_small", (766, 530)),
    ("office_small", (690, 640)),
    ("office_small", (650, 640)),
    ("office_small", (700, 612)),
]


def _yaw_to_street(px, pz, cell, gx_r, gz_r, rng):
    j, i = cell(px, pz)
    return math.atan2(-gx_r[j, i], -gz_r[j, i]) + float(rng.uniform(-0.22, 0.22))


def place_skyline(W, cell, area, any_road, STEP, SIZE, claim, put):
    """Places the Suryanagar tower clusters and edge offices."""
    rng = np.random.default_rng(735)
    gz_r, gx_r = np.gradient(any_road, STEP)
    placed = 0

    for kind, (px, py) in (*_CORE, *_MID, *_WEST, *_EDGE_OFFICES):
        yaw = _yaw_to_street(px, py, cell, gx_r, gz_r, rng)
        road_pad = 9 if kind.startswith("tower_") else 5
        for t in range(95):
            a = t * 2.4
            q = 1.1 * math.sqrt(t) * 2
            x, z = W(px + q * math.cos(a), py + q * math.sin(a))
            if put(kind, x, z, yaw, road=road_pad):
                if kind.startswith("tower_"):
                    placed += 1
                break
            if t == 60 and road_pad > 5:
                road_pad = 5

    # Fill remaining organic gaps inside the main skyline cluster (target ~36-42 towers total).
    target = 38
    cx, cy = 742.0, 555.0
    for _ in range(180):
        if placed >= target:
            break
        px = float(rng.uniform(682, 804))
        pz = float(rng.uniform(508, 608))
        j, i = cell(px, pz)
        if not area["city"][j, i]:
            continue
        dist = math.hypot(px - cx, pz - cy)
        if dist < 24:
            kind = str(rng.choice(["tower_slant", "tower_glass", "tower_fins"]))
        elif dist < 44:
            kind = str(rng.choice(["tower_round", "tower_slab", "tower_flats"]))
        else:
            kind = "tower_flats"
        yaw = _yaw_to_street(px, pz, cell, gx_r, gz_r, rng)
        w, dep, _ = SIZE[kind]
        x, z = W(px, pz)
        if claim(x - math.sin(yaw) * dep / 2, z - math.cos(yaw) * dep / 2, w + 22, dep + 22, yaw):
            if put(kind, x, z, yaw, road=9):
                placed += 1

    print("Skyline towers placed:", placed)
    return placed
