"""The Old City buildings. blender -b --factory-startup --python-exit-code 1 -P scripts/models/houses.py -- <name>
Names: shop_house, sweet_shop, garage, apartment, haveli, chai_tapri. Numbers are pixels in concept/buildings/<name>.webp."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from house import *

def shop_house():
    h = House('ShopHouse', 'shop_house', 'buildings/shop_house.webp', .0088, (108, 44, 722, 980), (818, 44, 1422, 980), 415, 978, 928, (950, 540, 1190, 840), (300, 235), (121, 711, 480)); WALL, WOOD = h.dot(280, 560), h.dot(300, 250)
    h.block(121, 711, 943, 978, -14, 484); h.block(127, 705, 126, 943, 0, 480); h.block(120, 712, 508, 530, -9, 486); h.block(111, 720, 126, 150, -24, 492); h.parapet(128, 703, 48, 126, -8, 484)
    h.cover(190, 650, 165, 255, WOOD); h.cover(198, 636, 392, 505, WOOD); h.cover(403, 430, 200, 392, WOOD, -2); h.cover(196, 224, 200, 392, WALL, -2); h.cover(612, 640, 200, 392, WALL, -2); h.cover(150, 685, 580, 656, WALL); h.cover(205, 625, 505, 578, WALL)
    h.block(188, 645, 480, 507, -84, 0); h.block(198, 636, 392, 480, -72, -62)
    for a in (198, 626): h.block(a, a+10, 392, 480, -62, 0)
    for a in (198, 405, 613): h.block(a, a+23, 190, 392, -72, -52); h.part(a+4, a+34, [(0, 505), (-68, 505), (-62, 532), (-34, 548), (-10, 576), (0, 576)])
    h.block(198, 636, 186, 232, -72, -58); h.part(148, 684, [(-98, 166), (-98, 184), (0, 186), (0, 146)], top=WOOD)
    h.part(167, 670, [(-12, 592), (-84, 626), (-104, 634), (-106, 657), (-101, 657), (-98, 640), (-12, 603)], top=h.dot(400, 620))
    for a in (160, 676): h.tube([(a, 712, -4), (a, 628, -84)], .02, h.dot(676, 660)); h.tube([(a, 592, -8), (a, 712, -4)], .02, h.dot(676, 660))
    h.tube([(155, 589, -10), (682, 589, -10)], .035, h.dot(400, 589)); h.solid(121, 711, 48, -14, 484); h.solid(188, 645, 392, -84, 0, 507); h.save()
def sweet_shop():
    h = House('SweetShop', 'sweet_shop', 'buildings/sweet_shop.webp', .0092, (52, 292, 822, 760), (884, 292, 1484, 760), 436, 757, 1022, (1060, 360, 1300, 600), (560, 480), (58, 812, 453)); IN = h.dot(560, 560)
    for a, b in ((58, 150), (715, 812)): h.block(a, b, 320, 722, 0, 453); h.block(a-4, b+5, 722, 757, -30, 458)
    h.block(150, 715, 320, 440, 0, 453); h.block(150, 715, 440, 757, 170, 453); h.block(150, 715, 737, 757, -22, 170, top=h.dot(620, 715)); h.block(54, 820, 296, 328, -16, 459)
    for a in (150, 714.5): h.m.face([h.at(a, y, d) for y, d in ((737, 0), (440, 0), (440, 170), (737, 170))][::1 if a < 400 else -1], IN, True)   # inner walls, just in front of the piers
    h.block(158, 545, 640, 737, 12, 72, top=h.dot(350, 642)); h.block(167, 535, 545, 640, 18, 64, top=h.dot(250, 555), sides=h.dot(250, 552))
    for a, b in ((122, 152), (712, 740)): h.block(a, b, 440, 722, -10, 0); h.part(a+4, b-4, [(0, 440), (-92, 440), (-40, 470), (-22, 512), (0, 520)])
    h.part(58, 812, [(0, 324), (-104, 404), (-126, 410), (-132, 442), (-126, 442), (-118, 416), (-104, 412), (0, 338)], under=h.dot(200, 425)); h.cover(58, 812, 330, 440, h.dot(100, 560), -1)
    h.solid(54, 150, 296, -30, 458); h.solid(715, 820, 296, -30, 458); h.solid(150, 715, 296, 170, 458); h.solid(150, 715, 296, 0, 170, 440); h.solid(158, 545, 545, 12, 72); h.solid(150, 715, 737, -22, 170); h.save()
def garage():
    h = House('Garage', 'garage', 'buildings/garage.webp', .0105, (18, 262, 840, 802), (876, 262, 1516, 802), 430, 799, 942, (1180, 420, 1300, 500), (560, 560), (42, 820, 548)); IN = h.dot(560, 590); TIN = lambda a, b: lambda pts, n: [h.A.uv('front', h.cx+p.x/h.s*.93, 282+min(max((p.y/h.s-a)/(b-a), 0), 1)*96) for p in pts]
    for a, b in ((42, 215), (655, 820)): h.block(a, b, 398, 757, 0, 548); h.block(a-4, b+3 if a > 300 else b, 757, 799, -5, 552)
    h.block(215, 655, 398, 518, 0, 548); h.block(215, 655, 518, 799, 420, 548); h.block(215, 655, 795, 799, 0, 420, top=h.dot(430, 785))
    for a in (215.5, 654.5): h.m.face([h.at(a, y, d) for y, d in ((795, 0), (518, 0), (518, 420), (795, 420))][::1 if a < 400 else -1], IN, True)
    for a, b in ((190, 217), (653, 682)): h.block(a, b, 518, 795, -9, 6)
    h.block(178, 692, 490, 520, -12, 4); h.block(265, 613, 412, 481, -7, 0); h.part(22, 836, [(-60, 266), (-60, 400), (572, 400), (572, 392)], top=h.dot(430, 330), face=lambda pts: h.front([V((p.x*(1-.095*(q-0)), p.y, p.z)) for p in pts for q in [min(max((400-(h.g-p.z/h.s))/134, 0), 1)]]))
    tin = [(-60+632*i/4, 266+126*i/4) for i in range(5)]
    for i, (p, q) in enumerate(zip(tin, tin[1:])): h.m.face([h.at(22, p[1]-1, p[0]), h.at(836, p[1]-1, p[0]), h.at(836, q[1]-1, q[0]), h.at(22, q[1]-1, q[0])], TIN(p[0], q[0]) if i % 2 == 0 else TIN(q[0], p[0]), True)   # sheets of tin, every second one turned so the ends meet
    for a, b in ((42, 189), (683, 820)): h.cover(a-4, b, 757, 799, h.dot(46, 778), -6.5)
    for x in (150, 722): h.cover(x-85 if x < 400 else x-42, x+42 if x < 400 else x+88, 697, 757, h.dot(60, 700), -1); [h.round(x, -44, [(y+18, 34), (y+17, 39), (y+3, 39), (y+1, 34)]+([(y+1, 17)] if i == 4 else []), 14, h.dot(150, 735)) for i, y in enumerate((779, 754, 729, 704, 699))]
    for a in (52, 224, 636, 794): h.part(a, a+14, [(0, 400), (-46, 400), (-38, 412), (-8, 456), (0, 456)])
    h.solid(38, 215, 266, -5, 552); h.solid(655, 823, 266, -5, 552); h.solid(215, 655, 266, 420, 552); h.solid(215, 655, 266, -60, 420, 518)
    for x in (150, 722): h.solid(x-38, x+38, 697, -84, -5)
    h.save()
def apartment():
    h = House('Apartment', 'apartment', 'buildings/apartment.webp', .0145, (112, 14, 730, 1000), (872, 14, 1424, 1000), 419, 998, 950, (1150, 360, 1230, 510), (430, 640), (126, 713, 458)); WALL = h.dot(545, 460); IRON = h.dot(336, 700)
    h.block(126, 713, 953, 998, -8, 462); h.block(128, 708, 134, 953, 0, 458); h.block(114, 726, 134, 152, -22, 470); h.parapet(133, 707, 76, 134, -16, 458)
    for y in (332, 522, 713): h.block(120, 718, y, y+18, -12, 466)
    for y in (268, 460, 652):
        h.cover(327, 530, y, y+58, lambda pts, n: h.front([p+V((0, 0, 50*h.s)) for p in pts])); h.block(327, 530, y+58, y+74, -52, 0); h.block(329, 528, y, y+58, -50, -47)
        for a in (329, 525): h.block(a, a+3, y, y+58, -47, 0)
        h.part(345, 512, [(0, y+74), (-44, y+74), (-14, y+98), (0, y+112)])
    for y in (231, 422, 613):
        for a in (159, 638): h.block(a, a+47, y, y+42, -24, 0, sides=h.dot(a+4, y+6), top=h.dot(a+4, y+6))
    h.block(290, 557, 982, 998, -74, 0, top=h.dot(420, 960)); h.block(330, 516, 967, 982, -40, 0, top=h.dot(420, 960))
    for a in (310, 536): h.cover(a-22, a+22, 943, 980, lambda pts, n, k=-68 if a < 400 else 68: h.front([p+V((k*h.s, 0, 0)) for p in pts])); h.round(a, -46, [(981, 12), (962, 18), (942, 20), (928, 14), (920, 18), (921, 13)], 10)
    h.round(605, 330, [(134, 40), (30, 40), (22, 30), (18, 4)], 12, lambda pts, n=None: [h.A.uv('front', 605+p.x/h.s*0+(p.x-h.at(605, 0, 0).x)/h.s, 76-(h.g-p.z/h.s-134)*-.5) for p in pts])
    for a in (149, 690): h.round(a, -4, [(76, 9), (62, 14), (54, 10), (46, 11), (36, 6), (30, 1)], 8)
    h.solid(126, 713, 76, -8, 462); h.solid(290, 557, 982, -74, 0); h.solid(327, 530, 268, -52, 0, 726); h.save()
def haveli():
    h = House('Haveli', 'haveli', 'buildings/haveli.webp', .0125, (76, 30, 820, 990), (894, 30, 1460, 990), 447, 988, 985, (1010, 440, 1140, 620), (430, 270), (92, 803, 455)); WALL, STONE, DEEP = h.dot(290, 300), h.dot(450, 180), h.dot(365, 260)
    h.block(92, 803, 933, 988, -26, 458); h.block(98, 795, 135, 933, 0, 455); h.block(78, 818, 135, 153, -32, 472); h.block(95, 800, 153, 182, -14, 458); h.parapet(100, 797, 62, 135, -18, 455)
    for y in (386, 643): h.block(92, 803, y, y+29, -16, 460)
    for a in (98, 766): h.block(a, a+29, 672, 933, -14, 0)
    for y in (0, 257):
        h.cover(312, 586, y+200, y+312, DEEP, -1); h.cover(330, 568, y+240, y+312, lambda pts, n=None: h.front(pts), -2); h.cover(312, 586, y+312, y+425, WALL)
        h.block(310, 586, y+366, y+384, -76, 0, top=STONE); h.block(317, 581, y+312, y+366, -68, -58)
        for a in (317, 571): h.block(a, a+10, y+312, y+366, -58, 0)
        for a in (316, 400, 484, 568): h.block(a, a+14, y+204, y+312, -68, -55); h.cover(a-2, a+16, y+230, y+312, DEEP, -3); h.part(a+4, a+22, [(0, y+384), (-64, y+384), (-50, y+402), (-12, y+422), (0, y+425)])
        h.block(317, 581, y+200, y+238, -68, -56); h.part(294, 604, [(-88, y+196), (-88, y+206), (0, y+206), (0, y+168), (-68, y+176)], top=STONE)
    for a in (328, 543): h.block(a, a+29, 795, 975, -22, 0)
    h.block(328, 572, 690, 730, -16, 0); h.block(328, 572, 972, 988, -40, 0, top=STONE)
    for y in (355, 612, 888):
        for a in (147, 630): h.block(a, a+121, y, y+14, -14, 0)
    for a in (113, 305, 591, 784): h.round(a, -9, [(62, 9), (50, 5), (46, 9), (38, 9), (33, 5), (31, 1)], 8)
    h.solid(92, 803, 62, -26, 458); [h.solid(310, 586, y+168, -76, 0, y+384) for y in (0, 257)]; h.solid(328, 572, 972, -40, 0); h.save()
def chai_tapri():
    h = House('ChaiTapri', 'chai_tapri', 'buildings/chai_tapri.webp', .0042, (146, 210, 800, 814), (984, 210, 1380, 814), 474, 810, 1023, (1090, 660, 1280, 700), (460, 400), (180, 768, 329), .7, 512); WOOD, RED = h.dot(470, 602), h.dot(470, 270)
    for a in (180, 740):
        for d in (0, 301): h.block(a, a+28, 215, 810, d, d+28)
    h.block(186, 762, 607, 770, 5, 324); h.block(175, 773, 593, 608, -6, 334, top=h.dot(470, 598))
    for d in (4, 312): h.block(208, 740, 372, 388, d, d+12); h.part(208, 250, [(d, 386), (d, 428), (d+10, 428), (d+10, 386)]) if d else None
    ring = lambda py, o, sag=0: [h.at(a, py+sag*(1-abs(a-474)/300), d) for a, d in ((180-o, -o), (330, -o), (474, -o), (620, -o), (768+o, -o), (768+o, 165), (768+o, 329+o), (474, 329+o), (180-o, 329+o), (180-o, 165))]
    a, b, c = ring(243, -8, 8), ring(290, 4), ring(366, 16); m = h.m; cloth = lambda pts, n: h.side(pts) if abs(n.x) > .6 else h.front(pts)
    for p, q in ((a, b), (b, c)):
        for i in range(10): j = (i+1) % 10; m.face([q[i], q[j], p[j], p[i]], cloth); m.face([p[i]*.995, p[j]*.995, q[j]*.995, q[i]*.995], h.dot(470, 330))
    mid = h.at(474, 256, 165)
    for i in range(10): m.face([a[i], a[(i+1) % 10], mid], lambda pts, n: [h.A.uv('front', h.cx+p.x/h.s*.5, 266+p.y/h.s*.19) for p in pts]); m.face([mid-V((0, 0, .01)), a[(i+1) % 10]-V((0, 0, .01)), a[i]-V((0, 0, .01))], h.dot(470, 330))
    h.round(326, 150, [(586, 40), (578, 45), (540, 44), (524, 34), (512, 22), (506, 10), (500, 7), (498, 1)], 14); h.tube([(292, 526, 150), (287, 490, 150), (300, 472, 150), (326, 467, 150), (354, 472, 150), (366, 490, 150), (360, 526, 150)], .014, h.dot(326, 469)); h.m.tube([h.at(366, 562, 150), h.at(384, 545, 150), h.at(394, 520, 150)], [.03, .018, .012], 6, h.front)
    for x, r, t, d in ((560, 33, 485, 110), (628, 27, 497, 120), (687, 24, 513, 110), (250, 21, 540, 120)): h.round(x, d, [(592, r-1), (584, r), (t+34, r), (t+24, r*.82), (t+22, r*.9), (t+10, r*.88), (t+6, r*.3), (t, r*.2), (t, .1)], 12)
    for i in range(6): h.round(430+(i % 3)*27, 100+30*(i//3), [(592, 8), (564, 12), (564, 9), (588, 6)], 8, h.dot(455, 548))
    h.solid(175, 773, 593, -6, 334); h.solid(170, 778, 243, -10, 340, 366); h.save()
globals()[sys.argv[-1]]()
