"""Walls that face inwards. Pictures from Blender show both sides of a wall, the game shows only its front, so such a wall is a hole there.
Used by check_model.py. Rays from 36 directions: what they meet first must face them, or have its other side right behind it."""
import math
from mathutils import Vector as V
def wrong(points, tree, side=61):
    """Share of the visible surface that shows its back, in %, and the worst faces."""
    lo, hi = V([min(p[i] for p in points) for i in range(3)]), V([max(p[i] for p in points) for i in range(3)]); mid = (lo+hi)/2; far = max((hi-lo).length, .01); seen = 0; bad = {}
    for turn in range(7, 360, 30):
        for up in (3, 25, 55):
            t, u = math.radians(turn), math.radians(up); d = -V((math.cos(t)*math.cos(u), math.sin(t)*math.cos(u), math.sin(u))); x = d.cross(V((0, 0, 1))).normalized(); y = x.cross(d)
            for i in range(side):
                for j in range(side):
                    at, no, face, _ = tree.ray_cast(mid-d*far+x*far*((i+.5)/side-.5)+y*far*((j+.5)/side-.5), d)
                    if at is None: continue
                    seen += 1
                    if no.dot(d) > .02:
                        back = tree.ray_cast(at+d*far*1e-5, d, max(.03, far*.002))
                        if (back[0] is None or back[1].dot(d) > -.02) and not any(q[1].dot(d) < -.02 for q in tree.find_nearest_range(at, far*1e-5)): bad[face] = bad.get(face, 0)+1
    return 100*sum(bad.values())/max(seen, 1), sorted(bad, key=lambda f: -bad[f])[:18]
