"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

PLAIN = dict(tower_glass=('TowerGlass', 66), tower_round=('TowerRound', 54), tower_flats=('TowerFlats', 39), office=('Office', 17), mall=('Mall', 13), city_shops=('CityShops', 11), warehouse=('Warehouse', 9),
    village_house=('VillageHouse', 5.2), village_hut=('VillageHut', 4.6), beach_house=('BeachHouse', 8.6), hill_lodge=('HillLodge', 8.2), step_tower=('StepTower', 27), hideout=('Hideout', 6), farm_barn=('FarmBarn', 6.4), lake_house=('LakeHouse', 6.6), beach_cafe=('BeachCafe', 5.6))
def mahal():
    h = Hull('Mahal', 'mahal', 'mahal', 24); h.bands(y0=286); n = len(h.m.f); h.bands(12, 288, x=(326, 612), d=(1096-h.w, 1310-h.w), round=12, eps=3); n = len(h.m.f)
    h.bands(114, 288, x=(None, 218), d=(1010-h.w, 1104-h.w), round=8, eps=3); one = len(h.m.f)-n
    def again(dx, dd): k = len(h.m.f); keep = h.m.f[n:n+one]; [h.m.f.append(f) or h.m.flat.append(True) for f in keep]; new = h.m.f[k:]; del h.m.f[k:], h.m.flat[k:]; o = V((dx*h.s, dd*h.s, 0)); [(lambda b: (h.m.v.extend([h.m.v[i]+o for i in f]), h.m.uv.extend([h.m.uv[i] for i in f]), h.m.f.append(tuple(range(b, b+len(f)))), h.m.flat.append(True)))(len(h.m.v)) for f in new]
    for dx in (0, 108, 482, 588):
        for dd in (0, 292):
            if dx or dd: again(dx, dd)
    return h
def fort_tower(): return Hull('FortTower', 'fort_tower', 'fort_tower', 17).bands(round=14, eps=5)
def lighthouse(): return Hull('Lighthouse', 'lighthouse', 'lighthouse', 25).bands(round=14, eps=4)
def chimney(): h = Hull('Chimney', 'chimney', 'chimney', 44); h.bands(y1=836, round=12); h.bands(y0=836); return h
def storage_tank(): h = Hull('StorageTank', 'storage_tank', 'storage_tank', 11); h.bands(160, x=(108, 700), round=18); return h
def control_tower(): return Hull('ControlTower', 'control_tower', 'control_tower', 30).bands()
def fort_gate():
    h = Hull('FortGate', 'fort_gate', 'fort_gate', 24, wall=984); deep = 1470-984; h.bands(x=(None, 262), d=(0, 220), round=12); k = h.f[2]; h.bands(x=(704, None), d=(0, 220), round=12)
    for x, y0, y1 in (((250, 400), 176, None), ((554, 716), 176, None), ((400, 554), 176, 690)): h.bands(y0, y1, x=x, d=(60, deep), eps=9)
    return h
def city_gate():
    h = Hull('CityGate', 'city_gate', 'city_gate', 24); h.bands(y1=506); h.bands(y0=686, x=(None, 336)); h.bands(y0=686, x=(636, None)); a, b, _ = h.span; d = h.span[2]
    arc = [(486-150*math.sin(t), 686-180*math.cos(t)) for t in (0, .35, .7, 1.05, 1.35, math.pi/2)]; h.push([(a, 506)]+arc+[(a, 686)], 0, d, back='front', under=h.dot(170, 720)); h.push([(b, 686)]+[(972-x, y) for x, y in arc[::-1]]+[(b, 506)], 0, d, back='front', under=h.dot(170, 720)); return h
def dam():
    h = Hull('Dam', 'dam', 'dam', 22); w = h.w
    for x in ((None, 284), (746, None)): h.bands(y1=290, x=x, d=(1398-w, None))
    h.bands(y0=288, y1=312); h.bands(y0=312, x=(None, 298)); h.bands(y0=312, x=(740, None)); h.bands(y0=408, x=(298, 740), d=(max(0, 1244-w), None)); return h
def terminal():
    h = Hull('Terminal', 'terminal', 'terminal', 14.5, wall=1080); a, b = h.f[0]+2, h.f[2]-2; top = h.edge_top(a, b, 5); d1 = h.s_[2]-1080
    for (x0, y0), (x1, y1) in zip(top, top[1:]):
        t = 44; q = lambda x, y, d: h.at(x, y, d); lo, hi = h.s_[0]-1080, d1; roof = lambda pts, n: h.flat(pts, n); f = lambda pts, n: h.front(pts)
        h.m.face([q(x0, y0+t, lo), q(x1, y1+t, lo), q(x1, y1, lo), q(x0, y0, lo)], f, True); h.m.face([q(x1, y1+t, hi), q(x0, y0+t, hi), q(x0, y0, hi), q(x1, y1, hi)], f, True); h.m.face([q(x0, y0, lo), q(x1, y1, lo), q(x1, y1, hi), q(x0, y0, hi)], roof, True); h.m.face([q(x1, y1+t, lo), q(x0, y0+t, lo), q(x0, y0+t, hi), q(x1, y1+t, hi)], h.dark, True)
    for (x, y), s in ((top[0], 1), (top[-1], -1)): h.m.face([h.at(x, y+(44 if (i in (0, 1)) else 0), d) for i, d in enumerate((d1, lo, lo, d1))][::s], h.side, True)
    x0, x1 = 60, 976; y = lambda x: float(np.interp(x, [p[0] for p in top], [p[1] for p in top]))+40; h.push([(x0, h.g), (x1, h.g), (x1, y(x1))]+[(p[0], y(p[0])) for p in top[::-1] if x0 < p[0] < x1]+[(x0, y(x0))], 0, d1-6, back='front'); h.solid(x0, x1, 120, 0, d1); return h
def hangar():
    h = Hull('Hangar', 'hangar', 'hangar', 13); a, b, d = h.span; a, b = h.f[0]+2, h.f[2]-2; top = h.edge_top(a, b, 4); h.push(top+[(b, h.g), (678, h.g), (678, 488), (154, 488), (154, h.g), (a, h.g)], 0, d-8, top=h.flat, under=h.dark); h.push(top+[(b, h.g), (a, h.g)], d-8, d, top=h.flat, back=False); q = [h.at(x, y, d+.5) for x, y in ((b, h.g), (a, h.g))]
    h.m.face(q+[h.at(x, y, d+.5) for x, y in top], lambda pts, n: h.back(pts), True); h.solid(a, 154, 420, 0, d); h.solid(678, b, 420, 0, d); h.solid(a, b, 250, 0, d, 488); h.solid(a, b, 250, d-10, d); return h
def factory():
    h = Hull('Factory', 'factory', 'factory', 11); a, b = h.f[0]+2, h.f[2]-2; d = h.span[2]; h.push(h.edge_top(a, b, 4)+[(b, h.g), (a, h.g)], 0, d, back=False, top=h.flat); q = [h.at(x, y, d) for x, y in [(b, h.g), (a, h.g)]+h.edge_top(a, b, 4)]; h.m.face(q, lambda pts, n: h.back(pts), True); h.solid(a, b, 330, 0, d); return h
def blue_shed():
    h = Hull('BlueShed', 'blue_shed', 'blue_shed', 7.5); y = 394; h.bands(y1=y, eps=6); h.posts((83, 386, 675, 981), (24, 420), 17, y); return h
def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1170); w = h.w; h.bands(y1=642, d=(1042-w, None)); h.posts((99, 300, 577, 772), (1062-w, 1243-w, 1434-w), 13, 642); return h
def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5); w = h.w; h.bands(y1=538, d=(1055-w, None)); h.posts((296, 741), (1087-w, 1262-w), 19, 538); return h
def stadium():
    h = Hull('Stadium', 'stadium', 'stadium', 17); w = h.w; a, b, _ = h.span; y0, y1, dd = 400, 775, (1005, 1430); n = 9; blue = h.dot(1200, 560, 'side')
    steps = [(0, 330), (60, 330), (60, y0)]; 
    for i in range(n): x = dd[0]-w+(dd[1]-dd[0])*i/n; e = dd[0]-w+(dd[1]-dd[0])*(i+1)/n; y = y0+(y1-y0)*i/n; steps += [(x, y), (e, y)]
    seats = lambda pts, no: h.dot(1015, 398, 'side')(pts); h.part(a, b, steps+[(dd[1]-w, h.g), (0, h.g)], top=seats)
    for i in range(n): x = dd[0]-w+(dd[1]-dd[0])*i/n; y = y0+(y1-y0)*i/n; h.block(a+20, b-20, y-16, y, x+8, x+30, top=seats, face=lambda p: seats(p, 0), sides=seats)
    h.block(a-20, b+20, 202, 224, -20, 590, top=h.dot(1100, 212, 'side')); h.posts((a+18, a+258, b-258, b-18), (20,), 15, 224, 330); h.solid(a, b, 330, 0, 80)
    for i in range(3): h.solid(a, b, y0+125*i, 60+140*i, 60+140*(i+1))
    return h
def build(n):
    if n in PLAIN: h = Hull(PLAIN[n][0], n, n, PLAIN[n][1]); h.bands(eps=6 if n in ('village_house', 'village_hut', 'tower_flats') else 4.5)
    else: h = globals()[n]()
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
for n in sys.argv[sys.argv.index('--')+1:]: build(n)
