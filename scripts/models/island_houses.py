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
    h = Hull('Terminal', 'terminal', 'terminal', 14.5, wall=1078)
    roof = h.patch(1060, 258, 1500, 337, 'side')
    edge = h.edge_top(26, 999, 2)
    # Keep boundary vertices inside the fascia. Each bay has a vertical UV seam.
    for (a, y), (b, z) in zip(edge, edge[1:]):
        h.push([(a, y+2), (b, z+2), (b, z+55), (a, y+55)],
               -28, 432, back='front', top=roof, under=roof, sides=roof)
    xs, ys = zip(*edge)
    bays = [65]+[x for x in xs if 65 < x < 971]+[971]
    for a, b in zip(bays, bays[1:]):
        y, z = np.interp([a, b], xs, ys)+54
        h.push([(a, y), (b, z), (b, h.g), (a, h.g)], 0, 422, back='front')
    h.solid(65, 971, 306, 0, 422)
    return h

def hangar():
    h = Hull('Hangar', 'hangar', 'hangar', 13); a, b, d = h.span; a, b = h.f[0]+2, h.f[2]-2; top = h.edge_top(a, b, 4); h.push(top+[(b, h.g), (678, h.g), (678, 488), (154, 488), (154, h.g), (a, h.g)], 0, d-8, top=h.flat, under=h.dark); h.push(top+[(b, h.g), (a, h.g)], d-8, d, top=h.flat, back=False); q = [h.at(x, y, d+.5) for x, y in ((b, h.g), (a, h.g))]
    h.m.face(q+[h.at(x, y, d+.5) for x, y in top], lambda pts, n: h.back(pts), True); h.solid(a, 154, 420, 0, d); h.solid(678, b, 420, 0, d); h.solid(a, b, 250, 0, d, 488); h.solid(a, b, 250, d-10, d); return h
def factory():
    h = Hull('Factory', 'factory', 'factory', 11, wall=880)
    h.box(33, 827, 438, h.g, 0, 629, h.flat, h.front, h.side, h.back)
    roof = h.patch(904, 478, 1070, 620, 'side')
    for a, b, peak in [(27, 238, 233), (238, 431, 427), (431, 625, 621), (625, 826, 816)]:
        h.push([(a, 428), (peak, 334), (b, 440), (a, 440)], 0, 629,
               back='front', top=roof, sides=h.side)
    h.solid(33, 827, 438, 0, 629)
    return h

def blue_shed():
    h = Hull('BlueShed', 'blue_shed', 'blue_shed', 7.5, wall=1080)
    blue = h.patch(48, 338, 1010, 384)
    steel = h.patch(64, 416, 84, 650)
    h.box(42, 1015, 331, 391, -14, 414, blue, h.front, h.side, h.front)
    for d in (14, 387):
        h.box(62, 1000, 391, 411, d-12, d+12, steel, h.front)
        for x in (74, 388, 675, 990):
            h.box(x-12, x+12, 391, 665, d-12, d+12, steel, h.front, h.side, h.front)
            h.box(x-25, x+25, 665, h.g, d-25, d+25, h.patch(56, 668, 107, 689))
            h.solid(x-13, x+13, 391, d-13, d+13)
            for sign in (-1, 1):
                if 60 < x+sign*50 < 1000:
                    h.timber((x, 459, d), (x+sign*56, 403, d), 10, steel)
    return h

def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1170); w = h.w; h.bands(y1=642, d=(1042-w, None)); h.posts((99, 300, 577, 772), (1062-w, 1243-w, 1434-w), 13, 642); return h
def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5); w = h.w; h.bands(y1=538, d=(1055-w, None)); h.posts((296, 741), (1087-w, 1262-w), 19, 538); return h
def stadium():
    h = Hull('Stadium', 'stadium', 'stadium', 17, wall=919)
    stone = h.patch(93, 432, 253, 484)
    steel = h.patch(38, 206, 810, 219)
    seat = h.patch(1010, 384, 1027, 389, 'side')
    h.box(51, 800, 326, h.g, 0, 31, stone, h.front, h.side)
    h.solid(51, 800, 326, 0, 31)
    profile = [(31, 381), (66, 381)]
    for i in range(18):
        d, y = 66+24*i, 401+21*i
        profile.extend([(d, y), (d+24, y)])
        h.box(54, 797, y-10, y, d+1, d+23, seat)
        h.box(54, 797, y-27, y-10, d+1, d+6, seat)
        if i % 3 == 0: h.solid(51, 800, y, d, d+72)
    h.section(51, 800, profile+[(498, 768), (585, 768), (585, h.g), (31, h.g)],
           stone)
    h.solid(51, 800, 768, 498, 585)
    h.box(29, 821, 203, 223, -18, 591, steel, h.front, h.side, h.front)
    for x in (68, 306, 546, 784):
        h.box(x-7, x+7, 223, 327, 7, 23, steel, h.front)
        h.timber((x, 308, 16), (x, 223, 572), 6, steel)
        for d in (162, 262, 356, 424):
            h.timber((x, 308-85*(d-16)/556, d), (x, 222, d-86), 4, steel)
    for a, b in ((68, 306), (306, 546), (546, 784)):
        for x in (a, b): h.timber((x, 305, 15), ((a+b)/2, 224, 15), 5, steel)
        h.timber((a, 305, 15), (b, 305, 15), 5, steel)
    return h

def build(n):
    if n in PLAIN: h = Hull(PLAIN[n][0], n, n, PLAIN[n][1]); h.bands(eps=6 if n in ('village_house', 'village_hut', 'tower_flats') else 4.5)
    else: h = globals()[n]()
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
for n in sys.argv[sys.argv.index('--')+1:]: build(n)
