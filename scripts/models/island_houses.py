"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

def step_tower():
    return Hull('StepTower', 'step_tower', 'step_tower', 27).bands()

def hideout():
    return Hull('Hideout', 'hideout', 'hideout', 6).bands(eps=9)

def tower_glass():
    h = Hull('TowerGlass', 'tower_glass', 'tower_glass', 66, wall=995)
    h.bands(y0=36, y1=921)
    h.box(251, 743, 917, h.g, 0, 275, h.flat, h.front, h.side, h.back)
    h.solid(251, 743, 917, 0, 275)
    for x in (286, 708): h.box(x-33, x+33, 24, 38, 0, 275, h.flat, h.front)
    return h

def mahal():
    h = Hull('Mahal', 'mahal', 'mahal', 24, wall=1000)
    h.box(121, 816, 336, h.g, 0, 411, h.flat, h.front, h.side, h.back)
    h.solid(121, 816, 336, 0, 411)
    for y in (336, 525, 719):
        h.box(113, 823, y, y+18, -6, 420, h.flat, h.front, h.side, h.back)
    for y in (368, 557):
        h.box(313, 626, y, y+166, -48, 0, h.flat, h.front, h.side)
        h.box(299, 638, y-9, y+5, -57, 0, h.flat, h.front, h.side)
    h.box(118, 819, 280, 336, 0, 412, h.flat, h.front, h.side, h.front)
    h.turret(468, 206, [(291, 130), (245, 130), (244, 141), (211, 141),
        (198, 132), (159, 126), (126, 108), (102, 76), (88, 53),
        (67, 12), (51, 16), (37, 6), (13, 2)], 13)
    # Four cupolas in front elevation, two distinct depth stations at the side.
    stone = h.swatch(139, 221, 146, 269)
    for x, d in ((173, 54), (282, 357), (655, 357), (760, 54)):
        for dx in (-29, 29):
            for dd in (-24, 24):
                h.box(x+dx-5, x+dx+5, 210, 284, d+dd-5, d+dd+5, stone)
        h.turret(x, d, [(218, 40), (210, 52), (201, 42), (171, 36),
                        (152, 22), (143, 6), (120, 2)], 8, sample=173)
    return h

def shaft(h, x, d, profile, count, side_x, side_radius, front_angle=math.pi/4):
    # Only the front sector sees the entry or ladder. Wrap the blank side
    # elevation around the other sectors, with the same courses at each height.
    def paint(q, n):
        if abs(n.z) > .8: return h.flat(q, n)
        if n.y < -math.cos(front_angle) or all(h.g-p.z/h.s <= 133 for p in q): return h.front(q)
        angle = math.atan2(n.y, n.x)
        return [h.A.uv('side', side_x+side_radius*math.sin(math.atan2(p.y/h.s-d,
                p.x/h.s+h.cx-x)-angle), h.g-p.z/h.s) for p in q]
    h.m.loft([[h.at(x+r*math.sin(t), y, d-r*math.cos(t))
               for t in (i*math.tau/count for i in range(count))] for y, r in profile], paint)

def fort_tower():
    h = Hull('FortTower', 'fort_tower', 'fort_tower', 17, wall=866)
    shaft(h, 445, 248, [(960, 273), (919, 273), (910, 264), (754, 264),
        (738, 274), (726, 264), (575, 264), (562, 274), (547, 264),
        (410, 264), (395, 274), (377, 264)], 10, 1110, 240)
    rock = h.swatch(995, 433, 1125, 528, 'side')
    for i in range(10):
        t = math.tau*i/10
        a, b = 445+225*math.sin(t), 248-225*math.cos(t)
        h.box(a-34, a+34, 281+(i%3)*10, 380, b-35, b+35, rock, h.front if i == 0 else None)
    h.turret(446, 248, [(195, 94), (179, 94), (167, 79), (126, 69), (98, 32), (89, 10), (42, 3)], 6)
    for x in (383, 509):
        for d in (195, 301): h.box(x-10, x+10, 191, 379, d-10, d+10, h.swatch(371, 207, 384, 270))
    h.solid(199, 691, 377, 2, 494)
    return h

def lighthouse():
    h = Hull('Lighthouse', 'lighthouse', 'lighthouse', 25, wall=937)
    shaft(h, 464, 131, [(990, 155), (912, 145), (905, 135), (322, 92),
        (291, 111), (284, 123), (269, 123), (266, 78), (215, 78),
        (211, 66), (133, 66), (128, 76), (100, 54), (76, 14), (55, 12), (12, 2)],
        14, 1009, 84)
    h.solid(354, 574, 291, 20, 242)
    h.solid(398, 530, 100, 65, 197, 291)
    return h

def chimney():
    h = Hull('Chimney', 'chimney', 'chimney', 44, wall=925)
    def base(q, n):
        if abs(n.z) > .9: return h.flat(q, n)
        return [h.A.uv('side', 1078+(p.y/h.s if abs(n.x) > .5 else p.x/h.s+107)*.21,
                       h.g-p.z/h.s) for p in q]
    h.box(388, 601, 840, h.g, 0, 205, base, h.front)
    shaft(h, 495, 102, [(845, 104), (819, 104), (816, 92), (535, 80),
        (530, 95), (499, 95), (495, 77), (293, 71), (287, 85), (253, 85),
        (249, 65), (72, 61), (67, 72), (34, 72), (26, 7)], 14, 1025, 74)
    h.solid(388, 601, 840, 0, 205)
    h.solid(425, 565, 34, 32, 172, 840)
    return h

def storage_tank():
    h = Hull('StorageTank', 'storage_tank', 'storage_tank', 11, wall=842)
    # Both elevations include the same stair. The far half uses clean steel
    # below its upper landing and above the bottom flight.
    def paint(q, n):
        if abs(n.z) > .7: return h.flat(q, n)
        def uv(p):
            y = h.g-p.z/h.s
            angle = math.atan2(p.x/h.s+h.cx-409, 296-p.y/h.s)
            if n.y < 0:
                return h.A.uv('front', 408+angle*189, max(172, y))
            local = math.sin(angle-math.atan2(n.x, -n.y))
            if upper: return h.A.uv('front', 342+local*286, max(172, y))
            return h.A.uv('side', 1120+local*286, y)
        upper = sum(h.g-p.z/h.s for p in q)/len(q) < 393
        return [uv(p) for p in q]
    h.m.loft([[h.at(409+r*math.sin(t), y, 296-r*math.cos(t))
               for t in (i*math.tau/20 for i in range(20))]
              for y, r in [(880, 310), (844, 310), (842, 299), (393, 299), (174, 299), (157, 290)]], paint)
    h.solid(154, 666, 160, 39, 552)
    return h

def control_tower():
    h = Hull('ControlTower', 'control_tower', 'control_tower', 30, wall=968)
    h.bands(y0=104, y1=835, eps=6)
    cement = h.swatch(1105, 510, 1142, 575, 'side')
    iron = h.swatch(384, 115, 605, 130)
    def base(q, n):
        return [h.A.uv('side', 976+(.91*p.y/h.s if abs(n.x) > .5 else .60*(p.x/h.s+188)),
                       min(998, max(840, h.g-p.z/h.s))) for p in q]
    def entrance(q, n):
        return [h.A.uv('front', min(681, max(316, h.cx+p.x/h.s)),
                       min(998, max(839, h.g-p.z/h.s))) for p in q]
    h.box(311, 686, 834, h.g, 0, 248, cement, entrance, base, base)
    h.solid(311, 686, 834, 0, 248)
    h.box(422, 573, 851, 869, -43, 0, iron, h.front)
    for x in (366, 632):
        h.box(x-5, x+5, 81, 105, 117, 127, iron, h.front)
    for x in (462, 538):
        h.timber((x, 41, 117), (x, 108, 117), 4, cement)
    h.timber((500, 6, 117), (500, 108, 117), 6, iron)
    for row in (38, 61): h.timber((490, row, 117), (510, row, 117), 4, iron)
    return h

def tower_flats():
    h = Hull('TowerFlats', 'tower_flats', 'tower_flats', 39, wall=1087)
    cement = h.swatch(1171, 204, 1233, 245, 'side')
    h.box(290, 868, 31, h.g, 0, 181, cement, h.front, h.side, h.back)
    h.solid(290, 868, 31, 0, 181)
    for y in (47, 122, 196, 270, 344, 439, 515, 589, 663, 757, 831, 906):
        for a, b in ((313, 519), (638, 845)):
            h.box(a, b, y, y+18, -58, 0, cement, h.front, h.side)
    for y in (30, 430, 667, 905):
        h.box(285, 874, y, y+17, -62, 188, cement,
              lambda q, n: [h.A.uv('front', h.cx+p.x/h.s, max(36, h.g-p.z/h.s)) for p in q], h.side)
    return h

def tower_round():
    h = Hull('TowerRound', 'tower_round', 'tower_round', 54, wall=981)
    roof = h.swatch(1085, 553, 1170, 601, 'side')
    def paint(q, n):
        if abs(n.z) > .8: return roof(q, n)
        if n.y < -.68: return h.front(q)
        def side(p):
            u = (p.x/h.s+254)/508 if n.y > .68 else p.y/h.s/310
            return h.A.uv('side', 997+285*u, max(39, min(997, h.g-p.z/h.s)))
        return [side(p) for p in q]
    def level(top, foot, lip):
        radius = 84+lip
        outline = [(233-lip, -lip)]+[(657+radius*math.sin(t), 84-radius*math.cos(t))
                   for t in (i*math.pi/8 for i in range(5))]+[(741+lip, 310+lip), (233-lip, 310+lip)]
        h.m.loft([[h.at(x, y, d) for x, d in outline] for y in (foot, top)], paint, flat=True)
    level(28, h.g, 0)
    for y in (28, 211, 379, 550, 718, 889): level(y, y+16, 11)
    h.solid(233, 657, 28, 0, 310)
    h.solid(657, 741, 28, 42, 310)
    return h

def warehouse():
    h = Hull('Warehouse', 'warehouse', 'warehouse', 9, wall=1068)
    h.box(48, 995, 339, h.g, 0, 418, h.flat, h.front, h.side, h.back)
    h.box(38, 1006, 290, 344, -12, 430, h.flat, h.front, h.side, h.front)
    h.solid(48, 995, 339, 0, 418)
    return h

def fort_gate():
    h = Hull('FortGate', 'fort_gate', 'fort_gate', 24, wall=1210)
    masonry = h.patch(1222, 307, 1310, 370, 'side')
    for x in (157, 805):
        h.turret(x, -110, [(959, 115), (882, 110), (868, 100),
            (648, 98), (644, 108), (618, 108), (614, 98), (419, 98),
            (416, 108), (391, 108), (386, 98), (201, 98), (166, 116),
            (150, 116), (144, 99), (78, 99), (65, 13)], 12, sample=x)
        h.solid(x-90, x+90, 78, -200, -20)
    # The doors in the painting are open in play. Keep the arch and its reveals.
    for a, b in ((218, 401), (564, 742)):
        h.box(a, b, 248, h.g, -52, 274, masonry, h.front, h.side, h.front)
        h.solid(a, b, 248, -52, 274)
    h.push([(218, 249), (218, 178), (343, 226), (432, 165), (486, 165),
            (552, 228), (660, 180), (742, 182), (742, 249)], -52, 274,
           back='front', sides=masonry, top=masonry)
    h.box(401, 564, 248, 727, -52, 274, masonry, h.front, None, h.front)
    h.solid(401, 564, 248, -52, 274, 727)
    h.box(332, 632, 299, 509, -83, -52, masonry, h.front)
    return h

def city_gate():
    h = Hull('CityGate', 'city_gate', 'city_gate', 24, wall=1054)
    h.bands(y0=63, y1=506)
    for x in (107, 303, 667, 863):
        for d in (11, 355):
            h.box(x-11, x+11, 32, 65, d-10, d+10, h.patch(100, 41, 114, 61), h.front)
    stone = h.patch(1076, 464, 1148, 620, 'side')
    for a, b in ((88, 341), (632, 886)):
        h.box(a, b, 686, h.g, 0, 368, stone, h.front, h.side, h.front)
        h.solid(a, b, 686, 0, 368)
    arc = [(486, 520), (456, 542), (408, 558), (379, 594), (349, 636), (341, 686)]
    for sign in (1, -1):
        edge = 486-sign*398
        h.push([(edge, 506), (486, 506)]+[(486+sign*(x-486), y) for x, y in arc]+[(edge, 686)],
               0, 368, back='front', under=stone, sides=stone)
        h.solid(min(edge, 486-sign*145), max(edge, 486-sign*145), 506, 0, 368, 686)
    return h

def dam():
    h = Hull('Dam', 'dam', 'dam', 22, wall=1200)
    concrete = h.swatch(1270, 529, 1451, 614, 'side')
    steel = h.swatch(444, 440, 500, 475)
    rail = h.swatch(435, 221, 466, 239)
    for a, b in ((79, 296), (738, 944)):
        h.section(a, b, [(44, 305), (265, 305), (265, h.g), (-132, h.g),
                         (-132, 893), (44, 501)], concrete, concrete)
        h.solid(a, b, 305, 44, 265)
        h.solid(a, b, 706, -55, 44)
        h.box(a, b, 94, 291, 57, 261, concrete, h.front, h.side, h.front)
        h.box(a-6, b+6, 86, 103, 49, 271, concrete, h.front, h.side, h.front)
        h.solid(a, b, 86, 57, 261, 291)
    for a, b in ((79, 218), (217, 295), (738, 811), (811, 944)):
        h.push([(a, 309), (b, 309), (b, h.g), (a, h.g)], 41, 45,
               back='front', sides=concrete)
    for a, b in ((169, 289), (746, 863)):
        h.section(a, b, [(0, 307), (50, 307), (50, h.g), (-132, h.g),
                         (-132, 892), (0, 461)], concrete, concrete)
    h.box(51, 973, 290, 310, -13, 272, concrete, h.front, h.side, h.front)
    h.solid(51, 973, 290, -13, 272, 310)
    h.box(296, 738, 409, 671, 7, 50, steel, h.front, None, h.front)
    h.solid(296, 738, 409, 7, 50, 671)
    h.push([(295, 671), (739, 671), (739, h.g), (295, h.g)], 43, 265,
           back='front', sides=concrete)
    h.solid(295, 739, 671, 43, 265)
    for x in (338, 697):
        h.box(x-11, x+11, 289, 640, -3, 9, steel, h.front)
    h.box(429, 627, 210, 291, 45, 113, steel, h.front)
    for x in range(61, 966, 62): h.timber((x, 239, -3), (x, 291, -3), 4, rail)
    for y in (240, 264, 275): h.timber((59, y, -3), (965, y, -3), 4, rail)
    return h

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
    h = Hull('Hangar', 'hangar', 'hangar', 13, wall=852)
    sheet = h.swatch(887, 539, 1048, 645, 'side')
    iron = h.swatch(173, 442, 653, 474)
    for a, b in ((34, 153), (678, 790)):
        h.box(a, b, 475, h.g, 0, 655, iron, h.front, h.side, h.back)
        h.solid(a, b, 475, 0, 655)
    h.box(153, 678, 488, h.g, 646, 655, sheet, sheet, None, h.back)
    h.solid(153, 678, 488, 646, 655)
    top = h.edge_top(27, 796, 3)
    for (a, y), (b, z) in zip(top, top[1:]):
        h.push([(a, y+2), (b, z+2), (b, 489), (a, 489)], 0, 655,
               back='front', sides=iron, under=iron, top=sheet)
    h.solid(34, 790, 348, 0, 655, 488)
    return h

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

def ladder(h, left, right, top, foot, start, end, width, count, wood):
    for x in (left, right):
        h.timber((x, top, start), (x, foot, end), width, wood)
    for i in range(count):
        t = (i+.7)/count
        y, d = top+(foot-top)*t, start+(end-start)*t
        h.timber((left, y, d), (right, y, d), width*.7, wood)

def wall(h, a, b, top, foot, depth, posts, paint, side=None):
    # Split the front where a post obscures it. Continue the nearby wall behind it.
    h.box(a, b, top, foot, 0, depth, paint, paint, side or h.side, h.back)
    last = a
    for l, r in posts+[(b, b)]:
        if l > last: h.cover(last, l, top, foot, h.front, -.4)
        last = r
    h.solid(a, b, top, 0, depth, foot)

def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1140)
    wood = h.swatch(87, 670, 110, 800)
    boards = h.swatch(1340, 338, 1436, 392, 'side')
    h.section(30, 845, [(-115, 365), (166, 189), (366, 336), (355, 363),
        (165, 220), (-108, 390)], h.swatch(150, 239, 680, 328), h.swatch(150, 239, 680, 328))
    h.section(75, 800, [(0, 349), (166, 219), (322, 336), (322, 375), (0, 375)], boards)
    wall(h, 76, 799, 346, 621, 320, [(76, 95), (779, 799)], boards)
    h.box(66, 808, 621, 647, -120, 332, wood, h.front, h.side)
    h.solid(66, 808, 621, -120, 332, 647)
    for x in (99, 300, 577, 772):
        for d in (-85, 295):
            h.box(x-16, x+16, 647, h.g, d-16, d+16, wood, h.front)
            h.solid(x-16, x+16, 647, d-16, d+16)
    for x in (86, 787):
        h.box(x-10, x+10, 342, 621, -82, -62, wood, h.front)
    for a, b in ((76, 383), (532, 800)):
        h.box(a, b, 531, 621, -95, -82, wood, h.front, None, h.front)
    for x, offset in ((99, 59), (300, -59), (577, 59), (772, -59)):
        h.timber((x, 704, -85), (x+offset, 642, -85), 14, wood)
    ladder(h, 395, 484, 616, h.g, -120, -204, 15, 5, wood)
    return h

def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5, wall=1072)
    wood = h.swatch(252, 274, 263, 474)
    h.turret(517, 107, [(102, 19), (76, 22), (63, 10), (38, 3)], 6)
    for a, b in [
                 ((99, 350, 682, 36, 178), (205, 176, 857, -65, 287)),
                 ((205, 176, 857, -65, 287), (226, 191, 840, -53, 275))]:
        h.piece(a, b)
    h.box(226, 808, 492, 539, -31, 244, wood, h.front, h.side)
    h.solid(226, 808, 492, -31, 244, 539)
    for x in (258, 777):
        for d in (10, 209):
            h.box(x-12, x+12, 213, 492, d-12, d+12, wood, h.front)
            h.box(x-19, x+19, 539, 922, d-19, d+19, h.swatch(286, 678, 305, 874))
            h.box(x-34, x+34, 920, h.g, d-34, d+34, h.swatch(247, 932, 307, 976))
            h.solid(x-19, x+19, 539, d-19, d+19)
        h.box(x-9, x+9, 365, 492, 10, 209, wood, None, h.side)
    for x in (449, 591): h.box(x-10, x+10, 211, 492, 0, 20, wood, h.front)
    for a, b in ((267, 439), (601, 767)):
        h.box(a, b, 365, 492, 0, 20, wood, h.front, None, h.front)
    h.box(267, 767, 365, 492, 198, 217, wood, h.front, None, h.front)
    for d in (10, 209):
        for x, offset in ((258, 134), (777, -134)):
            h.timber((x, 658, d), (x+offset, 530, d), 21, wood)
    ladder(h, 471, 571, 486, h.g, -28, -125, 16, 9, wood)
    return h


def steps(h, a, b, top, d, run, count):
    for i in range(count):
        y = top+(h.g-top)*i/count
        h.box(a, b, y, h.g, d-run*(i+1)/count, d-run*i/count, h.flat, h.front)
        h.solid(a, b, y, d-run*(i+1)/count, d-run*i/count)

def porch(h, xs, width, top, foot, d, paint, rails=None):
    for x in xs:
        h.box(x-width, x+width, top, foot, d-width, d+width, paint, h.front, None, h.front)
        h.solid(x-width, x+width, top, d-width, d+width, foot)
    if rails:
        for a, b in zip(xs, xs[1:]):
            h.box(a+width, b-width, rails, foot, d-8, d+8, paint, h.front, None, h.front)

def put(h, pts, paint, out):
    """Group 2. One face from (px, py, d) points, turned so that it looks towards out = (x, y, z)."""
    q = [h.at(*p) for p in pts]
    n = sum(((q[i]-q[0]).cross(q[i+1]-q[0]) for i in range(1, len(q)-1)), V())
    h.m.face(q if n.dot(V(out)) > 0 else q[::-1], paint, True)

def moved(h, dx=0, dy=0, view='front'):
    """Group 2. The paint of a neighbouring spot of the picture, to continue a wall behind a thing that stands in front of it."""
    def paint(q, n=None):
        o = V((dx*h.s, 0, -dy*h.s)) if view == 'front' else V((0, dx*h.s, -dy*h.s))
        return (h.front if view == 'front' else h.side)([p+o for p in q])
    return paint

def facade(h, view, a, b, top, foot, at, patches=(), out=None):
    """Group 2. A wall cut into a grid, so that single cells wear clean paint from beside. patches: (left, right, top, foot, dx, dy) in the
    pixels of the view. view: front at depth at, or side at column at, where a and b are depths."""
    xs = sorted({a, b, *(min(max(v, a), b) for p in patches for v in p[:2])}); ys = sorted({top, foot, *(min(max(v, top), foot) for p in patches for v in p[2:4])})
    for y, z in zip(ys, ys[1:]):
        row = []   # neighbours with the same paint stay one face
        for l, r in zip(xs, xs[1:]):
            use = next((p for p in reversed(patches) if p[0] < (l+r)/2 < p[1] and p[2] < (y+z)/2 < p[3]), None)
            if row and row[-1][2] is use: row[-1][1] = r
            else: row.append([l, r, use])
        for l, r, p in row:
            use = moved(h, view=view) if p is None else moved(h, p[4], p[5], view) if len(p) == 6 else p[4]
            if view == 'front': put(h, [(l, z, at), (r, z, at), (r, y, at), (l, y, at)], use, out or (0, -1, 0))
            else: put(h, [(at, z, l), (at, z, r), (at, y, r), (at, y, l)], use, out or (at-h.cx, 0, 0))

def rear(h, a, b, top, foot, d, count, l, r):
    """Group 2. Back wall in pieces of natural width. Each wears the side view between depths l and r, every second one mirrored."""
    for i in range(count):
        x, z = a+(b-a)*i/count, a+(b-a)*(i+1)/count
        def paint(q, n=None):
            f = lambda p: ((h.cx+p.x/h.s)-x)/(z-x)
            return h.A.face('side', [(h.w+l+(r-l)*(f(p) if i % 2 else 1-f(p)), h.g-p.z/h.s) for p in q])
        put(h, [(x, foot, d), (z, foot, d), (z, top, d), (x, top, d)], paint, (0, 1, 0))

def tiled(h, corners, nx, ny, paint, out):
    """Group 2. A wide face in nx by ny pieces that each wear the whole sample, so the paint stays at its natural size."""
    a, b, c, d = (V(p) for p in corners); at = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)
    for i in range(nx):
        for j in range(ny): put(h, [at(i/nx, j/ny), at((i+1)/nx, j/ny), at((i+1)/nx, (j+1)/ny), at(i/nx, (j+1)/ny)], paint, out)

def column(h, x, d, profile, sides=4, sample=None, view='front', caps=True):
    """Group 2. Standing post that wears its own picture all round. profile: (row, half width) from the top down. sample: its column in the view. A square post shows it on each side, a round one from the front and mirrored at the back."""
    c = x if sample is None else sample
    def paint(q, n):
        if abs(n.z) > .85:
            y = min(max(h.g-q[0].z/h.s, profile[0][0]), profile[-1][0]); r = max(w for _, w in profile); v = y+r+2 if n.z > 0 else y-r-2
            return [h.A.uv(view, c+p.x/h.s+h.cx-x, v+p.y/h.s-d) for p in q]
        if sides > 4:
            def across(p):
                a, b = p.x/h.s+h.cx-x, d-p.y/h.s; w = math.atan2(a, abs(b))
                return c+math.hypot(a, b)*(.45*math.sin(w)+.45*w/(math.pi/2))
            return h.A.face(view, [(across(p), h.g-p.z/h.s) for p in q])
        off = (lambda p: p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else (lambda p: p.y/h.s-d)
        return h.A.face(view, [(c+off(p), h.g-p.z/h.s) for p in q])
    k, turn = (math.sqrt(2), math.pi/4) if sides == 4 else (1, 0)
    h.m.loft([[h.at(x+r*k*math.cos(t), y, d+r*k*math.sin(t)) for t in (turn+math.tau*i/sides for i in range(sides))] for y, r in reversed(profile)], paint, caps, flat=sides == 4)

def slab(h, outline, thick, top, edge, under=None):
    """Group 2. A roof sheet: its upper outline as (px, py, d) points, its thickness in rows, and the paints."""
    low = [(x, y+thick, d) for x, y, d in outline]; mid = sum((h.at(*p) for p in outline), V())/len(outline)
    put(h, outline, top, (0, 0, 1))
    if under: put(h, low, under, (0, 0, -1))
    if edge:
        for i in range(len(outline)):
            q = [outline[i-1], outline[i], low[i], low[i-1]]; c = sum((h.at(*p) for p in q), V())/4; e = h.at(*q[1])-h.at(*q[0]); o = V((e.y, -e.x, 0))
            put(h, q, edge, o if o.dot(c-mid) > 0 else -o)

def above(h, row, view='front'):
    """Group 2. The picture, but never lower than row, so that the foot of a wall does not touch the background."""
    return lambda q, n=None: h.A.face(view, [((h.cx+p.x/h.s) if view == 'front' else h.w+p.y/h.s, min(row, h.g-p.z/h.s)) for p in q])

def aim(h, l, t, r, b, x0, x1, d0, d1):
    """Group 2. Roof paint: this box of the top sheet lies on this part of the footprint, seen from straight above. t belongs to the far depth d1, b to the near depth d0."""
    return lambda q, n=None: h.A.face('top', [(l+(h.cx+p.x/h.s-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in q])

def courses(h, y0, y1, view='front'):
    """Group 2. Paint for a steep slope that front and side show well: rows y0 to y1 of the view, laid once down the face."""
    def paint(q, n):
        lo, hi = min(p.z for p in q), max(p.z for p in q); across = (lambda p: h.cx+p.x/h.s) if view == 'front' else (lambda p: h.w+p.y/h.s)
        return h.A.face(view, [(across(p), y1+(y0-y1)*(p.z-lo)/(hi-lo)) for p in q])
    return paint

def plinth(h, x0, x1, top, foot, d0, d1, front, side, sample, nx, nd, inner=None):
    """Group 2. Base block. Its floor, its back and its ledges are laid in pieces of natural size. inner: footprint of the walls (x0, x1, d0, d1), where no floor is needed."""
    put(h, [(x0, foot, d0), (x1, foot, d0), (x1, top, d0), (x0, top, d0)], front, (0, -1, 0))
    for x, o in ((x0, -1), (x1, 1)): put(h, [(x, foot, d0), (x, foot, d1), (x, top, d1), (x, top, d0)], side, (o, 0, 0))
    tiled(h, [(x0, foot, d1), (x1, foot, d1), (x1, top, d1), (x0, top, d1)], nx, 1, sample, (0, 1, 0))
    put(h, [(x0, foot, d0), (x1, foot, d0), (x1, foot, d1), (x0, foot, d1)], h.dark, (0, 0, -1)); a, b, c, e = inner or (x0, x0, d1, d1); up = (0, 0, 1); q = lambda l, r, n, f: [(l, top, n), (r, top, n), (r, top, f), (l, top, f)]
    if c > d0: tiled(h, q(x0, x1, d0, c), nx, nd, sample, up)
    if inner:
        tiled(h, q(x0, x1, e, d1), nx, 1, sample, up)
        for l, r in ((x0, a), (b, x1)): tiled(h, q(l, r, c, e), 1, 2, sample, up)

def village_house():
    h = Hull('VillageHouse', 'village_house', 'village_house', 5.2, wall=1150)
    wood, dark = h.swatch(331, 492, 350, 632), h.swatch(150, 421, 215, 429); stone = h.swatch(76, 684, 304, 746); lime = h.swatch(196, 453, 296, 470); plaster = h.swatch(1246, 378, 1390, 440, 'side'); xs = (105, 338, 586, 820)
    front, far, cap = aim(h, 48, 188, 720, 408, 32, 892, -176, 165), aim(h, 48, 33, 720, 166, 32, 892, 165, 357), aim(h, 44, 163, 726, 191, 108, 810, 152, 180)
    # Roof: narrower at the ridge than at the eaves, with a gentler slope over the porch.
    ridge, bend, eave, rear_eave = (108, 810, 282, 165), (60, 862, 366, 28), (32, 892, 431, -176), (32, 892, 398, 357)
    edge = lambda q, n: h.side(q) if abs(n.x) > .3 else moved(h, 0, -43 if n.y < 0 else -10)(q)
    for a, b in ((ridge, bend), (bend, eave), (ridge, rear_eave)):
        o = (0, -1, 0) if b is not rear_eave else (0, 1, 0)
        put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (a[1], a[2], a[3]), (a[0], a[2], a[3])], front if o[1] < 0 else far, (0, 0, 1))
        low = [(p[0], p[2]+18, p[3]) for p in (a, b)], [(p[1], p[2]+18, p[3]) for p in (a, b)]
        tiled(h, [low[0][1], low[1][1], low[1][0], low[0][0]], 6, 1, wood, (0, 0, -1))
        for i, side in ((0, -1), (1, 1)): put(h, [(a[i], a[2], a[3]), (b[i], b[2], b[3]), (b[i], b[2]+18, b[3]), (a[i], a[2]+18, a[3])], moved(h, 0, 9 if b is eave else 0, 'side'), (side, 0, 0))
        if b is not bend: put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (b[1], b[2]+18, b[3]), (b[0], b[2]+18, b[3])], edge, o)
    h.m.tube([h.at(x, 284, 167) for x in (108, 810)], 13*h.s, 6, lambda q, n: h.side(q) if abs(n.x) > .9 else cap(q) if n.z > .4 else h.front(q))
    # Walls. The spots behind posts and pots go on with the wall beside them.
    facade(h, 'front', 112, 806, 392, 680, 0, [(112, 125, 441, 680, 14, 0), (112, 212, 600, 680, 100, 0), (314, 338, 441, 680, 47, 0), (338, 362, 441, 680, 23, 0), (560, 586, 441, 680, -19, 0), (586, 612, 441, 680, -45, 0), (672, 732, 592, 680, -60, 0), (732, 806, 592, 680, -121, 0), (792, 806, 441, 592, -14, 0),
        (112, 806, 392, 441, plaster), *((x-26, x+26, 441, 484, plaster) for x in xs)])
    for x in (112, 806):
        facade(h, 'side', 0, 310, 412, 680, x)
        put(h, [(x, 412, 0), (x, 412, 310), (x, 387, 310), (x, 299, 165), (x, 392, 0)], h.side, (x-459, 0, 0))
    rear(h, 112, 806, 387, 680, 310, 2, 6, 306)
    for a, b, y, z, d in ((190, 299, 450, 470, -7), (194, 296, 578, 590, -7), (628, 737, 450, 470, -7), (631, 733, 578, 590, -7), (386, 541, 443, 466, -8)): h.box(a, b, y, z, d, 1, lime, h.front)
    for a, b in ((389, 411), (516, 538)): h.box(a, b, 466, 680, -6, 1, h.swatch(391, 500, 409, 640), h.front)
    for x, o in ((112, -1), (806, 1)):
        for y, z in ((446, 467), (583, 596)): h.box(min(x, x+7*o), max(x, x+7*o), y, z, 90, 208, lime, None, h.side)
    # Beams and purlins reach out under the tiles.
    h.box(46, 878, 426, 447, -132, -108, dark, moved(h, 0, -15))
    for y, d in ((347, 80), (324, 165), (340, 238), (380, 300)): h.box(72 if d == 300 else 100, 846 if d == 300 else 818, y, y+18, d-8, d+8, wood)
    for x in xs:
        h.box(x-7, x+7, 432, 450, -112, 2, wood)
        column(h, x, -120, [(441, 26), (460, 24), (464, 16), (636, 15), (652, 20), (680, 24)], sample=x)
        h.solid(x-15, x+15, 418, -135, -105, 678)
    # Water jars on the porch.
    for x, d, top, r, neck in ((173, -52, 601, 34, 21), (697, -62, 628, 22, 15), (753, -50, 595, 35, 22)):
        z = 678-top; column(h, x, d, [(top, neck), (top+.08*z, neck), (top+.36*z, r), (top+.62*z, r*.92), (680, r*.55)], 6 if r < 30 else 8, x, caps=False)
        h.m.face([h.at(x+neck*math.cos(t), top+3, d+neck*math.sin(t)) for t in (i*math.tau/6 for i in range(6))], h.dark, True)
    plinth(h, 66, 862, 678, h.g, -162, 322, above(h, 746), h.side, stone, 4, 1, (112, 806, 0, 310))
    h.solid(93, 835, 407, 0, 310, 678); h.solid(66, 862, 678, -162, 322)
    for i in range(3):
        y, a, b = 679+i*24.7, (369, 366, 360)[i], (556, 561, 567)[i]
        h.box(a, b, y, h.g, -162-46*(i+1)/3, -160, stone, h.front)
        h.solid(360, 567, y, -162-46*(i+1)/3, -162-46*i/3)
    return h

def hill_lodge():
    h = Hull('HillLodge', 'hill_lodge', 'hill_lodge', 8.2, wall=1155)
    stone = h.swatch(266, 608, 346, 737)
    wood = h.swatch(1392, 332, 1425, 493, 'side')
    h.bands(y0=170, y1=309, eps=7)
    for x in (105, 860): h.box(x-9, x+9, 141, 177, -89, -72, wood, h.front)
    xs = (102, 342, 623, 863)
    wall(h, 90, 876, 308, 526, 290, [(x-17, x+17) for x in xs], wood)
    porch(h, xs, 13, 305, 526, -92, wood, 463)
    h.box(72, 892, 526, 545, -113, 306, wood, h.front, h.side)
    h.box(90, 875, 545, h.g, 0, 290, stone, h.front, h.side, h.back)
    h.solid(90, 875, 526, 0, 290)
    for a, b in ((70, 355), (611, 893)):
        h.box(a, b, 829, h.g, -68, 0, stone, h.front)
        h.solid(a, b, 829, -68, 0)
    steps(h, 355, 611, 824, 0, 139, 4)
    return h

def beach_house():
    h = Hull('BeachHouse', 'beach_house', 'beach_house', 8.6, wall=1201)
    clay = h.swatch(1218, 336, 1282, 518, 'side')
    h.bands(y0=161, y1=301, eps=6)
    for x in (263, 722): h.box(x-10, x+10, 135, 167, 70, 90, clay, h.front)
    xs = (269, 397, 559, 689)
    for top, foot in ((300, 534), (557, 834)):
        wall(h, 90, 854, top, foot, 255, [(x-20, x+20) for x in xs], clay)
        porch(h, xs, 16, top, foot, -108, clay, 463 if top == 300 else None)
    for y, z in ((534, 557), (834, h.g)):
        h.box(81, 862, y, z, -135, 262, clay, h.front, h.side, h.back)
        h.solid(81, 862, y, -135, 262, z)
    steps(h, 350, 608, 837, -135, 69, 3)
    return h

def farm_barn():
    h = Hull('FarmBarn', 'farm_barn', 'farm_barn', 6.4, wall=1115)
    wood = h.swatch(354, 592, 374, 734)
    brick = h.swatch(185, 589, 313, 631)
    tile = h.swatch(98, 252, 816, 361)
    h.section(30, 997, [(-36, 396), (180, 231), (391, 396), (380, 414),
                          (180, 257), (-26, 416)], tile)
    for a, b in ((68, 118), (905, 955)):
        h.box(a, b, 388, h.g, 0, 351, brick, h.front, h.side, h.back)
        h.solid(a, b, 388, 0, 351)
    h.box(118, 905, 387, h.g, 326, 351, brick, brick, None, h.back)
    for a, b in ((118, 350), (377, 642), (672, 905)):
        h.cover(a, b, 580, h.g, h.front, 325.6)
        h.box(a, b, 387, 497, 107, 326, wood, h.front)
    h.box(68, 955, 371, 389, 0, 351, wood, h.front)
    h.solid(118, 905, 387, 326, 351)
    h.box(118, 905, 549, 577, 0, 326, wood, h.front)
    h.solid(118, 905, 549, 0, 326, 577)
    porch(h, (364, 657), 11, 383, h.g, 14, wood)
    for a, b in ((118, 353), (375, 646), (668, 905)):
        h.box(a, b, 497, 549, 6, 21, wood, h.front, None, h.front)
    for x in (114, 364, 657, 911):
        h.timber((x, 395, 4), (x, 257, 180), 14, wood)
        h.timber((x, 257, 180), (x, 395, 349), 14, wood)
    return h

def beach_cafe():
    h = Hull('BeachCafe', 'beach_cafe', 'beach_cafe', 5.6, wall=1297)
    wood = h.swatch(292, 490, 307, 600)
    h.bands(y1=433, eps=8)
    h.box(74, 935, 729, 752, -240, 175, wood, h.front, h.side)
    h.solid(74, 935, 729, -240, 175, 752)
    wall(h, 108, 910, 430, 729, 163, [(279, 313), (469, 501), (690, 722), (884, 916)], wood)
    porch(h, (297, 486, 706, 901), 11, 429, 729, -192, wood)
    for a, b in ((62, 284), (720, 944)):
        h.box(a, b, 642, 729, -223, -208, wood, h.front, None, h.front)
    for x in (85, 280, 705, 922):
        for d in (-213, 142):
            h.box(x-18, x+18, 752, h.g, d-18, d+18, wood, h.front)
            h.solid(x-18, x+18, 752, d-18, d+18)
    steps(h, 460, 728, 731, -240, 55, 4)
    return h


def office():
    h = Hull('Office', 'office', 'office', 17, wall=1146)
    h.bands(d=(0, None))
    clay = h.swatch(1180, 727, 1241, 837, 'side')
    h.box(385, 694, 694, 718, -53, 0, clay, h.front, h.side)
    for a, b in ((121, 385), (699, 963)):
        h.box(a, b, 847, h.g, -57, 0, clay, h.front, h.side)
        h.solid(a, b, 847, -57, 0)
    return h

def mall():
    h = Hull('Mall', 'mall', 'mall', 13, wall=1186)
    h.bands(y0=254, d=(0, None), eps=6)
    clay = h.swatch(1419, 480, 1482, 584, 'side')
    h.box(327, 774, 242, 256, -36, 311, clay, h.front)
    h.box(359, 743, 645, 662, -96, 0, clay, h.front, h.side)
    for x in (372, 728): h.timber((x, 650, -82), (x, 548, 0), 5, clay)
    for a, b in ((126, 309), (786, 966)):
        h.box(a, b, 771, h.g, -42, 0, clay, h.front)
        h.solid(a, b, 771, -42, 0)
    for y in (446, 598):
        for a, b in ((54, 331), (766, 1042)):
            h.box(a, b, y, y+16, -34, 0, clay, h.front)
    return h

def city_shops():
    h = Hull('CityShops', 'city_shops', 'city_shops', 11, wall=1127)
    h.bands(d=(0, None), eps=6)
    for a, b in ((113, 367), (411, 658), (697, 948)):
        cloth = h.swatch(a+10, 724, b-10, 753)
        h.section(a, b, [(0, 718), (-57, 750), (-57, 770), (-49, 770),
                         (-49, 754), (0, 725)], cloth, cloth)
    for a, b in ((111, 367), (410, 660), (699, 946)):
        for y in (402, 608):
            h.box(a, b, y, y+28, -30, 0, h.flat, h.front)
    return h

def thatch(h, layers, lip, under):
    """Group 2. Thatched hip roof in layers that overlap like steps. layers: upper and lower rectangle as (left, right, front, back, row), then its paints from above for front, right, back and left, then the last picture row of its fringe in the front and in the side view."""
    for k, (a, b, paints, fr, sr) in enumerate(layers):
        ring = lambda q, y=0: [(q[0], q[4]+y, q[2]), (q[1], q[4]+y, q[2]), (q[1], q[4]+y, q[3]), (q[0], q[4]+y, q[3])]
        a = (*a[:4], layers[k-1][1][4]-2) if k else a; t, u, w = ring(a), ring(b), ring(b, lip); last = k == len(layers)-1; n = w if last else ring((*layers[k+1][0][:4], b[4]-2))
        for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            j = (i+1) % 4; view, row = ('front', fr) if i % 2 == 0 else ('side', sr)
            put(h, [u[i], u[j], t[j], t[i]], paints[i], (0, 0, 1))
            put(h, [w[i], w[j], u[j], u[i]], moved(h, 0, row-b[4]-lip, view), (*o, 0))
            if not last: put(h, [w[i], w[j], n[j], n[i]], under, (0, 0, -1))
        if last: tiled(h, w, 4, 2, under, (0, 0, -1))
    a = layers[0][0]; put(h, [(a[0], a[4], a[2]), (a[1], a[4], a[2]), (a[1], a[4], a[3]), (a[0], a[4], a[3])], layers[0][2][0], (0, 0, 1))

def village_hut():
    h = Hull('VillageHut', 'village_hut', 'village_hut', 4.6, wall=1056)
    wood, straw, cane = h.swatch(320, 530, 340, 690), h.swatch(330, 385, 560, 425), h.swatch(420, 361, 540, 369); stone = h.swatch(362, 784, 548, 806)
    plaster, ochre, lime = h.swatch(1080, 500, 1185, 625, 'side'), h.swatch(175, 682, 300, 745), h.swatch(170, 632, 282, 641)
    inner, two = aim(h, 882, 100, 1418, 328, 180, 733, 57, 307), lambda f, s: (courses(h, *f), courses(h, *s, 'side'))*2
    thatch(h, [((250, 650, 144, 212, 236), (180, 733, 57, 307, 304), (inner,)*4, 292, 306),
               ((215, 702, 92, 274, 298), (107, 798, -11, 374, 368), two((306, 354), (320, 362)), 354, 361),
               ((143, 762, 22, 342, 361), (32, 872, -98, 449, 466), two((373, 436), (377, 456)), 444, 462)], 14, straw)
    crown = aim(h, 958, 194, 1349, 230, 260, 645, 165, 191); h.m.tube([h.at(x, 227, 178) for x in (260, 645)], 13*h.s, 8, lambda q, n: crown(q) if n.z > .5 else h.front(q))
    for x in (295, 607): h.m.tube([h.at(x+o, 228, 178) for o in (-10, 10)], 18*h.s, 8, aim(h, 1000, 190, 1030, 234, 285, 305, 160, 196) if x == 295 else aim(h, 1278, 190, 1308, 234, 597, 617, 160, 196))
    for x0, x1, d0, d1, y in ((179, 734, 56, 308, 312), (106, 799, -12, 375, 376)):
        ring = [(x0, y, d0), (x1, y, d0), (x1, y, d1), (x0, y, d1)]
        for i in range(4): h.bar(ring[i-1], ring[i], 9, cane)
    # Walls. Clean plaster goes on where the posts cover them in the picture.
    near = [(105, 802, 479, 484, plaster)]
    for a, b in ((300, 362), (552, 610)): near += [(a, b, 479, 671, plaster), (a, b, 671, 753, ochre)]
    facade(h, 'front', 105, 802, 479, 754, 11, near)
    for x in (105, 802): facade(h, 'side', 11, 388, 479, 754, x, [(11, 388, 479, 492, plaster)])
    rear(h, 105, 802, 492, 754, 388, 2, 13, 386); put(h, [(105, 492, 388), (802, 492, 388), (802, 479, 388), (105, 479, 388)], plaster, (0, 1, 0))
    for a, b in ((164, 287), (624, 747)): h.box(a, b, 630, 644, -2, 12, lime, h.front)
    h.box(375, 536, 497, 512, 3, 12, lime, h.front)
    for a, b in ((375, 390), (521, 536)): h.box(a, b, 512, 754, 4, 12, h.swatch(378, 520, 387, 650), h.front)
    for x, o in ((105, -1), (802, 1)): h.box(min(x, x+12*o), max(x, x+12*o), 631, 645, 139, 265, lime, None, h.side)
    h.box(120, 790, 452, 472, -36, -11, wood)
    for x in (329, 580):
        column(h, x, -23, [(468, 23), (486, 22), (490, 16), (704, 14), (709, 20), (720, 22), (754, 23)], sample=x if x == 329 else 579)
        h.box(x-6, x+6, 456, 474, -14, 14, wood)
    # Base with the porch between two blocks, then one step.
    plinth(h, 93, 814, 753, h.g, 2, 396, above(h, 806), h.side, stone, 4, 1, (105, 802, 11, 388))
    h.box(303, 607, 752, h.g, -51, 4, stone, above(h, 806), h.side)
    h.box(358, 552, 779, h.g, -83, -50, stone, above(h, 806), h.side)
    h.solid(105, 802, 465, 0, 390)
    for i in range(2): h.solid(358, 552, 755+28*i, -51-16*(i+1), -51-16*i)
    return h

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


def port_crane():
    h = Hull('PortCrane', 'port_crane', 'port_crane', 30, wall=1040)
    h.cx = 248
    gold = h.swatch(1064, 609, 1082, 683, 'side')
    cable = h.swatch(1249, 171, 1298, 226, 'side')
    stone = h.swatch(83, 938, 141, 963)
    for x, tx in ((119, 141), (375, 355)):
        for d, td in ((11, 30), (310, 291)):
            h.box(x-43, x+43, 931, h.g, d-44, d+44, stone, h.front, h.side)
            h.box(x-34, x+34, 901, 932, d-34, d+34, gold, h.front, h.side)
            h.piece((568, tx-20, tx+20, td-21, td+21),
                    (903, x-21, x+21, d-22, d+22))
            h.solid(x-27, x+27, 568, d-27, d+27)
    for d in (22, 300):
        h.timber((130, 697, d), (365, 697, d), 13, gold)
        for y, z in ((706, 872), (872, 706)):
            h.timber((136, y, d), (357, z, d), 8, gold)
    for x in (130, 365):
        h.timber((x, 697, 22), (x, 697, 300), 13, gold)
        for y, z in ((706, 872), (872, 706)):
            h.timber((x, y, 22), (x, z, 300), 8, gold)
    h.box(115, 381, 530, 574, 5, 327, gold, side=h.side)
    h.solid(115, 381, 530, 5, 327, 574)
    h.m.lathe(h.at(248, 532, 161), (0, 0, 1), [(0, 95*h.s), (42*h.s, 95*h.s)],
              12, h.swatch(1114, 496, 1294, 521, 'side'), True)
    for d, y, radius in ((174, 81, 30), (-507, 239, 28)):
        h.m.lathe(h.at(210, y, d), (1, 0, 0), [(0, radius*h.s), (76*h.s, radius*h.s)],
                  12, lambda q, n: h.side(q) if abs(n.x) > .8 else gold(q, n), True)
    h.box(106, 389, 438, 491, -38, 420, gold, h.front, h.side, h.front)
    h.box(145, 348, 292, 438, 71, 364, gold, h.front, h.side, h.front)
    h.box(137, 356, 279, 299, 62, 370, gold, h.front, h.side)
    h.box(195, 302, 163, 280, 172, 288, gold, h.front, h.side)
    h.box(148, 191, 188, 280, 295, 361, gold, side=h.side)
    h.solid(106, 389, 279, -38, 420, 491)
    # The paired lattice girders taper to the pulley at the hook end.
    for x in (218, 278):
        def beam(a, b, w=10, paint=gold):
            h.timber((x, a[1], a[0]-1040), (x, b[1], b[0]-1040), w, paint)
        beam((474, 264), (1102, 249), 14)
        beam((474, 289), (1010, 344), 15)
        beam((1010, 344), (1115, 250), 13)
        beam((1010, 344), (1115, 422), 17)
        for i in range(12):
            a = 514+44*i
            z = lambda j: 263-.023*(j-514) if ((j-514)//44)%2 else 294+.1*(j-514)
            beam((a, z(a)), (a+44, z(a+44)))
        beam((1020, 241), (1214, 80), 20)
        beam((1214, 80), (1214, 286), 22)
        beam((1214, 80), (515, 245), 5, cable)
        beam((1214, 80), (1303, 245), 5, cable)
        beam((505, 290), (505, 474), 5, cable)
    h.box(218, 278, 263, 297, -568, -489, gold, h.front, h.side)
    h.box(215, 281, 464, 520, -558, -511, gold, h.front, h.side)
    h.m.tube([h.at(248, y, d-1040) for d, y in [(506, 519), (506, 539),
        (519, 553), (513, 568), (494, 568), (489, 549)]], 6*h.s, 5, cable)
    for d in (334, 355):
        h.timber((334, 493, d), (334, 907, d), 4, gold)
    for y in range(502, 905, 28): h.timber((334, y, 334), (334, y, 355), 4, gold)
    return h

def cargo_ship():
    h = Hull('CargoShip', 'cargo_ship', 'cargo_ship', 80*479/1169, wall=336)
    h.cx = 160
    gold = h.swatch(718, 450, 737, 504, 'side')
    white = h.swatch(1210, 497, 1249, 560, 'side')
    deck = h.swatch(572, 633, 699, 668, 'side')
    cable = h.swatch(1364, 424, 1394, 464, 'side')
    # The bow rakes forward above the waterline. Each station gives the
    # deck half-width, keel half-width, sheer and keel height.
    stations = [(0, 6, 3, 578, 584), (21, 52, 10, 582, 617),
                (44, 86, 23, 587, 741), (85, 113, 66, 594, 750),
                (177, 127, 94, 618, 751), (861, 127, 94, 618, 751),
                (898, 127, 94, 601, 751), (1118, 121, 89, 601, 751),
                (1147, 102, 64, 601, 705), (1169, 61, 30, 601, 663)]
    rings = []
    for d, r, k, y, z in stations:
        chine = min(676, y+(z-y)*.73)
        rings.append([h.at(160+x, row, d) for x, row in
                      [(-r, y), (r, y), (.91*r, chine), (k, z), (-k, z), (-.91*r, chine)]])
    def hull_paint(q, n):
        if abs(n.z) > .78: return deck(q, n) if n.z > 0 else h.swatch(546, 696, 781, 740, 'side')(q, n)
        if n.y < -.65: return h.front(q)
        return h.side(q) if abs(n.x) > .35 else deck(q, n)
    h.m.loft(rings, hull_paint, flat=True)
    for a, b, r in ((22, 86, 54), (86, 177, 101), (177, 1119, 119), (1119, 1169, 72)):
        h.solid(160-r, 160+r, 611, a, b)
    for a, b, y in [(1199, 1378, 476), (1378, 1461, 530), (1190, 1297, 428)]:
        foot = 478 if y == 428 else 604
        h.box(63, 257, y, foot, a-336, b-336, white, h.front, h.side, h.front)
        h.solid(63, 257, y, a-336, b-336, foot)
    h.box(45, 275, 451, 470, 850, 970, white, h.front, h.side)
    h.box(89, 231, 418, 431, 845, 969, white, h.front, h.side)
    h.section(120, 200, [(1008, 529), (1024, 382), (1073, 382), (1085, 529)],
              cable, h.side)
    for a, b, y in [(517, 613, 552), (619, 707, 561), (765, 852, 552),
                    (860, 938, 561), (943, 1024, 552), (1082, 1136, 553), (1137, 1190, 552)]:
        for x in (53, 164):
            h.box(x, x+103, y, 619, a-336, b-336, h.swatch(a+4, y+5, b-4, 591, 'side'),
                  side=h.side)
    for d in (392, 714):
        h.box(140, 180, 428, 618, d-14, d+14, gold, side=h.side)
        h.box(151, 169, 452, 469, d-204, d, gold, side=h.side)
        h.timber((160, 519, d), (160, 462, d-65), 8, gold)
        h.timber((160, 468, d-204), (160, 526, d-204), 3, cable)
        h.box(154, 166, 514, 535, d-210, d-198, gold)
    for d, y, foot in ((87, 494, 599), (936, 273, 419)):
        h.timber((160, y, d), (160, foot, d), 7, gold)
        for row in (y+27, y+59): h.timber((131, row, d), (189, row, d), 4, gold)
    for x in (38, 282):
        for d in range(184, 880, 68): h.timber((x, 594, d), (x, 619, d), 3, gold)
        h.timber((x, 594, 183), (x, 594, 875), 3, gold)
    return h


def aircraft(h, sections, skin, count=12):
    # Stations from nose to tail, in the side elevation. The front elevation
    # gives the breadth where the fuselage is widest.
    def paint(q, n):
        if n.y < -.72: return h.front(q)
        if abs(n.x) > .37: return h.side(q)
        return skin(q, n)
    rings = [[h.at(h.cx+r*math.cos(t), (a+b)/2+(b-a)*math.sin(t)/2, d-h.w)
              for t in (math.tau*i/count for i in range(count))] for d, a, b, r in sections]
    h.m.loft(rings, paint)
    for (a, y, z, r), (b, yy, zz, rr) in zip(sections, sections[1:]):
        h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))

def wings(h, stations, skin, face):
    for sign in (-1, 1):
        rings = []
        for x, y, lead, trail, thick in stations:
            rings.append([h.at(h.cx+sign*x, row, d-h.w) for row, d in
                         [(y, lead), (y+thick, lead), (y+thick, trail), (y, trail)]])
        h.m.loft(rings[::sign], lambda q, n: face(q, n) if n.y < -.65 else skin(q, n), flat=True)
        for (x, y, a, b, t), (xx, yy, aa, bb, tt) in zip(stations, stations[1:]):
            l, r = sorted((h.cx+sign*x, h.cx+sign*xx))
            h.solid(l, r, min(y, yy), (a+aa)/2-h.w, (b+bb)/2-h.w, max(y+t, yy+tt))

def wheel(h, x, d, r, half, tyre):
    h.m.loft([[h.at(x+offset, h.g-r-r*math.sin(t), d-h.w+r*math.cos(t))
               for t in (i*math.tau/8 for i in range(8))] for offset in (-half, half)],
             lambda q, n: h.side(q) if abs(n.x) > .8 else tyre(q, n))
    h.solid(x-half, x+half, h.g-2*r, d-h.w-r, d-h.w+r)

def airliner():
    h = Hull('Airliner', 'airliner', 'airliner', 36*284/875, wall=637)
    h.cx = 307
    skin = h.swatch(810, 505, 1075, 522, 'side')
    tyre = h.swatch(209, 627, 219, 648)
    aircraft(h, [(637, 563, 571, 4), (650, 544, 586, 19), (691, 513, 598, 43),
                 (742, 499, 605, 55), (1236, 499, 604, 55), (1347, 499, 586, 43),
                 (1446, 507, 554, 24), (1489, 515, 536, 10)], skin, 16)
    wings(h, [(40, 550, 929, 1150, 24), (123, 553, 1010, 1174, 16),
              (276, 542, 1182, 1231, 7), (280, 519, 1192, 1229, 6)], skin, h.front)
    wings(h, [(7, 516, 1386, 1465, 9), (116, 507, 1487, 1512, 4)], skin, h.front)
    h.section(301, 313, [(1312-637, 502), (1360-637, 480), (1455-637, 373),
                          (1492-637, 372), (1458-637, 513)], skin)
    for x in (177, 436):
        h.box(x-8, x+8, 554, 585, 366, 405, skin)
        h.m.loft([[h.at(x+r*math.cos(t), 596+r*math.sin(t), d-h.w)
                   for t in (math.tau*i/16 for i in range(16))]
                  for d, r in [(928, 29), (938, 33), (1009, 31), (1047, 17)]],
                 lambda q, n: h.front(q) if abs(n.y) > .8 else h.side(q) if abs(n.x) > .45 else skin(q, n))
        h.solid(x-30, x+30, 566, 291, 410, 626)
    for centre in (193, 420):
        h.timber((centre, 566, 442), (centre, 640, 442), 8, tyre)
        h.box(centre-7, centre+7, 635, 644, 434, 465, tyre)
        for d in (1073, 1098):
            for x in (centre-10, centre+10): wheel(h, x, d, 14, 6, tyre)
    h.timber((307, 603, 109), (307, 644, 109), 6, tyre)
    for x in (300, 314): wheel(h, x, 746, 11, 5, tyre)
    return h

def small_plane():
    h = Hull('SmallPlane', 'small_plane', 'small_plane', 8*312/675, wall=837)
    h.cx = 406
    skin = h.swatch(109, 431, 289, 446)
    teal = h.swatch(915, 545, 976, 564, 'side')
    tyre = h.swatch(284, 621, 300, 652)
    aircraft(h, [(867, 502, 554, 39), (892, 486, 570, 65), (950, 485, 584, 76),
                 (1009, 425, 594, 79), (1146, 447, 589, 74), (1294, 470, 569, 48),
                 (1452, 482, 538, 21), (1494, 493, 524, 13)], skin, 10)
    wings(h, [(0, 427, 1003, 1150, 29), (331, 429, 1008, 1144, 25),
              (371, 432, 1019, 1127, 22), (382, 441, 1043, 1103, 9)], skin, h.front)
    wings(h, [(8, 504, 1392, 1483, 13), (116, 509, 1476, 1512, 5)], teal, teal)
    h.section(400, 412, [(1320-837, 481), (1372-837, 462), (1433-837, 359),
                         (1466-837, 359), (1483-837, 370), (1494-837, 514)], skin)
    for sign in (-1, 1):
        x = 406+114*sign
        h.timber((406+55*sign, 577, 174), (x, 637, 147), 12, skin)
        h.timber((406+71*sign, 565, 156), (406+241*sign, 450, 202), 9, skin)
        wheel(h, x, 984, 31, 12, tyre)
    h.timber((406, 536, 582), (406, 598, 609), 6, skin)
    h.m.lathe(h.at(400, 598, 609), (1, 0, 0), [(0, 15*h.s), (12*h.s, 15*h.s)], 8, tyre, True)
    h.box(398, 414, 357, 640, 18, 28, tyre, h.front, h.side, h.front)
    h.m.lathe(h.at(406, 522, 0), (0, 1, 0), [(0, 4*h.s), (16*h.s, 17*h.s),
              (33*h.s, 18*h.s)], 10, skin, True)
    return h

def metro_station():
    h = Hull('MetroStation', 'metro_station', 'metro_station', 20*543/1080, wall=1242)
    h.cx = 568
    stone = h.swatch(1410, 577, 1451, 738, 'side')
    rail = h.swatch(451, 603, 617, 628)
    h.box(68, 1070, 296, 489, 0, 231, stone, h.front, h.side, h.front)
    h.box(48, 1092, 287, 341, -68, 255, stone, h.front, h.side, h.front)
    h.box(28, 1108, 488, 539, -69, 257, stone, h.front, h.side, h.front)
    h.solid(30, 1106, 287, -69, 257, 539)
    for x, width, top in ((91, 23, 281), (414, 18, 266), (760, 18, 266), (1047, 23, 281)):
        for d in (-14, 206):
            h.box(x-width, x+width, top, h.g, d-width, d+width, stone, h.front)
            h.solid(x-width, x+width, top, d-width, d+width)
    h.box(330, 840, 672, h.g, 146, 217, stone, h.front, None, h.front)
    h.solid(330, 840, 672, 146, 217)
    h.box(317, 829, 636, 674, 66, 217, stone, h.front)
    h.solid(317, 829, 636, 66, 217, 674)
    for a, b in ((55, 104), (337, 434), (741, 836), (1036, 1082)):
        h.box(a, b, 766, h.g, -49, 0, stone, h.front)
        h.solid(a, b, 766, -49, 0)
    for x, sign in ((119, 1), (1017, -1)):
        for i in range(12):
            a, b = sorted((x+sign*i*17, x+sign*(i+1)*17))
            y = 806-(i+1)*14
            h.box(a, b, y, min(h.g, y+43), 72, 144, stone, h.front, h.side)
            h.solid(a, b, y, 72, 144, min(y+43, h.g))
        for d in (70, 145):
            h.timber((x, 765, d), (x+sign*204, 599, d), 6, rail)
            for i in range(5):
                y, a = 765-i*41.5, x+sign*51*i
                h.timber((a, y, d), (a, y+42, d), 5, rail)
        a, b = sorted((x+sign*29, x+sign*171))
        h.push([(a, 802), (b, 802), (b if sign == 1 else a, 695)], 68, 145,
               back='front', sides=stone, top=stone)
    return h

def build(n):
    h = globals()[n]()
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--')+1:]: build(n)
