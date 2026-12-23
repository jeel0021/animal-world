"""The police patrol car. blender -b --factory-startup --python-exit-code 1 -P scripts/models/police_car.py
Numbers are pixels in concept/vehicles/police_side.webp unless a comment says otherwise. Right-hand drive."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from car import *
start(); F = 'vehicles/police_side.webp'; E = 'vehicles/police_ends.webp'; P = 'vehicles/police_parts.webp'; W = .88; XS = .00405
# Things that are built as real shapes are painted out of the sheet behind them, or they would show twice.
side, ends_, ART = picture(F), picture(E), {}
side[340:426, 1004:1075] = side[274:360, 944:1015]                                        # search lamp: paint from further up the same pillar
for x in range(64, 136): ends_[430:512, x] = ends_[430:512, 574-x]                        # the same lamp from the front: the other pillar
for x in range(696, 902): ends_[480:672, x] = ends_[480:672, 901+abs((x-901) % 34-17)]    # spare wheel
ends_[386:402, 770:816] = ends_[386:402, 850:896]                                         # foot of the aerial
ends_[474:544, 1208:1356] = ends_[546:616, 1208:1356]; ends_[708:802, 1268:1300] = ends_[708:802, 1310:1342]   # light bar and aerial from above
def cut(sheet, l, t, r, b): c = sheet[t:b, l:r]; m = object_mask(c); return spread(c), m
crops = dict(guard=(F,1402,487,1482,750,1), casing=(F,980,398,1034,460,1), side=(F, 90, 220, 1445, 796, 1), front=(E, 64, 394, 512, 728, .85), back=(E, 572, 394, 1010, 728, .85), hood=(E, 1157, 77, 1410, 228, .7), roof=(E, 1184, 424, 1382, 800, .6), tyre=(E, 82, 722, 130, 760, .9), wheel=(P, 88, 28, 412, 360, .5), bar=(P, 582, 26, 910, 362, .3), seat=(P, 114, 380, 386, 800, .45), light=(P, 384, 864, 640, 990, .5), lamp=(E, 79, 434, 129, 484, .9))
for n, sheet in dict(side=side, front=ends_, back=ends_).items(): f, l, t, r, b, d = crops[n]; rgb, ART[n] = cut(sheet, l, t, r, b); crops[n] = (rgb, l, t, r, b, d)
for n in ('hood', 'roof'): f, l, t, r, b, d = crops[n]; crops[n] = (ends_[t:b, l:r], l, t, r, b, d); ART[n] = np.ones((b-t, r-l), bool)
A = Atlas(crops, keep=('tyre',), masks=ART); M = material('PoliceCar', A, metal=.25); GLASS = bpy.data.materials.new('Glass')
class Sheet(View):   # the front and back pictures are drawn a little lower than the side, so heights are matched point by point
    FRONT = ((232, 398), (260, 409), (444, 525), (507, 565), (522, 575), (622, 629), (640, 638), (770, 715), (892, 763)); BACK = ((232, 398), (272, 417), (417, 523), (488, 542), (628, 633), (640, 640), (770, 713), (892, 763))
    def front(self, pts, n=None): return [self.A.uv('front', 287+p.x/XS, np.interp(self.py(p), *zip(*self.FRONT))) for p in pts]
    def back(self, pts, n=None): return [self.A.uv('back', 791-p.x/XS, np.interp(self.py(p), *zip(*self.BACK))) for p in pts]
v = Sheet(A, .0028, 772, 892, XS, 1, 0, 0, 0); at = v.at
DARK = finish(A,'side',1341,652,1410,700)
TRIM = finish(A,'back',582,647,650,676)
LINING = finish(A,'seat',162,513,338,673)
root = pivot('PoliceCar', (0, 0, 0)); m = Mesh(None); g = Mesh(lambda p, n: [(0, 0)]*len(p))
def half(py):   # width of the body at a height
    q = ((250, .73), (465, .91), (560, .95), (640, .985), (788, .955))
    for (a, x), (b, y) in zip(q, q[1:]):
        if py <= b: return W*(x+(y-x)*max(0, (py-a)/(b-a)))
    return W*q[-1][1]
def panel(pts, paint=v.side, inside=LINING): skin(m, [at(a, b, half(b)) for a, b in pts], paint, inside, (1, 0, 0))
# sides
k = len(m.f); ARCH_F = [(1354, 768), (1346, 709), (1330, 668), (1303, 636), (1271, 621), (1228, 616), (1189, 618), (1148, 631), (1116, 658), (1094, 699), (1082, 744), (1079, 784)]; ARCH_R = [(470, 784), (465, 764), (456, 718), (440, 673), (417, 641), (381, 621), (326, 617), (276, 621), (240, 640), (210, 681), (197, 717), (190, 768)]
panel([(165, 500), (128, 466), (1098, 466), (1135, 469), (1290, 489), (1360, 504), (1360, 560), (165, 560)]); panel([(165, 560), (1360, 560), (1360, 640), (1360, 710), (1360, 768)]+ARCH_F+ARCH_R+[(165, 768), (165, 710), (165, 640)], inside=DARK)
for arch in (ARCH_F, ARCH_R):
    for a, b in zip(arch, arch[1:]): x = half(700); m.face([at(*a, x), at(*a, x-.27), at(*b, x-.27), at(*b, x)], DARK)   # looks at the wheel
C = dict(rear=[(275, 284), (382, 284), (326, 456), (206, 456)], mid=[(431, 284), (662, 284), (677, 456), (383, 456)], fore=[(719, 284), (880, 284), (905, 293), (990, 394), (990, 456), (745, 456)])
panel([(222, 250), (930, 250), (948, 260), (930, 268), (905, 293), (880, 284), (719, 284), (662, 284), (431, 284), (382, 284), (275, 284)])                      # above the windows
panel([(206, 456), (326, 456), (383, 456), (677, 456), (745, 456), (990, 456), (990, 394), (1070, 394), (1116, 444), (1098, 466), (128, 466), (131, 440)])      # below them
panel([(222, 250), (275, 284), (206, 456), (131, 440), (135, 417), (199, 272)]); panel([(382, 284), (431, 284), (383, 456), (326, 456)]); panel([(662, 284), (719, 284), (745, 456), (677, 456)]); panel([(905, 293), (930, 268), (948, 260), (1070, 394), (990, 394)])
for q in C.values(): skin(g, [at(a, b, half(b)-.006) for a, b in q], None, None, (1, 0, 0))
m.mirror(k); g.mirror()
# ends: bent sheets, rows from the top down. (height, middle, corner)
ANG = (-90, -72, -54, -36, -18, 0, 18, 36, 54, 72, 90)
def bend(py, f, s): return [at(s+(f-s)*max(0, math.cos(math.radians(a)))**.45, py, half(py)*math.copysign(abs(math.sin(math.radians(a)))**.55, a)) for a in ANG]
def ends(rows, paint, out):
    for a, b in zip(rows, rows[1:]):
        for i in range(10): skin(m, [a[i], a[i+1], b[i+1], b[i]], lambda p, n: v.side(p) if abs(n.x) > .75 else paint(p), LINING if paint == v.back else None, V((a[i].x, 0, 0))*.5+V(out))
ends([bend(*q) for q in ((504, 1394, 1360), (522, 1412, 1360), (634, 1414, 1360), (640, 1436, 1360), (710, 1436, 1360), (768, 1412, 1360))], v.front, (0, -1, 0))
ends([bend(*q) for q in ((466, 128, 128), (490, 124, 165), (628, 124, 165), (640, 99, 165), (710, 99, 165), (768, 118, 165))], v.back, (0, 1, 0))
def screen(top, bottom, cut, paint, out):
    """Window at an end: a painted frame with glass in it. cut: glass edge from the frame at the top, bottom and sides, 0..1."""
    (a, b), (c, d) = top, bottom; o = [at(a, b, half(b)), at(a, b, -half(b)), at(c, d, -half(d)), at(c, d, half(d))]; mix = lambda s, t: (o[0]*(1-s)+o[1]*s)*(1-t)+(o[3]*(1-s)+o[2]*s)*t
    q = [mix(cut[2], cut[0]), mix(1-cut[2], cut[0]), mix(1-cut[2], 1-cut[1]), mix(cut[2], 1-cut[1])]
    for i in range(4): skin(m, [o[i], o[(i+1) % 4], q[(i+1) % 4], q[i]], paint, DARK, out)
    skin(g, q, None, None, out)
screen((948, 260), (1116, 444), (.12, .06, .07), v.front, (0, -1, .8)); screen((199, 272), (135, 417), (.10, .08, .115), v.back, (0, 1, .5))
for a, b in (((135, 417), (131, 440)), ((131, 440), (128, 466))): skin(m, [at(*a, half(a[1])), at(*a, -half(a[1])), at(*b, -half(b[1])), at(*b, half(b[1]))], v.back, LINING, (0, 1, 0))
# bonnet and roof: arched strips. (place, height at the edge, height in the middle)
def strips(rows, paint, inside=None):
    X = [math.copysign(abs(math.sin(math.radians(a)))**.55, a) for a in ANG]
    rows = [q if len(q) > 3 else [at(q[0], q[1]+(q[2]-q[1])*(1-abs(x)**5), half(q[1])*x) for x in X] for q in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(10): skin(m, [a[i], a[i+1], b[i+1], b[i]], paint, inside, (0, 0, 1))
skin(m, [at(1098, 466, half(466)), at(1116, 444, half(444)), at(1135, 469, half(469))], v.side, None, (1, 0, 0)); skin(m, [at(1098, 466, -half(466)), at(1116, 444, -half(444)), at(1135, 469, -half(469))], v.side, None, (-1, 0, 0))
strips([(1116, 444, 441), (1135, 469, 444), (1290, 489, 463), (1360, 504, 485), bend(504, 1394, 1360)], lambda pts, n: [A.uv('hood', 1283-p.x/W*124, 80+(1394-v.px(p))*.52) for p in pts])
strips([(199, 272, 271), (222, 250, 243), (262, 250, 233), (400, 250, 231), (600, 250, 231), (760, 250, 232), (905, 250, 237), (930, 250, 245), (948, 260, 259)], lambda pts, n: [A.uv('roof', 1283-p.x/W*132, 426+(948-v.px(p))*.498) for p in pts], LINING)
# mirrors, search lamp, aerial, bull bar, plates under the car
k = len(m.f); x = half(430)
m.box((x-.03,v.y(1034),v.z(462)),(x+.02,v.y(1010),v.z(446)),DARK,.009)
def housing(q,n): return [A.uv('front',492+(p.x-x-.09)/.075*14,507-(p.z-v.z(431))/.087*17) for p in q]
def casing(q,n): return [A.uv('casing',1007+v.px(p)-1014,429+(v.py(p)-431)*.86) for p in q]
mirror_shell(m,v,x,1014,431,housing,finish(A,'front',350,444,399,480),finish(A,'front',478,490,505,521),casing)
BAR = [(1412, 510), (1432, 500), (1448, 508), (1456, 530), (1464, 575), (1467, 614), (1464, 665), (1458, 702), (1444, 732), (1414, 740)]; IRON = finish(A,'front',215,567,355,579)
def guard(q,n):
    if abs(n.x) > .45: return [A.uv('guard',v.px(p),v.py(p)) for p in q]
    return [A.uv('front',387+(p.x-.405)*290,np.interp(v.py(p),[500,577,631,740],[574,625,647,710])) for p in q]
m.tube([at(a, b, .405) for a, b in BAR], .026, 6, guard, False)
for a, b in ((1461, 577), (1466, 631)): m.tube([at(1405, b, .405), at(a, b, .405)], .018, 5, IRON, False)
m.mirror(k)
# Each crossbar uses its own rolled highlight and chipped paint.
for a,b,y in ((1442,503,573),(1467,614,626),(1465,654,647),(1444,732,710)):
    def crossbar(q,n):
        return [A.uv('front',287+p.x*194,y-(p.z-v.z(b))*275) for p in q]
    m.tube([at(a,b,-.405),at(a,b,.405)],.024,6,crossbar,False)
c = at(1041, 372, -.80); m.lathe(c, (0, -1, 0), [(-.075, .001), (-.065, .045), (-.02, .076), (.035, .082), (.045, .074)], 12, DARK); m.lathe(c, (0, -1, 0), [(.040, .076), (.056, .045), (.060, .001)], 12, disc(A, 'lamp', 104, 459, 22, c, .080, 'y')); m.tube([c+V((0, 0, -.07)), at(1041, 426, -.775)], .014, 5, DARK, False)
m.tube([at(295, 238, 0), at(295, 226, 0), at(295, 222, 0), at(295, 154, 0), at(295, 148, 0)], [.034, .026, .011, .007, .011], 6, DARK)
q = W-.28; m.box((-q, v.y(1358), v.z(786)), (q, v.y(1079), v.z(530)), DARK); m.box((-q, v.y(468), v.z(786)), (q, v.y(150), v.z(620)), DARK); m.box((-W*.95, v.y(1082), v.z(787)), (W*.95, v.y(466), v.z(772)), TRIM)
# light bar: the foot belongs to the body, each half of the glass is its own part so that it can flash
def bar_paint(p, n):
    c = v.y(761); s = 1 if sum(q.x for q in p) > 0 else -1
    if abs(n.x) > .7: return [A.uv('light', 511+s*(62+(q.y-c)/.13*30), 984-(q.z-v.z(238))/(v.z(183)-v.z(238))*114) for q in p]
    if n.z > .6: return [A.uv('light', 511+q.x/.318*116, 898-(q.y-c)/.13*16) for q in p]
    return [A.uv('light', 511+q.x/.318*122, 984-(q.z-v.z(238))/(v.z(183)-v.z(238))*114) for q in p]
m.box((-.30, v.y(806), v.z(240)), (.30, v.y(716), v.z(220)), bar_paint); m.box((-.318, v.y(810), v.z(221)), (.318, v.y(711), v.z(213)), bar_paint)
def glass_half(name, s):
    b = Mesh(None); x0, x1 = sorted((0, s*.30)); r = lambda z, c: [V((x0+(c if s < 0 else 0), v.y(806)+c, z)), V((x1-(c if s > 0 else 0), v.y(806)+c, z)), V((x1-(c if s > 0 else 0), v.y(716)-c, z)), V((x0+(c if s < 0 else 0), v.y(716)-c, z))]
    b.loft([r(v.z(214), 0), r(v.z(192), .004), r(v.z(183), .03)], bar_paint, True, True, True); b.build(name, M, root); return b.tris
# inside
hip = at(780, 649, -.38); m.loft([[V((s*W*.88, y, z)) for y, z in ((v.y(1108), v.z(466)), (v.y(1000), v.z(474)), (v.y(975), v.z(500)), (v.y(1000), v.z(570)), (v.y(1108), v.z(610)))] for s in (-1, 1)], TRIM)
for s in (1, -1): seat(m, A, (s*.38, hip.y, hip.z), .25, 'seat', 122, 378, (480, 692), (694, 794), head=(388, 472)); m.box((s*.38-.2, hip.y-.28, v.z(776)), (s*.38+.2, hip.y+.14, hip.z-.14), TRIM)
seat(m, A, (0, v.y(470), hip.z), .54, 'seat', 122, 378, (480, 692), (694, 794), .50); m.box((-.52, v.y(470)-.26, v.z(776)), (.52, v.y(470)+.14, hip.z-.14), TRIM)
m.box((-.09, v.y(130), v.z(600)), (.09, v.y(108), v.z(500)), DARK)   # holds the spare wheel
m.build('Body', M, root); body = m.tris; g.build('Glass', GLASS, root); body += glass_half('Beacon_Red', -1)+glass_half('Beacon_Blue', 1)
c = hip+WHEEL_FROM_SEAT; tw = pivot('Wheel_Turn', c, root); s = steering_wheel(A, c, 'bar', 746, 193, 163); s.build('SteeringWheel', M, tw, c); touch(root, hip, hip+V((.13, -.52, FLOOR_FROM_SEAT)), tw, c+V((WHEEL_RADIUS, 0, 0)))
make = lambda c, axis='x', half=.10: (road_wheel(A, c, 126*v.s, half, .67, ('wheel', 250, 194, 160), ('tyre', 106, 21, 724, 757), axis), M)
q = make(at(88, 545), 'y', .085)[0]; q.build('Spare', M, root)
w = sockets(root, hip, at(1215, 766), at(329, 766), make, at(60, 700), W-.12); print('parts', body, s.tris, q.tris, w); save('PoliceCar', 'police_car')
