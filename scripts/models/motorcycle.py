"""The maroon motorcycle. blender -b --factory-startup --python-exit-code 1 -P scripts/models/motorcycle.py
Numbers are pixels in concept/vehicles/motorcycle_side.webp unless a comment says otherwise."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import *
start(); S = .00162; X0, FLOOR = 781, 865; REAR, FRONT = (337, 672), (1227, 672); R = 192
F = 'vehicles/motorcycle_side.webp'; E = 'vehicles/motorcycle_ends.webp'; P = 'vehicles/motorcycle_parts.webp'
A = Atlas(dict(side=(F, 100, 118, 1422, 868, 1), top=(E, 258, 660, 1274, 930, .62), front=(E, 340, 8, 676, 586, .55), back=(E, 860, 8, 1192, 586, .8), wheel=(P, 56, 32, 440, 428, .8), bar=(P, 492, 108, 998, 330, .75), lens=(P, 524, 600, 752, 836, .55), red=(P, 808, 652, 950, 786, .4)))
M = material('Motorcycle', A)
Y = lambda px: -(px-X0)*S
Z = lambda py: (FLOOR-py)*S
at = lambda px, py, x=0: V((x, Y(px), Z(py)))
T = 1313/1009; ST = S*T; SE = S*740/571   # top view and end views are painted smaller than the side view
side = lambda pts, n=None: [A.uv('side', X0-p.y/S, FLOOR-p.z/S) for p in pts]
top = lambda pts, n=None: [A.uv('top', 1271-(1420-(X0-p.y/S))/T, 789+p.x*-1/ST) for p in pts]
front = lambda pts, n=None: [A.uv('front', 509-p.x*-1/SE, 583-p.z/SE) for p in pts]
back = lambda pts, n=None: [A.uv('back', 1024-p.x/SE, 583-p.z/SE) for p in pts]
dot = lambda crop, px, py: lambda pts, n=None: [A.uv(crop, px, py)]*len(pts)   # one plain colour
BLACK, STEEL = dot('side', 560, 658), dot('side', 1150, 520)
def engine(pts, n): return [A.uv('side', 855+p.x/.14*60, FLOOR-p.z/S) for p in pts] if abs(n.y) > .7 else side(pts)   # the ends show the same fins as the sides
def body(pts, n): return top(pts) if n.z > .72 else side(pts)
def ring(px, t, b, w, k=2.6, n=12):
    """Rounded cross-section at one place along the bike, from row t down to row b, w metres to each side."""
    zt, zb = Z(t), Z(b); c, h = (zt+zb)/2, (zt-zb)/2; o = []
    for i in range(n): a = 2*math.pi*(i+.5)/n; s, q = math.sin(a), math.cos(a); o.append(V((-w*math.copysign(abs(s)**(2/k), s), Y(px), c+h*math.copysign(abs(q)**(2/k), q))))
    return o
def disc(crop, cx, cy, r, c, size, axis=0):
    """Paint for a round part seen along x (axis 0) or y (axis 1): picture circle cx, cy, r onto a part of this size."""
    return lambda pts, n=None: [A.uv(crop, cx+(p[1-axis]-c[1-axis])*(-1 if axis == 0 else 1)/size*r, cy-(p.z-c.z)/size*r) for p in pts]

def wheel(c, name, socket):
    c = V(c); r = R*S; m = Mesh(None); wide = .046; w = disc('wheel', 248, 231, 188, c, r)
    def tread(pts, n):   # a strip of the tyre seen from the front, repeated around
        a = [math.atan2(p.y-c.y, p.z-c.z) for p in pts]; b = min(a); a = [q-2*math.pi if q-b > math.pi else q for q in a]; b = min(a); return [A.uv('front', 510+p.x/wide*21, 420+(q-b)*r/SE) for p, q in zip(pts, a)]
    sect = [(-.030, r*.80), (-wide, r*.88), (-.034, r*.975), (0, r), (.034, r*.975), (wide, r*.88), (.030, r*.80)]
    for i, (p, q) in enumerate(zip(sect, sect[1:])): m.lathe(c, (1, 0, 0), [p, q], 26, tread if i in (2, 3) else w)
    m.lathe(c, (1, 0, 0), [(.030, r*.80), (.020, r*.735), (-.020, r*.735), (-.030, r*.80)], 26, w)
    m.lathe(c, (1, 0, 0), [(-.052, .012), (-.048, r*.30), (.048, r*.30), (.052, .012)], 14, w)
    for i in range(18):   # spokes: thin blades seen from both sides
        a = 2*math.pi*i/18; b = a+(.34 if i % 2 else -.34); x = .026 if i % 4 < 2 else -.026; p = c+V((x, math.sin(b)*r*.28, math.cos(b)*r*.28)); q = c+V((x*.3, math.sin(a)*r*.76, math.cos(a)*r*.76)); t = (q-p).cross(V((1, 0, 0))).normalized()*.0028
        steel = lambda pts, n: [A.uv('wheel', 122+i_*2, 200) for i_ in range(len(pts))]
        o = (p-q).cross(t).normalized()*.0005; m.face([e+o for e in (p-t, p+t, q+t, q-t)], steel, True); m.face([e-o for e in (q-t, q+t, p+t, p-t)], steel, True)   # apart, or welding drops one side
    s = pivot('Spin_'+name, c, socket); m.build('Wheel_'+name, M, s, c); return m.tris
def fender(c, r, a0, a1, half, inner, crop, shell, m):
    """Mudguard: a curved strip around the wheel. Angles in degrees, 0 is up, forward is positive."""
    c = V(c); m.edge = 0; n = 12; arc = [(half, -inner), (half*.92, -.006), (half*.5, .004), (-half*.5, .004), (-half*.92, -.006), (-half, -inner)]; rings = []
    for i in range(n+1): a = math.radians(a0+(a1-a0)*i/n); d = V((0, -math.sin(a), math.cos(a))); rings.append([c+d*(r+q)+V((x, 0, 0)) for x, q in arc])
    cx, y0, y1, hw = shell
    for i in range(n):
        u = lambda pts, _: [A.uv(crop, cx+p.x/half*hw, y0+(y1-y0)*((math.degrees(math.atan2(-(p.y-c.y), p.z-c.z))-a0)/(a1-a0)*2 % 1.0001)) for p in pts]
        for j in range(5):
            q = [rings[i][j], rings[i+1][j], rings[i+1][j+1], rings[i][j+1]]; f = u if 0 < j < 4 else side
            m.face(q[::-1], f); m.face([p-(p-c).normalized()*.004 for p in q], lambda pts, _: [A.uv('side', 700, 560)]*len(pts))
    m.edge = Mesh.edge   # the stripes run along the guard, so nothing is folded here

root = pivot('Motorcycle', (0, 0, 0)); rear, fr = at(*REAR), at(*FRONT); head = at(1032, 330)
m = Mesh(body)
m.loft([ring(px, t, b, w) for px, t, b, w in [(694, 412, 446, .070), (716, 380, 449, .105), (760, 347, 451, .132), (820, 325, 452, .148), (880, 316, 453, .152), (935, 318, 452, .142), (975, 332, 446, .118), (1002, 360, 432, .080), (1014, 384, 412, .035)]])   # tank
m.lathe(at(895, 313), (0, 0, 1), [(-.01, .046), (.018, .046), (.022, .012)], 12, lambda pts, n: top(pts) if n.z > .5 else side(pts))
m.loft([ring(px, t, b, w, 3.2) for px, t, b, w in [(242, 362, 415, .085), (258, 341, 434, .118), (310, 343, 441, .132), (400, 352, 443, .137), (440, 351, 446, .138), (474, 358, 456, .138), (505, 372, 464, .138), (560, 381, 467, .134), (620, 378, 463, .122), (672, 368, 452, .098), (708, 368, 432, .062)]])   # seat
m.loft([ring(px, t, b, w, 6, 8) for px, t, b, w in [(440, 440, 500, .06), (560, 455, 640, .07), (690, 448, 700, .07)]], side)   # dark middle
m.plate([(Y(x), Z(y), .098) for x, y in ((489, 508), (504, 484), (655, 471), (674, 490), (640, 625), (617, 637), (590, 630))], .03, side); 
k = len(m.f)-9; m.mirror(k)   # side covers
m.loft([[at(x, y, s*w) for x, s in ((688, -1), (912, -1), (912, 1), (688, 1))] for y, w in ((722, .10), (690, .135), (625, .14), (598, .10))], engine, flat=True)   # crankcase
m.loft([[at(x, y, s*w) for x, s in ((a, -1), (b, -1), (b, 1), (a, 1))] for y, w, a, b in ((600, .085, 800, 905), (585, .1, 794, 918), (490, .1, 792, 918), (478, .085, 796, 912), (452, .07, 802, 908))], engine, flat=True)   # cylinder
m.lathe(at(812, 657, -.135), (-1, 0, 0), [(0, .10), (.022, .092), (.03, .06), (.03, .001)], 14, side); m.lathe(at(812, 657, .135), (1, 0, 0), [(0, .10), (.022, .092), (.03, .06), (.03, .001)], 14, side)
m.box((-.045, Y(790), Z(548)), (.045, Y(698), Z(462)), side)
k = len(m.f)
m.tube([at(640, 655, .085), at(490, 662, .092), at(345, 665, .098)], .017, 5, BLACK)   # swing arm
m.tube([at(480, 470, .075), at(500, 540, .078), at(622, 702, .075)], .012, 5, BLACK)   # frame
m.tube([at(433, 460, .125), at(420, 500, .125), at(419, 501, .125), at(372, 640, .118)], [.014, .036, .030, .022], 8, side)   # shock
m.tube([at(772, 700, .13), at(772, 700, .165)], .010, 6, side); m.lathe(at(772, 700, .165), (1, 0, 0), [(0, .010), (.004, .022), (.128, .022), (.133, .010)], 8, lambda pts, n: [A.uv('back', 1118+(p.x-.165)/.128*30, 429-(p.z-Z(700))/.022*7) for p in pts])   # foot peg
m.tube([at(300, 438, .112), at(246, 432, .112), at(217, 385, .108), at(214, 345, .092), at(231, 323, .055), at(236, 319, 0)], .0115, 6, side, False)   # grab rail
m.tube([at(1022, 350, .03), at(965, 560, .05), at(918, 708, .055), at(690, 722, .06)], .015, 5, BLACK)
m.mirror(k)
m.tube([at(905, 520, -.055), at(945, 522, -.085), at(974, 556, -.10), at(972, 610, -.115), at(945, 690, -.13), at(905, 732, -.145), at(840, 742, -.155), at(720, 742, -.165)], .025, 8, side, False)   # exhaust pipe
m.tube([at(728, 741, -.165), at(577, 727, -.175), at(565, 722, -.176), at(290, 716, -.185), at(268, 714, -.186), at(262, 713, -.186), at(240, 712, -.187)], [.026, .040, .052, .052, .036, .018, .018], 10, side)
fender(rear, (R+34)*S, -99, 27, .088, .030, 'back', (1024, 352, 392, 50), m)
m.tube([at(178, 494), at(118, 490)], [.032, .034], 8, side); c = at(118, 490); m.lathe(c, (0, 1, 0), [(0, .046), (.014, .044), (.020, .02), (.021, .001)], 12, disc('red', 880, 718, 62, c, .046, 1))   # tail light
m.build('Body', M, root)
body_tris = m.tris

steer = pivot('Steering', head, root); m = Mesh(side); k = len(m.f)
m.tube([at(1042, 296, .080), at(1138, 495, .080), at(1139, 497, .080), at(1226, 664, .080)], [.021, .021, .027, .024], 8)   # fork
m.tube([at(1050, 668, .070), at(1210, 667, .078)], .006, 4); m.tube([at(1292, 485, .062), at(1232, 655, .072)], .006, 4)
c = at(1092, 381, .10); m.tube([at(1072, 385, .07), c+V((.045, 0, 0))], .008, 5); c = c+V((.05, 0, 0))
m.lathe(c+V((0, .03, 0)), (0, -1, 0), [(0, .008), (.012, .028), (.05, .031), (.06, .02), (.062, .001)], 10, disc('front', 584, 211, 16, c, .031, 1))   # indicator
m.mirror(k)
for y in (305, 420): m.box((-.10, Y(1062+(y-305)*.48), Z(y+12)), (.10, Y(1030+(y-305)*.48), Z(y-12)), BLACK)
fender(fr, (R+36)*S, -100, 42, .058, .034, 'back', (1024, 352, 392, 50), m)
c = at(1122, 323); lens = disc('lens', 638, 718, 110, c, .100, 1); m.lathe(at(1072, 323), (0, -1, 0), [(0, .03), (.02, .072), (.065, .096), (.10, .100)], 16, side)   # headlight
m.lathe(at(1134, 323), (0, -1, 0), [(0, .100), (.035, .102), (.042, .092), (.058, .05), (.062, .001)], 16, lens)
bar = lambda pts, n=None: [A.uv('bar', 745-p.x/.335*250, 265-(p.z-gz)/.335*250) for p in pts]; gz = Z(250)
k = len(m.f); m.tube([at(1006, 283, .0), at(1006, 283, .045), at(990, 262, .10), at(958, 251, .16), at(946, 250, .20)], .012, 6, bar, False)
m.tube([at(948, 250, .19), at(944, 250, .205), at(943, 250, .206), at(888, 252, .335)], [.022, .022, .018, .019], 8, bar)
m.tube([at(962, 262, .20), at(935, 262, .30), at(925, 270, .325)], .005, 4, bar)
c = at(925, 162, .262); m.tube([at(968, 242, .175), at(970, 196, .185), at(938, 166, .245)], .0055, 5, STEEL); m.lathe(c+V((0, -.012, 0)), (0, 1, 0), [(0, .008), (.004, .040), (.014, .052), (.016, .046), (.0161, .001)], 14, disc('bar', 555, 155, 38, c, .052, 1))
m.mirror(k); m.lathe(at(1050, 280), (0, .45, .9), [(-.02, .028), (.012, .032), (.015, .001)], 10, BLACK)   # speedometer
m.build('Fork', M, steer); fork = m.tris
sf = pivot('Socket_Wheel_F', fr, steer); sr = pivot('Socket_Wheel_R', rear, root); w = wheel(fr, 'F', sf)+wheel(rear, 'R', sr)
pivot('Socket_Seat_Driver', at(575, 377), root); pivot('Socket_Seat_Passenger', at(370, 347), root); pivot('Socket_Rear', at(150, 440), root)
touch(root, at(575, 377), at(772, 700, .235)+V((0, 0, .022)), steer, at(916, 251, .27)); print('PARTS', body_tris, fork, w)
save('Motorcycle', 'motorcycle')
