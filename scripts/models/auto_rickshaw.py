"""The yellow and green auto-rickshaw. blender -b --factory-startup --python-exit-code 1 -P scripts/models/auto_rickshaw.py
Numbers are pixels in concept/vehicles/auto_side.webp unless a comment says otherwise."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import *
from car import finish
start(); S = .00222; X0, FLOOR = 780, 952; W = .66; XS = .00325; K = 867/668   # the end views are smaller, and a little too narrow for two passengers. The scale leaves room for the bear's head
F = 'vehicles/auto_side.webp'; E = 'vehicles/auto_ends.webp'; P = 'vehicles/auto_parts.webp'
# The front photograph includes a complete lamp. The mesh supplies that lamp;
# replace the painted disc with the piece of flower band next to it.
ends = picture(E)
for y in range(500, 605):
    for x in range(253, 372):
        if ((x-312)/55)**2 + ((y-550)/53)**2 < 1:
            ends[y, x] = ends[y, x-118]   # the band beside the lamp: blending across it drew a stripe
crop = ends[198:872, 100:518]; real = painted(crop, studio(ends))
A = Atlas(dict(side=(F, 64, 82, 1454, 956, 1), front=(spread(crop, 48, real), 100, 198, 518, 872, .85), back=(E, 596, 196, 1022, 846, .85), top=(E, 1106, 36, 1446, 878, .5), wheel=(P, 72, 60, 438, 434, .6), bar=(P, 538, 68, 990, 448, .55), bench=(P, 56, 562, 456, 964, .55), lens=(P, 556, 650, 762, 868, .5)), masks={'front': object_mask(crop, studio(ends)) | real})
M = material('AutoRickshaw', A); GLASS = bpy.data.materials.new('Glass')
Y = lambda px: -(px-X0)*S
Z = lambda py: (FLOOR-py)*S
at = lambda px, py, x=0: V((x, Y(px), Z(py)))
PX, PY = lambda p: X0-p.y/S, lambda p: FLOOR-p.z/S
side = lambda pts, n=None: [A.uv('side', PX(p), PY(p)) for p in pts]
front = lambda pts, n=None: [A.uv('front', 312+p.x/XS, 868-(FLOOR-PY(p))/K) for p in pts]
back = lambda pts, n=None: [A.uv('back', 809-p.x/XS, 868-(FLOOR-PY(p))/K) for p in pts]
top = lambda pts, n=None: [A.uv('top', 1277-p.x/W*158, 240+(1188-PX(p))*.56) for p in pts]
GREEN = finish(A,'back',695,598,926,701)
YELLOW = finish(A,'front',163,471,460,497)
STEEL = finish(A,'bar',733,100,796,130)
DARK = finish(A,'side',572,716,736,764)
CANVAS = finish(A,'side',129,254,263,454)
LEATHER = finish(A,'bench',90,772,424,813)
def faced(pts, n): return front(pts) if n.y < -.6 else back(pts) if n.y > .6 else top(pts) if n.z > .7 else side(pts)
def disc(crop, cx, cy, r, c, size, axis=0): return lambda pts, n=None: [A.uv(crop, cx+(p[1-axis]-c[1-axis])*(-1 if axis == 0 else 1)/size*r, cy-(p.z-c.z)/size*r) for p in pts]
flip = lambda ring: ring[::-1]

root = pivot('AutoRickshaw', (0, 0, 0)); m = Mesh(faced)
# roof: arches along the vehicle, canvas outside and its dark lining inside
def arch(px, t, b, w): return [V((x*w, Y(px), Z(b)+(Z(t)-Z(b))*h)) for x, h in ((-1, 0), (-.985, .30), (-.90, .66), (-.70, .90), (-.36, .985), (0, 1), (.36, .985), (.70, .90), (.90, .66), (.985, .30), (1, 0))]
roof = [arch(*q) for q in ((1188, 131, 172, W*.95), (1150, 106, 200, W*.985), (1085, 94, 204, W), (780, 86, 196, W), (380, 92, 192, W), (240, 101, 222, W), (175, 124, 236, W), (132, 168, 238, W), (110, 212, 239, W))]
canvas = lambda pts, n: side(pts) if abs(n.x) > .75 else back(pts) if n.y > .8 else top(pts)
for a, b in zip(roof, roof[1:]):
    for i in range(10): q = [a[i], b[i], b[i+1], a[i+1]]; m.face(q[::-1], canvas); m.face([p-V((0, 0, .012)) for p in q], CANVAS)
m.face(roof[-1], back)
# sides, posts and floor
k = len(m.f); t = .035; w = W-t/2-.004
rear = [(112, 214), (300, 214), (298, 300), (298, 490), (325, 525), (347, 640), (385, 690), (405, 730), (400, 800), (385, 800), (355, 740), (305, 700), (257, 688), (205, 700), (160, 740), (130, 790), (68, 780), (68, 493)]
m.plate([(Y(a), Z(b), w) for a, b in rear], t, side)
m.plate([(Y(a), Z(b), w) for a, b in ((400, 728), (425, 775), (765, 775), (830, 792), (1085, 790), (1108, 822), (400, 822))], t, side)   # sill
m.plate([(Y(a), Z(b), w) for a, b in ((764, 190), (786, 190), (786, 775), (764, 775))], t, side)   # middle post stops at the sill
m.plate([(Y(a), Z(b), w) for a, b in ((690, 192), (766, 192), (766, 292), (748, 250), (715, 222))], .02, side); m.plate([(Y(a), Z(b), w) for a, b in ((784, 192), (852, 192), (830, 222), (800, 248), (784, 285))], .02, side)
m.plate([(Y(a), Z(b), w) for a, b in ((298, 200), (440, 200), (400, 214), (355, 225), (320, 255), (298, 300))], .02, side)
m.mirror(k)
# Diamond mat from the passenger step. Reverse alternate strips to join the tread.
def deck(x0,x1,w,bottom,rows):
    def paint(q,n): return GREEN(q,n) if abs(n.x)>.5 else DARK(q,n)
    a,b = Y(x1),Y(x0)
    for i in range(4):
        l,r = w*(i/2-1),w*((i+1)/2-1)
        for j in range(rows):
            u,v = a+(b-a)*j/rows,a+(b-a)*(j+1)/rows
            corners = [(0,0),(1,0),(1,1),(0,1)]
            uv = [A.uv('side',573+158*(k^(i%2)),727+30*(h^(j%2))) for k,h in corners]
            m.face([V(((l,r)[k],(u,v)[h],Z(742))) for k,h in corners],lambda p,n:uv,True)
    outline = [(-w,a),(w,a),(w,b),(-w,b)]
    m.face([(x,y,Z(bottom)) for x,y in outline[::-1]],DARK,True)
    for i in range(4):
        m.face([(*outline[k],Z(z)) for k,z in ((i-1,bottom),(i,bottom),(i,742),(i-1,742))],paint,True)
deck(402,1078,W-.04,822,16)
# back wall with an open window
def wall(x0, x1, r0, r1): q = [V((x, Y(68+(493-r)/257*40 if r < 493 else 68), Z(r))) for x, r in ((x0, r0), (x0, r1), (x1, r1), (x1, r0))]; m.face(q[::-1], back, True); m.face([p-V((0, .03, 0)) for p in q], CANVAS if r0 < 493 else GREEN, True)
E = W-t-.004   # up to the side plates, not through them: two faces in one place flicker
wall(-E, E, 493, 795); wall(-E, -W*.72, 236, 493); wall(W*.72, E, 236, 493); wall(-W*.72, W*.72, 236, 262)
# nose: bent sheet, rows from the top down, open where the windscreen is
A_ = (-90, -74, -58, -40, -20, 0, 20, 40, 58, 74, 90)
def bend(r, f, s, w): return [V((w*math.copysign(abs(math.sin(math.radians(a)))**.62, a), Y(s+(f-s)*max(0, math.cos(math.radians(a)))**.62), Z(r))) for a in A_]
nose = [bend(*q) for q in ((132, 1186, 1140, .62), (172, 1204, 1150, .64), (432, 1290, 1168, .66), (468, 1306, 1172, .66), (560, 1309, 1166, .66), (650, 1296, 1155, .66), (735, 1258, 1130, .66), (800, 1212, 1095, .64), (826, 1180, 1085, .58))]
for j, (a, b) in enumerate(zip(nose, nose[1:])):
    for i in range(10):
        if j == 1 and 1 <= i <= 8: continue
        q = [a[i], a[i+1], b[i+1], b[i]]; m.face(flip(q), lambda p, n: front(p) if abs(n.x) < .8 else side(p)); m.face([p+V((0, .015, 0)) for p in q], GREEN if j > 2 else YELLOW)
DOOR = (1086, 1100, 1150, 1156, 1130, 1116, 1102, 1084, 1078)   # front edge of the doorway at the height of each nose row
for s_ in (0, 10):
    x = -1 if s_ == 0 else 1; e = [n[s_] for n in nose]; d = [V((p.x, Y(px), p.z)) for p, px in zip(e, DOOR)]; IN = V((-x*.03, 0, 0))
    for j in range(8):
        q = [e[j], e[j+1], d[j+1], d[j]]; q = q if x > 0 else q[::-1]; m.face(q, side); m.face([p+IN for p in q[::-1]], YELLOW if j < 3 else GREEN); r_ = [d[j], d[j+1], d[j+1]+IN, d[j]+IN]; m.face(r_ if x > 0 else r_[::-1], YELLOW if j < 3 else GREEN)
deck(1078,1130,W*.8,815,1)
g = Mesh(lambda pts, n: [(0, 0)]*len(pts))
for i in range(1, 9): g.face([nose[1][i], nose[2][i], nose[2][i+1], nose[1][i+1]])
# seats
def bench(px0,py0,px1,py1,w):
    # Keep the stitched back continuous across all three rings of the cushion.
    def paint(q,n):
        if abs(n.x) > .6:
            if py1>900: return side(q)
            if py0==742 and w>.5: return side(q)
            return LEATHER(q,n)
        if abs(n.z)>.6:
            if py1>900: return GREEN(q,n)
            if py0!=742: return LEATHER(q,n)
            return finish(A,'side',407,530,524,559)(q,n)
        top,bottom = ((622,765) if py1>900 else
                      (523,622) if py0==742 and w>.5 else (582,634) if py0==742 else
                      (380,540) if w>.5 else (500,616))
        left,right = (px0,px1) if w>.5 else (181,331)
        start = 769 if py0==742 else py0
        return [A.uv('bench',left+(p.x/w+1)*.5*(right-left),start+(PY(p)-top)/(bottom-top)*(py1-start)) for p in q]
    return paint
def cushion(x0,x1,r0,r1,w,paint):
    # Rounded corners at the welt. The seat's height and fore-aft limits stay fixed.
    shape = ((x0,-.90),(x0+14,-1),(x1-14,-1),(x1,-.90),(x1,.90),(x1-14,1),(x0+14,1),(x0,.90))
    m.loft([[at(a,r,s*w*i) for a,s in shape] for r,i in ((r1,1),((r0+r1)/2,1.02),(r0+14,1),(r0,.95))],paint)
B = W-.06; cushion(345, 557, 523, 622, B, bench(62, 742, 450, 832, B)); m.box((-B+.02, Y(553), Z(765)), (B-.02, Y(360), Z(622)), bench(72, 838, 438, 950, B))
m.loft([[V((s*B*i, Y(a+d), Z(r))) for a, s in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))] for r, a0, a1, i, d in ((540, 330, 398, 1, 0), (420, 306, 392, 1, 0), (380, 300, 372, .95, 0))], bench(78, 570, 434, 738, B))
D = .23; cushion(787, 973, 582, 634, D, bench(62, 742, 450, 832, D)); m.box((-D+.03, Y(905), Z(775)), (D-.03, Y(792), Z(634)), lambda q,n: side(q) if abs(n.x)>.7 else GREEN(q,n), .012); m.loft([[V((s*D*i, Y(a), Z(r))) for a, s in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))] for r, a0, a1, i in ((616, 770, 788, 1), (521, 742, 774, 1), (500, 740, 764, .9))], bench(78, 570, 434, 738, D))
# rear mudguards, axle, lamp
def fender(c, r, a0, a1, half, inner, n=9, shell=None):
    c = V(c); s = 1 if c.x >= 0 else -1; arc = [(half, -inner), (half*.92, -.008), (half*.4, .006), (-half*.4, .006), (-half*.92, -.008), (-half, -inner)]; rings = []
    for i in range(n+1): a = math.radians(a0+(a1-a0)*i/n); d = V((0, -math.sin(a), math.cos(a))); rings.append([c+d*(r+q)+V((x, 0, 0)) for x, q in arc])
    for i in range(n):
        for j in range(5): q = [rings[i][j+1], rings[i+1][j+1], rings[i+1][j], rings[i][j]]; yield q, j
for s in (1, -1):
    for q, j in fender(at(257, 826, s*(W+.015)), 172*S, -82, 74, .055, .05): m.face(q, lambda p, n: side(p) if abs(n.x) > .6 else [A.uv('back', 760+math.degrees(math.atan2(v.y-Y(257), v.z-Z(826)))*.8, 598+(v.x-s*W)*250) for v in p])
m.tube([at(257, 826, -W+.12), at(257, 826, W-.12)], .035, 6, STEEL); m.box((-.13, Y(330), Z(850)), (.13, Y(180), Z(790)), STEEL)
m.lathe(at(1290, 520), (0, -1, 0), [(0, .07), (.03, .088), (.075, .094)], 16, lambda q,n: STEEL(q,n) if abs(n.y)>.9 else side(q), True); c = at(1334, 520); m.lathe(c, (0, -1, 0), [(-.012, .094), (.012, .092), (.026, .05), (.030, .001)], 16, disc('lens', 659, 759, 98, c, .094, 1))
m.build('Body', M, root); body = m.tris; g.build('Glass', GLASS, root)

hub = at(1330, 830); steer = pivot('Steering', hub, root); m = Mesh(side)
m.edge = 0
for q, j in fender(hub, 178*S, -10, 46, .155, .045, 10): m.face(q, lambda p, n: side(p) if abs(n.x) > .6 else [A.uv('back', 800+math.degrees(math.atan2(v.y-hub.y, v.z-hub.z))*1.1, 598+v.x*130) for v in p]); m.face([v-(v-hub).normalized()*.006 for v in q[::-1]], DARK)
m.edge = Mesh.edge
k = len(m.f); m.tube([at(1296, 660, .085), at(1300, 760, .085), at(1330, 830, .085)], [.030, .032, .020], 7); m.mirror(k); m.tube([hub+V((-.10, 0, 0)), hub+V((.10, 0, 0))], .018, 6, STEEL); m.build('Fork', M, steer); fork = m.tris
col = at(1130, 440); hb = pivot('Handlebar', col, root); m = Mesh(None); gx = .345   # turns about its own column
bar = lambda pts, n=None: [A.uv('bar', 764-p.x/gx*218, 101-(p.z-Z(428))/gx*218) for p in pts]; k = len(m.f)
m.tube([at(1128, 440, 0), at(1118, 432, .10), at(1085, 428, .16)], .016, 6, bar, False); m.tube([at(1090, 428, .15), at(1082, 428, .195), at(1081, 428, .197), at(1052, 428, gx)], [.026, .026, .020, .021], 8, bar); m.tube([at(1105, 436, .15), at(1080, 448, .30)], .006, 4, bar); m.mirror(k)
m.box((-.055, Y(1155), Z(462)), (.055, Y(1112), Z(425)), STEEL, .012); m.tube([at(1134, 455), at(1072, 745)], .030, 7, lambda pts, n=None: [A.uv('bar', 766+(p.x)/.03*18, 150+(PY(p)-455)*.95) for p in pts]); m.build('Bar', M, hb)

def wheel(c, name, socket):
    c = V(c); r = 121*S; m = Mesh(None); w = disc('wheel', 256, 247, 178, c, r); h = .062
    def tread(pts, n): a = [math.atan2(p.y-c.y, p.z-c.z) for p in pts]; b = min(a); a = [q-2*math.pi if q-b > math.pi else q for q in a]; b = min(a); return [A.uv('front', 312+(p.x-c.x)/h*20, 745+(q-b)*r/XS) for p, q in zip(pts, a)]
    sect = [(-.045, r*.62), (-h, r*.82), (-.050, r*.965), (0, r), (.050, r*.965), (h, r*.82), (.045, r*.62)]
    for i, q in enumerate(zip(sect, sect[1:])): m.lathe(c, (1, 0, 0), q, 24, tread if i in (2, 3) else w)
    for s in (1, -1): m.lathe(c, (s, 0, 0), [(.045, r*.62), (.022, r*.52), (.026, r*.24), (.050, r*.17), (.054, .001)], 16, w)
    m.build('Wheel_'+name, M, pivot('Spin_'+name, c, socket), c); return m.tris
sf = pivot('Socket_Wheel_F', hub, steer); w = wheel(hub, 'F', sf)
for s, n in ((1, 'RL'), (-1, 'RR')): c = at(257, 826, s*(W-.075)); w += wheel(c, n, pivot('Socket_Wheel_'+n, c, root))
seat = at(872, 580); pivot('Socket_Seat_Driver', seat, root); pivot('Socket_Seat_Passenger', at(455, 523), root); pivot('Socket_Rear', at(66, 640), root)
touch(root, seat, V((.20, seat.y-.50, Z(742))), hb, at(1066, 428, .27)); print('PARTS', body, fork, w); save('AutoRickshaw', 'auto_rickshaw')
