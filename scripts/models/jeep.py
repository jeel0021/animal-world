"""The green open jeep. blender -b --factory-startup --python-exit-code 1 -P scripts/models/jeep.py
Numbers are pixels in concept/vehicles/jeep_side.webp unless a comment says otherwise. Right-hand drive."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from car import *
start(); F = 'vehicles/jeep_side.webp'; E = 'vehicles/jeep_ends.webp'; P = 'vehicles/jeep_parts.webp'; XS = .00346; TUB = .70
A = Atlas(dict(side=(F, 122, 170, 1496, 732, 1), front=(E, 54, 298, 492, 760, .85), back=(E, 562, 410, 1008, 752, .7), hood=(E, 1168, 110, 1392, 296, .7), floor=(E, 1146, 628, 1416, 688, .7), tyre=(E, 62, 700, 116, 822, .9), wheel=(P, 60, 38, 444, 438, .5), bar=(P, 578, 46, 952, 430, .3), seat=(P, 100, 552, 418, 954, .4), lens=(P, 544, 632, 760, 856, .3)), keep=('hood', 'floor', 'tyre'))
M = material('Jeep', A, metal=.45); GLASS = bpy.data.materials.new('Glass'); v = View(A, .0025, 780, 853, XS, 1.258, 274, 785, 842); at = v.at
GREEN = finish(A,'side',769,509,940,629)
DARK = finish(A,'floor',1149,630,1413,686)
IRON = finish(A,'back',635,714,742,734)
RIM = finish(A,'side',211,333,374,347)
rear_rail = finish(A,'back',635,419,927,430)
def bumper(q,n):
    if n.y < -.8: return v.front(q)
    if abs(n.x) > .8: return v.side(q)
    return finish(A,'front',110,670,438,703)(q,n)
def rear_pad(q,n):
    if n.y > .8: return v.back(q)
    if abs(n.x) > .8: return v.side(q)
    return finish(A,'back',894,664,971,694)(q,n)
root = pivot('Jeep', (0, 0, 0)); m = Mesh(None); g = Mesh(lambda p, n: [(0, 0)]*len(p)); UP, OUT = (0, 0, 1), (1, 0, 0)
def panel(pts, x, paint=v.side, inside=GREEN): skin(m, [at(a, b, x) for a, b in pts], paint, inside, OUT)
def band(line, x0, x1, paint, inside=DARK):   # a strip bent along the side view, from x0 out to x1
    c = V((0, sum(v.y(a) for a, _ in line)/len(line), v.z(720)))
    for a, b in zip(line, line[1:]): q = [at(*a, x0), at(*b, x0), at(*b, x1), at(*a, x1)]; skin(m, q, paint, inside, (q[0]+q[1])/2-c-V((x0, 0, 0)))
def flare(outer, inner, x0, x1):   # mudguard: top strip, then the rolled edge seen from the side
    band(outer, x0, x1, finish(A,'hood',1178,147,1275,255))
    for i in range(len(outer)-1): skin(m, [at(*outer[i], x1), at(*outer[i+1], x1), at(*inner[i+1], x1-.012), at(*inner[i], x1-.012)], v.side, DARK, OUT)
# tub: sides with the rear wheel cut out, floor, tail
k = len(m.f); ARCH = [(560, 702), (535, 668), (512, 622), (480, 572), (436, 536), (370, 522), (300, 536), (258, 572), (226, 622), (212, 656)]
panel([(148, 455), (985, 455), (985, 398), (985, 600), (1072, 600), (1050, 660), (1022, 702)]+ARCH+[(148, 656)], TUB)
RO = [(190, 655), (208, 602), (244, 546), (292, 506), (352, 490), (412, 494), (462, 520), (500, 560), (528, 612), (548, 660), (576, 682)]; RI = [(212, 656), (232, 610), (266, 560), (306, 528), (358, 514), (404, 518), (442, 540), (476, 578), (504, 628), (526, 676), (566, 702)]
flare(RO, RI, TUB-.01, TUB+.07); band(ARCH, TUB-.27, TUB+.045, GREEN, DARK); panel(ARCH, TUB-.27, DARK, GREEN)
FO = [(1026, 682), (1052, 650), (1076, 598), (1104, 542), (1146, 506), (1200, 495), (1310, 495), (1362, 510), (1396, 548), (1420, 604)]; FI = [(1034, 702), (1078, 668), (1100, 616), (1128, 566), (1164, 534), (1210, 522), (1300, 522), (1346, 536), (1372, 566), (1400, 604)]
flare(FO, FI, .44, TUB+.07); skin(m, [at(1420, 604, .44), at(1420, 604, .77), at(1400, 604, .76), at(1400, 604, .44)], DARK, None, (0, 0, -1))
panel([(576, 682), (1026, 682), (1034, 702), (566, 702)], TUB+.03, v.side, DARK); band([(576, 682), (1026, 682)], TUB-.01, TUB+.03, GREEN)   # step
m.box((TUB-.03, v.y(985), v.z(458)), (TUB+.012, v.y(148), v.z(448)), finish(A,'side',193,453,550,465))   # rolled top edge
m.mirror(k)
skin(m, [at(148, 455, TUB), at(148, 455, -TUB), at(148, 660, -TUB), at(148, 660, TUB)], v.back, GREEN, (0, 1, 0))
# Repeat the ribbed floor in transverse strips between the tail and footwell.
for a in range(148,1072,154):
    b = a+154
    def floor(q,n): return [A.uv('floor',1281-p.x*178,631+(b-v.px(p))*.35) for p in q]
    skin(m, [at(a,678,TUB),at(b,678,TUB),at(b,678,-TUB),at(a,678,-TUB)],floor,DARK,UP)
m.box((-.42, v.y(1385), v.z(726)), (.42, v.y(140), v.z(680)), IRON)
# bonnet: rounded box narrowing to the front, cowl, grille
def ring(px, w, top, low, r=.09): z0, z1 = v.z(low), v.z(top); y = v.y(px); return [V((x, y, z)) for x, z in ((-w, z0), (-w, z1-r), (-w+r*.35, z1-r*.32), (-w+r, z1), (-w*.4, z1+.012), (w*.4, z1+.012), (w-r, z1), (w-r*.35, z1-r*.32), (w, z1-r), (w, z0))]
rows = [ring(985, .60, 400, 600), ring(1072, .56, 399, 600), ring(1250, .51, 398, 600), ring(1345, .47, 402, 620), ring(1385, .455, 416, 625)]
top = lambda pts, n: [A.uv('hood', 1281-p.x/.52*108, 112+(1385-v.px(p))*.455) for p in pts] if n.z > .6 else v.side(pts)
for a, b in zip(rows, rows[1:]):
    for i in range(9): q = [a[i], a[i+1], b[i+1], b[i]]; c = sum(q, V())/4; skin(m, q, top, None, (c.x, 0, .25 if 1 < i < 7 else 0))
skin(m, rows[-1], v.front, None, (0, -1, 0)); skin(m, [at(985, 398, TUB), at(985, 398, -TUB), at(1072, 402, -.55), at(1072, 402, .55)], GREEN, GREEN, UP)
for q in (1, -1): skin(m, [at(985, 398, q*TUB), at(1072, 402, q*.565), at(1072, 600, q*.565), at(985, 600, q*TUB)], v.side, DARK, (q, 0, 0))
skin(m, [at(985, 398, TUB), at(985, 398, -TUB), at(990, 520, -TUB), at(990, 520, TUB)], GREEN, None, (0, 1, 0))
# Fold the dashboard back to the footwell, hiding the exposed front axle.
skin(m,[at(990,520,-TUB),at(990,520,TUB),at(1072,678,TUB),at(1072,678,-TUB)],DARK,GREEN,(0,1,1))
# lamps, bumpers, axles
k = len(m.f); c = at(1405, 475, .374); m.lathe(c, (0, -1, 0), [(-.10, .05), (-.07, .10), (-.02, .122), (.045, .127), (.05, .108)], 16, v.side); m.lathe(c, (0, -1, 0), [(.048, .112), (.065, .07), (.070, .001)], 16, disc(A, 'lens', 652, 744, 82, c, .112, 'y')); m.lathe(at(1392, 552, .37), (0, -1, 0), [(-.02, .045), (.035, .042), (.045, .001)], 10, v.front)
m.box((.36, v.y(1450), v.z(655)), (.44, v.y(1380), v.z(630)), GREEN); m.box((.36, v.y(160), v.z(676)), (.63, v.y(125), v.z(630)), rear_pad, .016); m.mirror(k)
m.box((-.575, v.y(1490), v.z(666)), (.575, v.y(1448), v.z(622)), bumper, .026)
for q in (370, 1248): m.tube([at(q, 706, -.62), at(q, 706, .62)], .04, 6, IRON); m.lathe(at(q, 706, -.13), (1, 0, 0), [(0, .05), (.06, .11), (.20, .11), (.26, .05)], 8, IRON)
# folding windscreen
def lean(py): return 985-(395-py)*.21
def post(x0, x1, a, b): m.loft([[at(lean(q)+d, q, x) for x, d in ((x0, 8), (x0, -8), (x1, -8), (x1, 8))] for q in (b, a)], lambda p, n: v.front(p) if abs(n.y) > .5 else v.side(p) if abs(n.x)>.7 else finish(A,'front',123,306,421,319)(p,n), True, True, True)
post(-.61, -.55, 176, 398); post(.55, .61, 176, 398); post(-.55, .55, 176, 197); post(-.55, .55, 350, 398); q = [at(lean(a), a, x) for x, a in ((-.55, 197), (.55, 197), (.55, 350), (-.55, 350))]; skin(g, q, None, None, (0, -1, 0))
# rear rails and the spare wheel's bracket
k = len(m.f); x = TUB-.05; m.tube([at(168, 452, x), at(168, 362, x), at(192, 339, x), at(540, 339, x), at(570, 362, x), at(570, 452, x)], .021, 6, RIM, False); m.tube([at(398, 339, x), at(398, 452, x)], .017, 5, RIM, False); m.tube([at(168, 408, x), at(570, 408, x)], .014, 5, RIM, False); m.mirror(k)
for q, r in ((345, .021), (408, .014)): m.tube([at(168, q, -x), at(168, q, x)], r, 6, rear_rail, False)
m.box((-.09, v.y(150), v.z(520)), (.09, v.y(118), v.z(420)), DARK)
# seats and dashboard
hip = at(700, 535, -.34)
for s in (1, -1):
    seat(m, A, (s*.34, hip.y, hip.z), .24, 'seat', 104, 414, (558, 816), (820, 950), .50); m.box((s*.34-.2, hip.y-.28, v.z(678)), (s*.34+.2, hip.y+.14, hip.z-.14), DARK)
    seat(m, A, (s*.32, v.y(318), hip.z), .27, 'seat', 104, 414, (558, 816), (820, 950), .50); m.box((s*.32-.24, v.y(318)-.28, v.z(678)), (s*.32+.24, v.y(318)+.14, hip.z-.14), DARK)
m.build('Body', M, root); body = m.tris; g.build('Glass', GLASS, root)
c = hip+WHEEL_FROM_SEAT; tw = pivot('Wheel_Turn', c, root); s = steering_wheel(A, c, 'bar', 766, 239, 185); s.build('SteeringWheel', M, tw, c); touch(root, hip, hip+V((.13, -.52, FLOOR_FROM_SEAT)), tw, c+V((WHEEL_RADIUS, 0, 0)))
make = lambda c, axis='x': (road_wheel(A, c, 146*v.s, .105, .62, ('wheel', 253, 238, 188), ('tyre', 89, 24, 706, 816), axis), M)
spare = at(96, 478); q = make(spare, 'y')[0]; q.build('Spare', M, root)
w = sockets(root, hip, at(1248, 707), at(370, 705), make, at(45, 640), TUB-.03); print('BUILT parts', body, s.tris, q.tris, w); save('Jeep', 'jeep')
