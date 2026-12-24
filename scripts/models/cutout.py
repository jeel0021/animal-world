"""Finds the separate things on a picture sheet and reads their outlines.
Sheets usually have four things side by side, the front view above and the side view below, both facing left when seen from the side."""
from kit import *

def runs(line, least=6, gap=2):
    """Start and end of every filled stretch."""
    out = []; on = None
    for i, q in enumerate(list(line)+[False]*(gap+1)):
        if q: on = [i, i] if on is None else [on[0], i]
        elif on and i-on[1] > gap: out.append((on[0], on[1]+1)); on = None
    return [q for q in out if q[1]-q[0] >= least]
class Sheet:
    def __init__(self, path, rows=2, limit=.05, columns=4):
        self.rgb = picture(path); h, w = self.rgb.shape[:2]; bg = np.median(np.concatenate([self.rgb[0], self.rgb[-1], self.rgb[:, 0], self.rgb[:, -1]]), 0); self.solid = np.abs(self.rgb-bg).max(2) > limit; s = self.solid
        for d in ((1, 0), (0, 1)): s = s & (np.roll(s, 1, d[0]) | np.roll(s, -1, d[0]))   # lone specks
        self.solid = s; cut = [0, h]
        if rows == 2: free = [i for i in range(int(h*.3), int(h*.7)) if s[i].sum() < 3]; cut = [0, int(np.median(free)) if free else h//2, h]
        self.boxes = []
        for a, b in zip(cut, cut[1:]):
            row = [(l, a+np.flatnonzero(s[a:b, l:r].any(1))[0], r, a+np.flatnonzero(s[a:b, l:r].any(1))[-1]+1) for l, r in runs(s[a:b].sum(0) > 1)]
            while len(row) < columns:   # two things touch: part the widest at its thinnest column
                i = max(range(len(row)), key=lambda i: row[i][2]-row[i][0]); l, t, r, b_ = row[i]; q = l+(r-l)//4; x = q+int(s[a:b, q:r-(r-l)//4].sum(0).argmin()); box = lambda l, r: (l, a+np.flatnonzero(s[a:b, l:r].any(1))[0], r, a+np.flatnonzero(s[a:b, l:r].any(1))[-1]+1); row[i:i+1] = [box(l, x), box(x+1, r)]
            while len(row) > columns:   # parts of one thing: join the closest neighbours
                i = min(range(len(row)-1), key=lambda i: row[i+1][0]-row[i][2]); p, q = row[i], row[i+1]; row[i:i+2] = [(p[0], min(p[1], q[1]), q[2], max(p[3], q[3]))]
            self.boxes.append(row)
    def cut(self, box, holes=False):
        """The picture of one thing with the background filled by its paint, and its mask. holes: keep gaps inside it open."""
        l, t, r, b = box; c, m = self.rgb[t:b, l:r], self.solid[t:b, l:r].copy()
        if not holes: a = np.maximum.accumulate(m, 1) & np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1]; m = a & (np.maximum.accumulate(m, 0) & np.maximum.accumulate(m[::-1], 0)[::-1])
        return spread(np.pad(c, ((1, 1), (1, 1), (0, 0)), 'edge'), 48, np.pad(m, 1))[1:-1, 1:-1], m
def thin(points, eps):
    """Drop points that lie on a straight line within eps."""
    p = np.asarray(points, float)
    if len(p) < 3: return list(range(len(p)))
    d = p[-1]-p[0]; n = np.linalg.norm(d); q = p-p[0]; off = np.linalg.norm(q-np.outer(q @ d/n**2, d), axis=1) if n > 1e-9 else np.linalg.norm(q, axis=1); i = int(off.argmax())
    return [0, len(p)-1] if off[i] <= eps else thin(p[:i+1], eps)[:-1]+[i+j for j in thin(p[i:], eps)]
def outline(mask, eps=1.6):
    """Walk round the biggest shape of a mask, clockwise as seen in the picture. Returns (x, y) corners in pixels."""
    m = np.pad(mask, 1); ys, xs = np.nonzero(m); i = np.lexsort((xs, ys))[0]; start = p = (ys[i], xs[i]); D = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]; d = 0; path = []
    for _ in range(m.size):
        path.append((p[1]-.5, p[0]-.5))
        for k in range(8):
            e = (d+6+k) % 8; q = (p[0]+D[e][0], p[1]+D[e][1])
            if m[q]: d = e; p = q; break
        if p == start: break
    far = int(np.argmax([math.hypot(x-path[0][0], y-path[0][1]) for x, y in path])); a, b = path[:far+1], path[far:]+path[:1]; return [a[i] for i in thin(a, eps)][:-1]+[b[i] for i in thin(b, eps)][:-1]
