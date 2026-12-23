"""The blue family hatchback. blender -b --factory-startup --python-exit-code 1 -P scripts/models/hatchback.py
Numbers are pixels in concept/vehicles/hatchback_side.webp unless a comment says otherwise. Right-hand drive."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from car import *
start(); F = 'vehicles/hatchback_side.webp'; E = 'vehicles/hatchback_ends.webp'; P = 'vehicles/hatchback_parts.webp'; W = .77; XS = .00349
A = Atlas(dict(side=(F, 40, 120, 1496, 800, 1), front=(E, 34, 326, 532, 800, .85), back=(E, 576, 326, 1032, 800, .85), hood=(E, 1166, 84, 1398, 236, .7), roof=(E, 1214, 476, 1348, 682, .6), tyre=(E, 78, 786, 128, 862, .9), wheel=(P, 64, 34, 440, 422, .5), bar=(P, 570, 30, 962, 430, .3), seat=(P, 100, 484, 398, 942, .45)), keep=('hood', 'roof', 'tyre'))
M = material('Hatchback', A, metal=.35); GLASS = bpy.data.materials.new('Glass'); v = View(A, .0025, 780, 905, XS, 1.33, 286, 804, 865); at = v.at
DARK = finish(A,'front',76,682,193,717)
TRIM = finish(A,'back',589,681,706,714)
LINING = finish(A,'seat',149,642,350,793)
RACK = finish(A,'side',451,128,744,139)
root = pivot('Hatchback', (0, 0, 0)); m = Mesh(None); g = Mesh(lambda p, n: [(0, 0)]*len(p))
def half(py):   # width of the body at a height
    q = ((228, .69), (450, .93), (560, .985), (640, .985), (800, .955))
    for (a, x), (b, y) in zip(q, q[1:]):
        if py <= b: return W*(x+(y-x)*max(0, (py-a)/(b-a)))
    return W*q[-1][1]
def panel(pts, paint=v.side, inside=LINING): skin(m, [at(a, b, half(b)) for a, b in pts], paint, inside, (1, 0, 0))
# sides
k = len(m.f); ARCH_F = [(1385, 745), (1368, 690), (1335, 645), (1295, 622), (1260, 616), (1222, 624), (1186, 647), (1155, 690), (1136, 745), (1130, 797)]; ARCH_R = [(445, 797), (436, 745), (415, 692), (380, 650), (340, 625), (300, 617), (258, 624), (212, 654), (180, 706), (160, 775)]
panel([(110, 492), (80, 450), (1135, 450), (1170, 447), (1300, 477), (1385, 506), (1385, 560), (110, 560)]); panel([(110, 560), (1385, 560)]+ARCH_F+ARCH_R+[(110, 775)], inside=DARK)
for arch in (ARCH_F, ARCH_R):
    for a, b in zip(arch, arch[1:]): x = half(700); m.face([at(*a, x), at(*a, x-.26), at(*b, x-.26), at(*b, x)], DARK)   # looks at the wheel
C = dict(rear=[(254, 252), (376, 248), (322, 438), (184, 438)], mid=[(424, 250), (668, 250), (680, 440), (364, 440)], fore=[(724, 250), (888, 254), (930, 282), (1012, 388), (1012, 444), (744, 444)])
panel([(205, 228), (952, 228), (962, 240), (905, 240), (888, 254), (724, 250), (668, 250), (424, 250), (376, 248), (254, 252)])                            # above the windows
panel([(184, 438), (322, 438), (364, 440), (680, 440), (744, 444), (1012, 444), (1012, 388), (1090, 388), (1135, 442), (1135, 450), (110, 450), (88, 438)])  # below them
panel([(205, 228), (254, 252), (184, 438), (88, 438)]); panel([(376, 248), (424, 250), (364, 440), (322, 438)]); panel([(668, 250), (724, 250), (744, 444), (680, 440)]); panel([(888, 254), (905, 240), (962, 240), (1090, 388), (1012, 388), (930, 282)])
for q in C.values(): skin(g, [at(a, b, half(b)-.006) for a, b in q], None, None, (1, 0, 0))
m.mirror(k); g.mirror()
# ends: bent sheets, rows from the top down. (height, middle, corner)
ANG = (-90, -72, -54, -36, -18, 0, 18, 36, 54, 72, 90)
def bend(py, f, s): return [at(s+(f-s)*max(0, math.cos(math.radians(a)))**.45, py, half(py)*math.copysign(abs(math.sin(math.radians(a)))**.55, a)) for a in ANG]
def ends(rows, paint, out):
    for a, b in zip(rows, rows[1:]):
        for i in range(10): skin(m, [a[i], a[i+1], b[i+1], b[i]], lambda p, n: v.side(p) if abs(n.x) > .75 else paint(p), LINING if paint == v.back else None, V((a[i].x, 0, 0))*.5+V(out))
ends([bend(*q) for q in ((506, 1440, 1385), (524, 1462, 1385), (636, 1470, 1385), (642, 1490, 1385), (710, 1488, 1385), (775, 1462, 1385))], v.front, (0, -1, 0))
ends([bend(*q) for q in ((450, 80, 80), (492, 68, 110), (632, 66, 110), (640, 45, 110), (705, 48, 110), (775, 68, 110))], v.back, (0, 1, 0))
def screen(top, bottom, cut, paint, out):
    """Window at an end: a painted frame with glass in it. cut: glass edge from the frame at the top, bottom and sides, 0..1."""
    (a, b), (c, d) = top, bottom; o = [at(a, b, half(b)), at(a, b, -half(b)), at(c, d, -half(d)), at(c, d, half(d))]; mix = lambda s, t: (o[0]*(1-s)+o[1]*s)*(1-t)+(o[3]*(1-s)+o[2]*s)*t
    q = [mix(cut[2], cut[0]), mix(1-cut[2], cut[0]), mix(1-cut[2], 1-cut[1]), mix(cut[2], 1-cut[1])]
    for i in range(4): skin(m, [o[i], o[(i+1) % 4], q[(i+1) % 4], q[i]], paint, DARK, out)
    skin(g, q, None, None, out)
screen((952, 228), (1135, 442), (.075, .06, .065), v.front, (0, -1, .8)); screen((205, 228), (88, 438), (.09, .06, .10), v.back, (0, 1, .5)); skin(m, [at(88, 438, half(438)), at(88, 438, -half(438)), at(80, 450, -half(450)), at(80, 450, half(450))], v.back, LINING, (0, 1, 0))
# bonnet and roof: arched strips
def strips(rows, paint, inside=None):
    X = [math.copysign(abs(math.sin(math.radians(a)))**.55, a) for a in ANG]
    rows = [q if len(q) > 3 else [at(q[0], q[1]+(q[2]-q[1])*(1-abs(x)**5), half(q[1])*x) for x in X] for q in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(10): skin(m, [a[i], a[i+1], b[i+1], b[i]], paint, inside, (0, 0, 1))
strips([(1135, 442, 438), (1170, 447, 434), (1300, 477, 463), (1385, 506, 489), bend(506, 1440, 1385)], lambda pts, n: [A.uv('hood', 1281-p.x/W*122, 84+(1440-v.px(p))*.49) for p in pts])
strips([(205, 228, 227), (245, 228, 209), (400, 228, 203), (580, 228, 200), (760, 228, 202), (915, 228, 207), (952, 228, 226)], lambda pts, n: [A.uv('roof', 1281-p.x/W*92, 682-(v.px(p)-205)*.276) for p in pts], LINING)
# roof rack, mirrors, plates under the car
k = len(m.f); x = W*.52; m.tube([at(302, 184, x), at(316, 146, x), at(345, 133, x), at(825, 133, x), at(858, 150, x), at(868, 184, x), at(302, 184, x)], .014, 5, RACK, False)
for q in (427, 767):
    def bracket(p,n): return v.side(p) if abs(n.x)>.7 else RACK(p,n)
    m.loft([[at(q+i*w,y,x+.009+j*d) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for y,w,d in ((222,14,.021),(210,14,.021),(174,10,.017),(160,11,.019))],bracket,flat=True)
    m.tube([at(q,178,0),at(q,178,x)],.013,5,RACK,False)
    m.tube([at(q,175,x),at(q,133,x)],.012,6,RACK,False)
x = half(420)
m.box((x-.03,v.y(1062),v.z(446)),(x+.02,v.y(1040),v.z(430)),DARK,.009)
def housing(q,n): return [A.uv('front',510+(p.x-x-.09)/.075*18,499-(p.z-v.z(415))/.078*23) for p in q]
mirror_shell(m,v,x,1042,415,housing,finish(A,'front',366,382,417,443),finish(A,'side',1022,393,1059,437))
m.mirror(k)
q = W-.27; m.box((-q, v.y(1385), v.z(800)), (q, v.y(1125), v.z(520)), DARK); m.box((-q, v.y(450), v.z(800)), (q, v.y(118), v.z(610)), DARK); m.box((-W*.95, v.y(1131), v.z(799)), (W*.95, v.y(444), v.z(785)), TRIM)
# inside
hip = at(777, 641, -.36); m.loft([[V((s*W*.9, y, z)) for y, z in ((v.y(1130), v.z(450)), (v.y(1010), v.z(462)), (v.y(990), v.z(490)), (v.y(1020), v.z(560)), (v.y(1130), v.z(600)))] for s in (-1, 1)], TRIM)
for s in (1, -1): seat(m, A, (s*.36, hip.y, hip.z), .25, 'seat', 104, 394, (586, 826), (822, 938), head=(488, 582)); m.box((s*.36-.2, hip.y-.28, v.z(790)), (s*.36+.2, hip.y+.14, hip.z-.14), TRIM)
seat(m, A, (0, v.y(470), hip.z), .62, 'seat', 104, 394, (586, 826), (822, 938), .50); m.box((-.55, v.y(470)-.26, v.z(790)), (.55, v.y(470)+.14, hip.z-.14), TRIM)
m.build('Body', M, root); body = m.tris; g.build('Glass', GLASS, root)
c = hip+WHEEL_FROM_SEAT; tw = pivot('Wheel_Turn', c, root); s = steering_wheel(A, c, 'bar', 766, 230, 194); s.build('SteeringWheel', M, tw, c); touch(root, hip, hip+V((.13, -.52, FLOOR_FROM_SEAT)), tw, c+V((WHEEL_RADIUS, 0, 0)))
w = sockets(root, hip, at(1260, 775), at(300, 775), lambda c: (road_wheel(A, c, 130*v.s, .085, .66, ('wheel', 254, 229, 186), ('tyre', 103, 20, 796, 856)), M), at(45, 690), W-.10); print('parts', body, s.tris, w); save('Hatchback', 'hatchback')
