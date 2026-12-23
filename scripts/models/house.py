"""Buildings from one picture with a front view on the left and a side view on the right, front towards the left.
Everything is measured in picture pixels. d is the depth in side-view pixels behind the front wall, negative towards the street.
The origin is on the ground in the middle of the front wall, so a house is placed by its door line."""
from kit import *

class House:
    def __init__(self, name, folder, picture, s, front, side, cx, ground, wall, plain, dark, span, detail=1.0, size=1024):
        """s: metres per pixel. front, side: crops (left, top, right, bottom). plain: a clean patch of the side view for roofs and backs. dark: a dark pixel of the front view. span: left and right end of the wall in the front view, and its depth."""
        self.span = span
        start(); self.name, self.folder, self.s, self.cx, self.g, self.w, self.plain = name, folder, s, cx, ground, wall, plain
        self.A = Atlas(dict(front=(picture, *front, 1), side=(picture, *side, detail)), size); self.M = material(name, self.A, metal=.25); self.root = pivot(name, (0, 0, 0)); self.m = Mesh(None); self.m.edge = .45; self.cols = 0
        self.dark = self.dot(*dark)
    def dot(self, px, py, crop='front'): return lambda pts, n=None: [self.A.uv(crop, px, py)]*len(pts)
    def at(self, px, py, d): return V(((px-self.cx)*self.s, d*self.s, (self.g-py)*self.s))
    def front(self, pts, n=None): return [self.A.uv('front', self.cx+p.x/self.s, self.g-p.z/self.s) for p in pts]
    def side(self, pts, n=None): return [self.A.uv('side', self.w+p.y/self.s, self.g-p.z/self.s) for p in pts]
    def flat(self, pts, n=None):
        """Roofs: the plain patch laid over the whole face at one even scale."""
        l, t, r, b = self.plain; q = [(p.x if abs(n.x) < .7 else p.y, p.y if abs(n.z) > .5 else -p.z) for p in pts]; (u0, v0), (u1, v1) = map(min, zip(*q)), map(max, zip(*q))
        k = min((r-l)/max(u1-u0, .01), (b-t)/max(v1-v0, .01), 1/self.s); return [self.A.uv('side', l+(u-u0)*k, t+(v-v0)*k) for u, v in q]
    def back(self, pts, n=None):
        """The back wall shows the side view again, spread over its width, so every ledge meets its neighbour at the corner."""
        a, b, d = self.span; return [self.A.uv('side', self.w+2+(self.cx+p.x/self.s-a)/(b-a)*(d-4), self.g-p.z/self.s) for p in pts]
    def paint(self, top=None, sides=None, under=None, face=None):
        return lambda pts, n: (face or self.front)(pts) if n.y < -.25 else self.back(pts) if n.y > .7 else (sides or self.side)(pts, n) if abs(n.x) > .7 else (under or self.dark)(pts, n) if n.z < -.3 else (top or self.flat)(pts, n)
    def part(self, px0, px1, outline, **k):
        """Side-view outline of (d, py) points pulled from px0 to px1."""
        a = [self.at(px0, y, d) for d, y in outline]; b = [self.at(px1, y, d) for d, y in outline]; p = self.paint(**k)
        if sum(a[i-1].y*a[i].z-a[i].y*a[i-1].z for i in range(len(a))) > 0: a.reverse(); b.reverse()
        self.m.face(a, p, True); self.m.face(b[::-1], p, True)
        for i in range(len(a)): self.m.face([a[i-1], b[i-1], b[i], a[i]], p, True)
    def block(self, px0, px1, py0, py1, d0, d1, **k): self.part(px0, px1, [(d0, py0), (d0, py1), (d1, py1), (d1, py0)], **k)
    def cover(self, px0, px1, py0, py1, paint, d=-1.5):
        """Paint over things that stand in front of the wall in the picture, so they do not show twice."""
        self.m.face([self.at(px0, py1, d), self.at(px1, py1, d), self.at(px1, py0, d), self.at(px0, py0, d)], paint, True)
    def parapet(self, px0, px1, py0, py1, d0, d1, t=14):
        self.block(px0, px1, py0, py1, d0, d0+t); self.block(px0, px1, py0, py1, d1-t, d1)
        for a, b in ((px0, px0+t), (px1-t, px1)): self.block(a, b, py0, py1, d0+t, d1-t)
    def round(self, px, d, profile, segs=12, paint=None):
        """Turned shape standing at px, d. profile: (py, radius in pixels) from the bottom up."""
        c = self.at(px, self.g, d); self.m.lathe(c, (0, 0, 1), [((self.g-y)*self.s, r*self.s) for y, r in profile], segs, paint or self.front)
    def tube(self, points, r, paint=None): self.m.tube([self.at(*p) for p in points], r, 5, paint or self.dark, False)
    def solid(self, px0, px1, py0, d0, d1, py1=None):
        """A box you cannot walk through."""
        c = Mesh(lambda pts, n: [(0, 0)]*len(pts)); a, b = self.at(px0, self.g if py1 is None else py1, d0), self.at(px1, py0, d1); c.box(a, b); self.cols += 1; c.build(f'Solid{self.cols}-convcolonly', self.M, self.root)
    def save(self): self.m.build('Body', self.M, self.root); save(self.name, self.folder)
