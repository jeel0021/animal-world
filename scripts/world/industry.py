import math
import numpy as np


def place(put, W, area, any_road, STEP):
    """Place the industrial core, joined blue halls, and sparse outer yards.

    All positions are in concept pixels converted with W(). Uses its own RNG
    so edits here never perturb other regions.
    """
    rng = np.random.default_rng(918)
    placed = 0

    def yaw_to_road(px, pz):
        j, i = np.clip(int((W(px, pz)[1])), 0, 0), 0
        # Slight jitter only; callers pass explicit yaw for joined halls.
        return float(rng.uniform(-0.18, 0.18))

    # Core plant group: blocks, towers, single striped chimney, pipe yards.
    for kind, spots in (
        ('plant_block', [(712, 876), (738, 878)]),
        ('plant_tower', [(762, 880), (806, 857), (744, 872), (790, 940)]),
        ('chimney', [(784, 918)]),
        ('pipe_yard', [(756, 905), (775, 945), (800, 968)]),
    ):
        for px, pz in spots:
            placed += bool(put(kind, *W(px, pz), yaw_to_road(px, pz), road=5))

    # Two tank clusters near (824, 926) and (850, 927).
    for ox, oz in [(824, 926), (824, 932), (830, 926), (830, 932),
                   (850, 927), (856, 927)]:
        placed += bool(put('storage_tank', *W(ox, oz), 0.0, road=5))

    # Large joined blue roofs south of the core, sharing yaw so walls meet.
    for x, z, yaw, kind, offsets in (
        (752, 957, 0.0, 'blue_shed', [(-10, 0), (10, 0)]),
        (777, 996, 0.0, 'factory', [(-12, 0), (12, 0)]),
    ):
        wx, wz = W(x, z)
        cs, sn = math.cos(yaw), math.sin(yaw)
        for ox, oz in offsets:
            placed += bool(put(kind, wx + ox * cs - oz * sn, wz + ox * sn + oz * cs, yaw, road=6))

    # Outer ring: fewer, larger warehouse and grey_hall groups.
    for px, pz in [(700, 962), (752, 1030), (795, 1022)]:
        placed += bool(put('grey_hall', *W(px, pz), yaw_to_road(px, pz), road=6))
    for px, pz, kind in (
        (722, 995, 'warehouse'), (702, 1018, 'warehouse'),
        (824, 982, 'warehouse'), (842, 998, 'blue_shed'),
        (692, 922, 'warehouse'), (832, 886, 'blue_shed'),
    ):
        placed += bool(put(kind, *W(px, pz), yaw_to_road(px, pz), road=9))

    print('Industry placed', placed)
    return placed
