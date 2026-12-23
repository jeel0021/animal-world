"""Buildings from one picture with a front view on the left and a side view on the right, front towards the left.
Everything is measured in picture pixels. d is the depth in side-view pixels behind the front wall, negative towards the street.
The origin is on the ground in the middle of the front wall, so a house is placed by its door line."""
from kit import *
TOPS = (('tower_flats', 'tower_glass', 'tower_round', 'office'), ('mall', 'city_shops', 'metro_station', 'stadium'), ('village_house', 'village_hut', 'farm_barn', 'lake_house'), ('beach_house', 'beach_cafe', 'hill_lodge', 'watch_hut'),
    ('mahal', 'fort_gate', 'fort_tower', 'city_gate'), ('step_tower', 'lighthouse', 'hideout', 'dam'), ('factory', 'warehouse', 'blue_shed', 'storage_tank'), ('terminal', 'control_tower', 'hangar', 'chimney'),
    ('', '', '', ''), ('shop_house', 'sweet_shop', 'garage', 'apartment'), ('haveli', 'chai_tapri'))   # cells of concept/buildings/top_1.webp and on, row by row

def top_view(name):
    """The picture of a building from straight above, front at the bottom: file and box, or None while it is not drawn. A picture of its own, <name>_top.webp, comes first."""
    f = f'buildings/{name}_top.webp'
    if (ROOT/'concept'/f).exists(): rgb = picture(f); m = painted(rgb, studio(rgb)); a, b = np.flatnonzero(m.sum(0) > 1), np.flatnonzero(m.sum(1) > 1); return f, (int(a[0]), int(b[0]), int(a[-1]+1), int(b[-1]+1))
    for i, row in enumerate(TOPS):
        f = f'buildings/top_{i+1}.webp'
        if name in row and (ROOT/'concept'/f).exists():
            rgb = picture(f); j = row.index(name); x, y = j % 2*768, j//2*512; m = painted(rgb, studio(rgb))[y:y+512, x:x+768]; a, b = np.flatnonzero(m.sum(0) > 1), np.flatnonzero(m.sum(1) > 1); return f, (int(x+a[0]), int(y+b[0]), int(x+a[-1]+1), int(y+b[-1]+1))

def back_views(name):
    """Back and left side of a building: file and two boxes, or None while they are not drawn."""
    f = f'buildings/{name}_back.webp'
    if (ROOT/'concept'/f).exists(): from hull import two_views; return f, [tuple(int(v) for v in b) for b in two_views(f)[2]]

class House:
    def __init__(self, name, folder, picture, s, front, side, cx, ground, wall, plain, dark, span, detail=1.0, size=1024, reach=None):
        """s: metres per pixel. front, side: crops (left, top, right, bottom). plain: a clean patch of the side view for roofs and backs. dark: a dark pixel of the front view. span: left and right end of the wall in the front view, and its depth. reach: the whole footprint that the top picture shows, as left and right column and front and back depth."""
        self.span = span
        start(); self.name, self.folder, self.s, self.cx, self.g, self.w, self.plain = name, folder, s, cx, ground, wall, plain
        top = top_view(Path(picture).stem) if reach else None; self.above = (*top[1], *reach) if top else None; far = back_views(Path(picture).stem) if reach else None; self.far = (*far[1], reach) if far else None
        self.A = Atlas(dict(front=(picture, *front, 1), side=(picture, *side, detail), **({'back': (far[0], *far[1][0], .7), 'left': (far[0], *far[1][1], detail)} if far else {}), **({'top': (top[0], *top[1], min(1.2, (reach[1]-reach[0])/(top[1][2]-top[1][0])))} if top else {})), size); self.M = material(name, self.A, metal=.25); self.root = pivot(name, (0, 0, 0)); self.m = Mesh(None); self.m.edge = .45; self.cols = 0
        self.dark = self.dot(*dark)
    def dot(self, px, py, crop='front'): return lambda pts, n=None: [self.A.uv(crop, px, py)]*len(pts)
    def at(self, px, py, d): return V(((px-self.cx)*self.s, d*self.s, (self.g-py)*self.s))
    def front(self, pts, n=None): return self.A.face('front', [(self.cx+p.x/self.s, self.g-p.z/self.s) for p in pts])
    def behind(self, name, pts):
        """The back or the left picture. Both are fitted to the footprint and stand on the same ground."""
        (l, t, r, b), (x0, x1, d0, d1) = self.far[name == 'left'], self.far[2]; a, c = (d0, d1) if name == 'left' else (x0, x1); k = (r-l)/(c-a)
        return self.A.face(name, [(r-((p.y/self.s if name == 'left' else self.cx+p.x/self.s)-a)*k, b-p.z/self.s*k) for p in pts])
    def side(self, pts, n=None):
        if self.far and n is not None and n.x < -.3: return self.behind('left', pts)
        return self.A.face('side', [(self.w+p.y/self.s, self.g-p.z/self.s) for p in pts])
    def flat(self, pts, n=None):
        """Roofs: the top picture when there is one, otherwise the plain patch laid over the whole face at one even scale."""
        if self.above and (n is None or n.z > .2): return self.overhead(pts)
        l, t, r, b = self.plain; q = [(p.x if abs(n.x) < .7 else p.y, p.y if abs(n.z) > .5 else -p.z) for p in pts]; (u0, v0), (u1, v1) = map(min, zip(*q)), map(max, zip(*q))
        k = min((r-l)/max(u1-u0, .01), (b-t)/max(v1-v0, .01), 1/self.s); return [self.A.uv('side', l+(u-u0)*k, t+(v-v0)*k) for u, v in q]
    def overhead(self, pts, n=None):
        """The top picture seen from straight above, fitted to the whole footprint."""
        l, t, r, b, x0, x1, d0, d1 = self.above; return self.A.face('top', [(l+(self.cx+p.x/self.s-x0)/(x1-x0)*(r-l), b-(p.y/self.s-d0)/(d1-d0)*(b-t)) for p in pts])
    def back(self, pts, n=None):
        """The back wall shows the side view again, spread over its width, so every ledge meets its neighbour at the corner."""
        if self.far: return self.behind('back', pts)
        a, b, d = self.span; return self.A.face('side', [(self.w+2+(self.cx+p.x/self.s-a)/(b-a)*(d-4), self.g-p.z/self.s) for p in pts])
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
