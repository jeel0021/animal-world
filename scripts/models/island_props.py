"""All 60 island props from concept/props batches 9 to 15, in three sets: IslandRoad, IslandVillage, IslandWild.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_props.py -- [IslandRoad|IslandVillage|IslandWild] [show]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import *

# --- small geometry helpers (callable shapes for prop_kit) ---
def cyl(u, v0, v1, w, r, segs=8, pick_uv=None):
    """Vertical cylinder centred at (u, w), from v0 (top) to v1 (bottom), radius r in normalized width."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        rx = r*W
        rings = [[at(u, v, w)+V((rx*math.cos(t), rx*math.sin(t), 0)) for t in (2*math.pi*j/segs for j in range(segs))] for v in (v1, v0)]
        m.loft(rings, pick(pick_uv) if pick_uv else paint)
    return fn

def turn_low(u0=0, u1=1, v0=0, v1=1, w=.5, segs=8, eps=.025):
    """Low-poly lathe from front silhouette spans."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        f = spans(fm, u0, u1, v0, v1); N = len(f)
        vs = [v0+(v1-v0)*(i+.5)/N for i in range(N)]
        table = [(v*H, (b-a)/2*W) for v, (a, b) in zip(vs, f)]
        keep = thin(table, max(eps*H, .006))
        c = (min(a for a, b in f)+max(b for a, b in f))/2
        rings = []
        for i in keep[::-1]:
            v = v0 if i == 0 else v1 if i == N-1 else vs[i]
            r = max(table[i][1], .004)
            rings.append([at(c, v, w)+V((r*math.cos(t), r*math.sin(t), 0)) for t in (2*math.pi*j/segs for j in range(segs))])
        m.loft(rings, paint)
    return fn

def loft_low(u0=0, u1=1, v0=0, v1=1, w0=0, w1=1, eps=.035):
    """Low-poly 4-sided loft from front and side silhouettes (no bevel corners, keeps tris very low)."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        f = spans(fm, u0, u1, v0, v1); N = len(f)
        vs = [v0+(v1-v0)*(i+.5)/N for i in range(N)]
        g = spans(sm, w0, w1, v0, v1)
        g = [g[min(len(g)-1, int(i/N*len(g)))] for i in range(N)]
        table = [(v*H, a*W, b*W, c*D, d*D) for v, (a, b), (c, d) in zip(vs, f, g)]
        keep = thin(table, max(eps*H, .006))
        rings = []
        for i in keep[::-1]:
            v = v0 if i == 0 else v1 if i == N-1 else vs[i]
            (a, b), (y0, y1) = f[i], g[i]
            rings.append([at(x, v, y) for x, y in ((a, y0), (b, y0), (b, y1), (a, y1))])
        m.loft(rings, paint)
    return fn

def prism_x(pts_vw, u0=0, u1=1):
    """Extrude a (w, v) polygon across width u0..u1."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        l = [at(u0, v, w) for w, v in pts_vw]; r = [at(u1, v, w) for w, v in pts_vw]
        m.face(l[::-1], side, True); m.face(r, side, True)
        for i in range(len(pts_vw)):
            m.face([l[i-1], l[i], r[i], r[i-1]], paint, True)
    return fn

def prism_y(pts_uv, w0=0, w1=1):
    """Extrude a (u, v) polygon across depth w0..w1."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        a = [at(u, v, w0) for u, v in pts_uv]; b = [at(u, v, w1) for u, v in pts_uv]
        m.face(a, front, True); m.face(b[::-1], front, True)
        for i in range(len(pts_uv)):
            m.face([a[i], a[(i+1)%len(pts_uv)], b[(i+1)%len(pts_uv)], b[i]], paint, True)
    return fn

def hcyl_x(u0, u1, v, w, r, segs=8, p=None):
    """Horizontal cylinder along X (for logs, wheels, rollers)."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        R = r*H
        m.lathe(at(u0, v, w), (1, 0, 0), [(0, .001), (0, R), ((u1-u0)*W, R), ((u1-u0)*W, .001)], segs,
                lambda pts, q: side(pts) if abs(q.x) > .7 else (pick(p)(pts) if p else paint(pts, q)))
    return fn

def wheel_x(u0, u1, w, v, r, segs=10):
    return hcyl_x(u0, u1, v, w, r, segs, (.08, .85))

def slab_low(u0=0, u1=1, eps=.025):
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        o = [(x/sm.shape[1], y/sm.shape[0]) for x, y in outline(sm, max(2.0, eps*sm.shape[0]))][::-1]
        l, r = [at(u0, v, w) for w, v in o], [at(u1, v, w) for w, v in o]
        m.face(l[::-1], side, True); m.face(r, side, True)
        for i in range(len(o)): m.face([l[i-1], l[i], r[i], r[i-1]], paint, True)
    return fn

def cut_low(u0=0, u1=1, v0=0, v1=1, w0=0, w1=1, eps=.025):
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        fh, fw = fm.shape[0], fm.shape[1]
        c = fm[int(v0*fh):round(v1*fh), int(u0*fw):round(u1*fw)]
        o = [(u0+x/fw, v0+y/fh) for x, y in outline(c, max(2.0, eps*fh))][::-1]
        m.face([at(u, v, w0) for u, v in o], front, True); m.face([at(u, v, w1) for u, v in o[::-1]], front, True)
        for a, b in zip(o, o[1:]+o[:1]):
            m.face([at(*a, w0), at(*a, w1), at(*b, w1), at(*b, w0)], paint, False)
    return fn

def fcard_alpha(u0=0, u1=1, v0=0, v1=1, w=.5):
    """Double-sided alpha card in the X-Z plane at depth w (no edge folding)."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        saved = m.edge; m.edge = 0
        x0, y0, sx, sy, l, t, r, b = A.at[n+'F']
        uv = lambda u, v: ((x0+u*r*sx)/A.size, 1-(y0+v*b*sy)/A.size)
        m.face([at(u0, v1, w), at(u1, v1, w), at(u1, v0, w), at(u0, v0, w)],
               lambda pts, _: [uv(c, r_) for c, r_ in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))], True)
        m.edge = saved
    return fn

def scard_alpha(w0=0, w1=1, v0=0, v1=1, u=.5):
    """Double-sided alpha card in the Y-Z plane at width u."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        saved = m.edge; m.edge = 0
        x0, y0, sx, sy, l, t, r, b = A.at[n+'S']
        uv = lambda w_, v: ((x0+w_*r*sx)/A.size, 1-(y0+v*b*sy)/A.size)
        m.face([at(u, v1, w0), at(u, v1, w1), at(u, v0, w1), at(u, v0, w0)],
               lambda pts, _: [uv(c, r_) for c, r_ in ((w0, v1), (w1, v1), (w1, v0), (w0, v0))], True)
        m.edge = saved
    return fn

# =============================================================================
# SET 1: IslandRoad (road_edge, road_city, road_bridge, props_port, props_factory,
#                    props_airport, props_waiting, props_city) -> 32 props
# =============================================================================
def forklift(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    def colour(u,v):
        return lambda pts,q: [A.uv(n+'S',u*sm.shape[1],v*sm.shape[0])]*len(pts)
    steel, dark, yellow = colour(.292,.32), colour(.39,.86), colour(.74,.68)
    def panel(pts,q):
        return side(pts) if abs(q.x)>.7 else yellow(pts,q)
    def block(x0,x1,v0,v1,w0,w1,uv):
        m.box(at(x0,v1,w0),at(x1,v0,w1),uv)
    block(.14,.86,.73,.916,.32,.96,panel)
    block(.135,.865,.61,.75,.636,.975,panel)
    block(.10,.90,.56,.87,.84,1,panel)
    block(.14,.86,.665,.735,.32,.505,yellow)
    for x in (0,.84):
        for w,r in ((.395,.148),(.865,.115)):
            m.tube([at(u,1-r,w) for u in (x,x+.16)],r*H,10 if w<.5 else 8,
                   lambda pts,q: side(pts) if abs(q.x)>.9 else dark(pts,q))
    for x in (.135,.811):
        for low,high in ((.389,.489),(.84,.79)):
            m.tube([at(x+.027,.72,low),at(x+.027,.087,high)],.029*W,4,steel)
    block(.13,.87,.055,.10,.464,.822,steel)
    block(.445,.555,0,.056,.768,.81,colour(.78,.03))
    block(.33,.67,.52,.614,.59,.78,dark)
    block(.33,.67,.36,.54,.73,.78,colour(.742,.421))
    m.tube([at(.5,.74,.38),at(.5,.415,.535)],.038*W,4,steel)
    m.tube([at(.5,.43,.526),at(.5,.41,.536)],.122*W,6,dark)
    for x in (.25,.75):
        block(x-.045,x+.045,.045,.963,.26,.334,steel)
        block(x-.058,x+.058,.65,.99,.225,.268,colour(.266,.74))
        block(x-.058,x+.058,.956,1,0,.257,colour(.168,.975))
    block(.215,.785,.09,.135,.274,.321,steel)
    block(.155,.845,.606,.665,.232,.318,steel)

ROAD_SHEETS = {
 'road_edge': [
  ('CrashBarrier', ('W', 3.0), [
   box(0, 1, .02, .38, .12, .52),
   box(.08, .16, .35, .94, .45, .85),
   box(.84, .92, .35, .94, .45, .85),
   box(.04, .20, .94, 1, .28, .98),
   box(.80, .96, .94, 1, .28, .98),
  ]),
  ('RoadBlock', ('W', 1.0), [slab_low(0, 1, .02)]),
  ('Milestone', .8, [cut_low(0, 1, 0, 1, 0, 1, .02)]),
  ('RoadSign', 4.0, [
   box(0, 1, 0, .48, .52, .72),
   box(.08, .13, .47, .96, .42, .58),
   box(.87, .92, .47, .96, .42, .58),
   box(.03, .18, .96, 1, .25, .75),
   box(.82, .97, .96, 1, .25, .75),
  ]),
 ],
 'road_city': [
  ('TrafficLight', 5.0, [
   box(.06, .94, 0, .35, .28, .95),
   cyl(.50, .35, .94, .60, .14, 6, (.50, .55)),
   box(.16, .84, .94, 1, .34, .88),
  ]),
  ('HighwayLamp', 8.0, [
   turn_low(.02, .28, .12, 1, .5, segs=6, eps=.04),
   tube(.075, (.15, .5), (.15, .13, .5), (.18, .05, .5), (.35, .025, .5), (.78, .025, .5)),
   box(.75, .99, .025, .12, .22, .78),
  ]),
  ('BusStop', ('W', 4.0), [
   box(0, 1, 0, .06, 0, 1),
   box(.03, .97, .06, .94, .42, .96),
   box(.12, .72, .62, .76, .08, .45),
   box(.16, .24, .76, .98, .12, .30),
   box(.60, .68, .76, .98, .12, .30),
  ]),
  ('Fountain', ('W', 4.0), [
   box(0, 1, .62, 1, 0, 1),
   box(.18, .82, .45, .62, .18, .82),
   turn_low(.27, .73, 0, .45, .5, segs=10, eps=.025),
  ]),
 ],
 'road_bridge': [
  ('BridgeRail', ('W', 4.0), [
   box(0, 1, 0, .18, 0, 1),
   box(0, 1, .82, 1, 0, 1),
   *[box(u, u+.07, .18, .82, .08, .92) for u in (0, .185, .37, .555, .74, .93)],
  ]),
  ('BridgePillar', 8.0, [
   box(0, 1, 0, .14, 0, 1),
   box(.08, .92, .14, .22, .1, .9),
   box(.20, .80, .22, 1, .16, .84),
  ]),
  ('MetroPillar', 8.0, [
   cut_low(0, 1, 0, .45, 0, 1, .02),
   box(.36, .64, .45, 1, .12, .88),
  ]),
  ('FuelPump', 2.0, [
   box(.08, .82, 0, .93, 0, 1),
   box(0, .88, .93, 1, 0, 1),
   box(.82, .91, .28, .48, .35, .65),
   tube(.028, (.92, .5), (.84, .32, .5), (.92, .48, .5), (.96, .75, .5), (.92, .88, .5), (.84, .82, .5), (.80, .58, .5)),
  ]),
 ],
 'props_port': [
  ('Container', ('D', 6.0), [box(0, 1, 0, 1, 0, 1)]),
  ('Forklift', ('D', 3.0), [forklift]),
  ('MooringPost', .6, [
   box(0, 1, .76, 1, 0, 1),
   turn_low(.12, .88, 0, .76, .5, segs=8, eps=.02),
  ]),
  ('PalletStack', 1.2, [box(0, 1, 0, 1, 0, 1)]),
 ],
 'props_factory': [
  ('PipeRack', ('W', 5.0), [
   box(0, 1, .02, .10, .15, .85),
   box(.02, .08, .10, .96, .15, .85),
   box(.92, .98, .10, .96, .15, .85),
   box(.66, .72, .10, .96, .15, .85),
   hcyl_x(.06, .92, .24, .50, .065, 5, (.35, .24)),
   hcyl_x(.06, .92, .48, .50, .065, 5, (.35, .48)),
   hcyl_x(.06, .92, .72, .50, .065, 5, (.35, .72)),
  ]),
  ('GasCage', 2.0, [
   box(0, 1, 0, .08, 0, 1),
   box(.04, .96, .08, .93, .06, .94),
   box(.02, .10, .93, 1, .04, .22),
   box(.90, .98, .93, 1, .04, .22),
   box(.02, .10, .93, 1, .78, .96),
   box(.90, .98, .93, 1, .78, .96),
  ]),
  ('MeshFence', ('W', 3.0), [
   box(.02, .07, .02, .90, .30, .70),
   box(.93, .98, .02, .90, .30, .70),
   box(.48, .52, .08, .90, .35, .65),
   box(.07, .93, .07, .12, .35, .65),
   box(.07, .93, .85, .90, .35, .65),
   box(0, .10, .89, 1, 0, 1),
   box(.90, 1, .89, 1, 0, 1),
   fcard_alpha(.07, .93, .12, .85, .50),
  ]),
  ('TransformerBox', 2.0, [
   box(0, 1, .92, 1, 0, 1),
   box(.04, .96, .28, .92, .08, .92),
   box(0, 1, .21, .28, 0, 1),
   turn_low(.13, .31, 0, .21, .5, segs=6, eps=.06),
   turn_low(.41, .59, 0, .21, .5, segs=6, eps=.06),
   turn_low(.69, .87, 0, .21, .5, segs=6, eps=.06),
  ]),
 ],
 'props_airport': [
  ('StairsTruck', ('D', 6.0), [
   box(.04, .96, .62, .86, .02, .96),
   box(.08, .92, .40, .66, .05, .30),
   prism_x([(.25, .62), (.38, .02), (.96, .62), (.82, .62)], .06, .94),
   box(.08, .92, .0, .22, .02, .38),
   wheel_x(0, .14, .22, .86, .14, 6),
   wheel_x(.86, 1, .22, .86, .14, 6),
   wheel_x(0, .14, .78, .86, .14, 6),
   wheel_x(.86, 1, .78, .86, .14, 6),
  ]),
  ('BaggageTug', ('D', 5.0), [
   box(.06, .94, .42, .84, .02, .38),
   box(.12, .88, .12, .44, .10, .34),
   box(.08, .92, .68, .75, .38, .50),
   box(.06, .94, .48, .86, .50, .98),
   box(.10, .90, .28, .48, .54, .94),
   wheel_x(0, .16, .12, .86, .13, 6),
   wheel_x(.84, 1, .12, .86, .13, 6),
   wheel_x(0, .16, .30, .86, .13, 6),
   wheel_x(.84, 1, .30, .86, .13, 6),
   wheel_x(0, .16, .58, .87, .12, 6),
   wheel_x(.84, 1, .58, .87, .12, 6),
   wheel_x(0, .16, .88, .87, .12, 6),
   wheel_x(.84, 1, .88, .87, .12, 6),
  ]),
  ('RunwayLight', .5, [
   box(0, 1, .82, 1, 0, 1),
   turn_low(.12, .88, 0, .82, .5, segs=8, eps=.02),
  ]),
  ('WindSock', 5.0, [
   box(0, .26, .92, 1, 0, .26),
   turn_low(.06, .20, .0, .92, .13, segs=6, eps=.05),
   fcard_alpha(.18, 1, .03, .28, .13),
   scard_alpha(.18, 1, .03, .28, .13),
  ]),
 ],
 'props_waiting': [
  ('WaitSeats', ('W', 2.0), [
   box(0, 1, .60, .68, .05, .85),
   box(.03, .97, .06, .62, .62, .94),
   box(.06, .14, .68, .96, .18, .72),
   box(.86, .94, .68, .96, .18, .72),
   box(.02, .18, .96, 1, .10, .80),
   box(.82, .98, .96, 1, .10, .80),
   box(0, .05, .42, .62, .12, .82),
   box(.95, 1, .42, .62, .12, .82),
  ]),
  ('LuggageTrolley', 1.2, [
   box(.06, .94, .70, .78, .06, .88),
   box(.06, .94, .16, .70, .68, .82),
   box(.04, .96, 0, .18, .66, .98),
   wheel_x(0, .16, .14, .88, .12, 5),
   wheel_x(.84, 1, .14, .88, .12, 5),
   wheel_x(0, .16, .76, .88, .12, 5),
   wheel_x(.84, 1, .76, .88, .12, 5),
  ]),
  ('QueuePost', 1.0, [
   box(0, .52, .92, 1, 0, 1),
   turn_low(.18, .34, 0, .92, .5, segs=6, eps=.05),
   box(.32, 1, .06, .17, .38, .62),
  ]),
  ('FlightScreen', 2.5, [
   box(0, 1, 0, .48, .32, .72),
   box(.24, .34, .48, .94, .42, .62),
   box(.66, .76, .48, .94, .42, .62),
   box(.12, .88, .92, 1, .10, .92),
  ]),
 ],
 'props_city': [
  ('FoodTruck', ('D', 5.0), [
   box(.02, .98, .06, .84, .06, .96),
   box(.08, .92, .16, .48, .0, .10),
   box(0, .06, .28, .44, .16, .22),
   box(.94, 1, .28, .44, .16, .22),
   box(.20, .80, .0, .07, .40, .82),
   wheel_x(.04, .18, .18, .86, .14, 10),
   wheel_x(.82, .96, .18, .86, .14, 10),
   wheel_x(.04, .18, .78, .86, .14, 10),
   wheel_x(.82, .96, .78, .86, .14, 10),
  ]),
  ('NewsStand', ('W', 2.0), [
   box(.06, .94, .56, 1, .12, .88),
   box(.08, .92, .20, .56, .35, .86),
   box(.04, .96, .48, .56, .08, .38),
   prism_x([(.0, .20), (.50, .0), (1.0, .20)], 0, 1),
  ]),
  ('Planter', ('W', 2.0), [
   box(0, 1, .50, 1, .08, .92),
   fcard_alpha(0, 1, 0, .62, .28),
   fcard_alpha(0, 1, 0, .62, .72),
   scard_alpha(0, 1, 0, .62, .28),
   scard_alpha(0, 1, 0, .62, .72),
  ]),
  ('Billboard', 8.0, [
   box(0, 1, .12, .56, .42, .62),
   box(.42, .58, .56, .94, .32, .72),
   box(.32, .68, .94, 1, .12, .92),
   box(.10, .16, 0, .12, .42, .62),
   box(.34, .40, 0, .12, .42, .62),
   box(.60, .66, 0, .12, .42, .62),
   box(.84, .90, 0, .12, .42, .62),
  ]),
 ],
}

ROAD_OPEN = {'CrashBarrier', 'RoadSign', 'TrafficLight', 'HighwayLamp', 'BusStop', 'Fountain',
             'BridgeRail', 'BridgePillar', 'MetroPillar', 'FuelPump', 'Forklift', 'PipeRack',
             'GasCage', 'MeshFence', 'TransformerBox', 'StairsTruck', 'BaggageTug', 'WindSock',
             'WaitSeats', 'LuggageTrolley', 'QueuePost', 'FlightScreen', 'NewsStand', 'Planter', 'Billboard'}
ROAD_ALPHA = {'MeshFence', 'Planter', 'WindSock'}
ROAD_TOPS = dict(
 CrashBarrier=(.1, .9, .1, .28), RoadBlock=(.08, .92, .05, .25), Milestone=(.2, .8, .05, .15),
 BusStop=(.1, .9, .01, .06), Fountain=(.15, .85, .66, .92), BridgeRail=(.1, .9, .03, .14),
 BridgePillar=(.1, .9, .02, .11), MetroPillar=(.15, .85, .02, .11), Container=(.1, .9, .05, .25),
 PalletStack=(.1, .9, .05, .25), GasCage=(.1, .9, .02, .07), TransformerBox=(.1, .9, .22, .27),
 FoodTruck=(.25, .75, .48, .56), NewsStand=(.1, .9, .05, .18), Planter=(.1, .9, .54, .85),
 QueuePost=(.2, .8, .07, .16), FlightScreen=(.1, .9, .1, .4), WaitSeats=(.1, .9, .61, .67),
 Billboard=(.1, .9, .16, .52), StairsTruck=(.15, .85, .64, .84), Forklift=(.15, .85, .52, .80),
)

# =============================================================================
# SET 2: IslandVillage (village_farm, village_home, water_boats, water_props,
#                       beach_fun) -> 20 props
# =============================================================================
def round_body(m, at, W, profile, paints, sides=16):
    """Follow (height in the picture, radius) from the base over the lip and down inside."""
    rings = [[at(.5,v,.5)+V((math.cos(t),math.sin(t),0))*r*W
              for t in (math.tau*i/sides for i in range(sides))] for v,r in profile]
    m.face(rings[0][::-1], paints[0])
    for a,b,uv in zip(rings[:-1],rings[1:],paints[1:-1],strict=True):
        m.loft([a,b],uv,caps=False)
    m.face(rings[-1], paints[-1])

def radial(front):
    # Rotate each quadrant into the middle of the front view to avoid edge smears.
    def uv(pts,q):
        axis = V((q.x,q.y,0)).normalized()
        angle = round(math.atan2(axis.x,-axis.y)/(math.pi/2))*math.pi/2
        return front([V((p.x*math.cos(angle)+p.y*math.sin(angle),0,p.z)) for p in pts])
    return uv

def harvest(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    straw = radial(front)
    profile = [(1,.47),(.96,.49),(.82,.43),(.83,.47),(.62,.37),(.63,.42),
               (.43,.26),(.44,.31),(.28,.16),(.204,.035)]
    round_body(m,at,W,profile,[pick((.5,.96))]+[straw]*9+[pick((.5,.23))])

def grain(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    weave = radial(front)
    profile = [(1,.285),(.95,.33),(.56,.43),(.26,.47),(.24,.49),(.13,.5),
               (.01,.47),(.015,.42),(.23,.416),(.88,.285)]
    def rim(pts,q):
        return weave([V((p.x,p.y,H*(.74+(p.z/H-.77)*.48))) for p in pts],q)
    def inner(pts,q):
        return weave([V((p.x,p.y,.84*p.z)) for p in pts],q)
    round_body(m,at,W,profile,[pick((.5,.84)),weave,weave,inner,rim,rim,rim,rim,
                              rim,inner,pick((.47,.82))])

def well(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    stone = radial(front)
    rim, shade = pick((.28,.62)), pick((.53,.575))
    round_body(m,at,W,[(1,.42),(.68,.42),(.67,.444),(.583,.444),(.56,.425),
                        (.56,.345),(.68,.345),(.95,.345)],
               [shade,stone,stone,stone,rim,rim,stone,stone,shade],12)
    for u in (.148,.856):
        m.box(at(u-.048,.565,.45),at(u+.048,0,.55),front)
    m.tube([at(.05,.101,.5),at(.95,.101,.5)],.041*H,10,front)
    rope = pick((.516,.233))
    m.tube([at(.516,.10,.5),at(.516,.30,.5)],.016*H,6,rope)
    m.tube([at(u,v,.5) for u,v in ((.404,.406),(.43,.33),(.48,.30),(.54,.30),(.59,.33),(.62,.406))],
           .009*H,5,pick((.46,.41)))
    round_body(m,at,W,[(.59,.095),(.397,.12),(.397,.10),(.55,.08)],
               [shade,radial(front),pick((.46,.40)),pick((.5,.51)),shade],10)

def stove(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    clay = pick((.24,.54))
    # Rounded body with a wider foot and a pair of raised pot rests.
    def ring(v,rx,ry):
        return [at(.5+rx*math.cos(t),v,.5+ry*math.sin(t)) for t in (math.tau*i/16 for i in range(16))]
    base = [ring(1,.5,.5),ring(.91,.495,.49),ring(.82,.465,.455),
            ring(.28,.41,.41),ring(.205,.39,.375)]
    m.loft(base,lambda pts,q: clay(pts) if abs(q.z)>.7 or min(p.z for p in pts)>.70*H else
           (front(pts) if q.y<-.68 else side(pts)))
    for x in (.257,.743):
        rests = [[at(x+rx*math.cos(t),v,.50+ry*math.sin(t))
                  for t in (math.tau*i/10 for i in range(10))]
                 for v,rx,ry in ((.22,.133,.235),(.04,.092,.174),(0,.075,.142))]
        m.loft(rests,lambda pts,q: clay(pts) if abs(q.z)>.7 else front(pts))

def boat(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    fishing = n == 'FishingBoat'
    # Stations from bow to stern. The keel returns inboard before the raised tips.
    stations = [(0,.035,.53,.55), (.06,.19,.59,.83), (.16,.34,.63,.985),
                (.32,.46,.66,1), (.5,.5,.67,1), (.68,.46,.66,1),
                (.84,.34,.63,.99), (.94,.19,.59,.84), (1,.035,.54,.56)]
    if not fishing:
        stations = [(0,.035,.02,.10), (.055,.17,.17,.73), (.15,.33,.26,.98),
                    (.32,.46,.29,1), (.5,.5,.30,1), (.68,.46,.29,1),
                    (.85,.33,.26,.98), (.945,.17,.17,.73), (1,.035,.02,.10)]
    def ring(depth, width, inset=0):
        return [at(.5+sign*r*width, top+(bottom-top)*depth, w*(1-2*inset)+inset)
                for sign in (1,-1) for w,r,top,bottom in (stations if sign==1 else stations[::-1])]
    bottom, chine, lip = ring(1,.54), ring(.68,.81), ring(0,1)
    inner, floor = ring(0,.89,.022), ring(.60,.72,.036)
    # Split the curved keel and floor at each station so their ends rise together.
    def planks(loop, uv, reverse=False):
        for i in range(len(stations)-1):
            quad = [loop[i],loop[i+1],loop[-2-i],loop[-1-i]]
            m.face(quad[::-1] if reverse else quad, pick(uv))
    planks(bottom, (.5,.95), True)
    m.loft([bottom,chine,lip], side, caps=False)
    m.loft([lip,inner], pick((.5,.58 if fishing else .205)), caps=False)
    # The only exposed timber in the end view is the stem and gunwale.
    wood = pick((.5,.044 if fishing else .24))
    m.loft([inner,floor], wood, caps=False)
    planks(floor, (.5,.88 if fishing else .356))
    if fishing:
        for a,b in ((0,.055),(.055,.65),(.65,.87)):
            r = .075*W if a==0 else .052*W
            def mast(pts,q):
                if abs(q.z)>.7 or a==.65: return pick((.5,.04))(pts)
                return [A.uv(n+'F', (.50+p.x/W*.65)*fm.shape[1], (1-p.z/H)*fm.shape[0]) for p in pts]
            m.tube([at(.5,b,.57),at(.5,a,.57)],r,8,mast)

def roof_y(pts_uv, w0, w1):
    """Gable prism along Y whose sloped roof faces take paint cleanly from the side view."""
    def fn(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
        a = [at(u, v, w0) for u, v in pts_uv]; b = [at(u, v, w1) for u, v in pts_uv]
        m.face(a, front, True); m.face(b[::-1], front, True)
        for i in range(len(pts_uv)):
            j = (i+1)%len(pts_uv)
            m.face([a[i], a[j], b[j], b[i]], side if i < 2 else paint, True)
    return fn

VILLAGE_SHEETS = {
 'village_farm': [
  ('BullockCart', ('D', 3.0), [
   box(.16, .84, .54, .70, .38, .96),
   box(.16, .24, .18, .54, .40, .94),
   box(.76, .84, .18, .54, .40, .94),
   box(.18, .82, .20, .54, .88, .96),
   box(.44, .56, .62, .74, .0, .42),
   wheel_x(.02, .14, .68, .72, .28, 12),
   wheel_x(.86, .98, .68, .72, .28, 12),
  ]),
  ('Haystack', 2.0, [
   harvest,
   cyl(.5, 0, .21, .5, .021, 6, (.5, .08)),
  ]),
  ('WoodenPlough', ('W', 2.0), [
   fcard_alpha(0, 1, 0, 1, .45),
   fcard_alpha(0, 1, 0, 1, .55),
   box(.40, .60, .34, .46, .22, .78),
  ]),
  ('StickFence', ('W', 2.0), [
   box(.02, .10, 0, 1, .28, .72),
   box(.90, .98, 0, 1, .28, .72),
   *[hcyl_x(.06, .94, v, .50, .038, 5, (.5, v)) for v in (.16, .36, .56, .76)],
  ]),
 ],
 'village_home': [
  ('StoneWell', 1.5, [well]),
  ('ClayStove', .5, [stove]),
  ('GrainBasket', .5, [grain]),
  ('WoodenGate', ('W', 2.0), [
   box(0, .14, 0, 1, 0, 1),
   box(.86, 1, 0, 1, 0, 1),
   box(.14, .86, .16, .92, .34, .66),
  ]),
 ],
 'water_boats': [
  ('FishingBoat', ('D', 6.0), [boat]),
  ('Canoe', ('D', 4.0), [boat]),
  ('FishingNet', ('W', 2.0), [
   box(0, .08, 0, 1, .28, .72),
   box(.92, 1, 0, 1, .28, .72),
   hcyl_x(.04, .96, .84, .50, .025, 6, (.5, .84)),
   fcard_alpha(.06, .94, .10, .86, .50),
  ]),
  ('Jetty', ('W', 3.0), [
   box(0, 1, 0, .16, 0, 1),
   *[box(u, u+.10, .16, 1, w, w+.16) for u in (.06, .45, .84) for w in (.08, .76)],
   box(.08, .92, .22, .32, .12, .88),
  ]),
 ],
 'water_props': [
  ('LobsterBasket', .5, [
   turn_low(0, 1, .16, 1, .5, segs=10, eps=.045),
   tube(.025, (.5, .04), (.36, .18, .5), (.42, .05, .5), (.58, .05, .5), (.64, .18, .5)),
  ]),
  ('FishRack', ('W', 2.0), [
   box(.05, .13, 0, 1, .32, .68),
   box(.87, .95, 0, 1, .32, .68),
   *[hcyl_x(0, 1, v, .50, .035, 6, (.5, v)) for v in (.16, .46, .76)],
  ]),
  ('Buoy', .8, [
   turn_low(0, 1, .20, 1, .5, segs=10, eps=.04),
   box(.42, .58, 0, .20, .38, .62),
  ]),
  ('FishCrates', 1.0, [box(0, 1, 0, 1, 0, 1)]),
 ],
 'beach_fun': [
  ('StrawUmbrella', 2.5, [
   turn_low(0, 1, 0, .34, .5, segs=10, eps=.045),
   cyl(.50, .34, .92, .50, .045, 6, (.50, .60)),
   box(.34, .66, .92, 1, .30, .70),
  ]),
  ('DeckChair', 1.5, [
   prism_x([(.04, .98), (.22, .62), (.68, .62), (.88, .12), (.94, .16), (.72, .72), (.26, .72), (.12, .98)], .08, .92),
   box(0, .10, .52, .58, .12, .68),
   box(.90, 1, .52, .58, .12, .68),
  ]),
  ('CoconutStall', 2.0, [
   box(.06, .94, .58, 1, .12, .88),
   box(.06, .14, .22, .58, .18, .32),
   box(.86, .94, .22, .58, .18, .32),
   box(.06, .14, .22, .58, .68, .82),
   box(.86, .94, .22, .58, .68, .82),
   roof_y([(0, .24), (.50, 0), (1, .24)], 0, 1),
   fcard_alpha(.14, .86, .18, .60, .50),
  ]),
  ('Surfboard', 2.0, [
   cut_low(.12, .88, 0, 1, .26, .38, .02),
   box(.04, .96, .94, 1, .04, .96),
  ]),
 ],
}

VILLAGE_OPEN = {'BullockCart', 'WoodenPlough', 'StickFence', 'StoneWell', 'WoodenGate',
                'FishingBoat', 'Canoe', 'FishingNet', 'Jetty', 'LobsterBasket', 'FishRack',
                'Buoy', 'StrawUmbrella', 'DeckChair', 'CoconutStall', 'Surfboard'}
VILLAGE_ALPHA = {'FishingNet', 'LobsterBasket', 'WoodenPlough', 'CoconutStall'}
VILLAGE_TOPS = dict(
 BullockCart=(.25, .75, .58, .68), ClayStove=(.2, .8, .25, .38), GrainBasket=(.15, .85, .35, .55),
 WoodenGate=(.2, .8, .35, .55), Jetty=(.1, .9, .02, .12), FishCrates=(.1, .9, .08, .22),
 CoconutStall=(.15, .85, .04, .18), StrawUmbrella=(.2, .8, .1, .22),
)

def village_fix(n, f, d):
    if n in ('FishingBoat', 'Canoe'): return d, f   # side view is on top, bow view is below
    return f, d

# =============================================================================
# SET 3: IslandWild (jungle_props, hill_props) -> 8 props
# =============================================================================
def telescope(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    brass = pick((.25,.092))
    # Lens, flared bezel, barrel, eyepiece. The wide end faces -Y.
    profile = [(.012,.053),(0,.083),(.04,.083),(.05,.071),(.24,.059),
               (.49,.054),(.89,.047),(.92,.047),(.93,.032),(1,.032)]
    def barrel(pts,q):
        if q.y<-.65: return front(pts)
        if q.y>.7: return brass(pts)
        # Avoid projecting the mounting bracket onto the underside of the tube.
        return side([V((p.x,p.y,.916*H+abs(p.z-.916*H)*.9+.014*H)) for p in pts])
    m.lathe(at(.5,.084,0),(0,1,0),[(w*D,r*H) for w,r in profile],12,barrel,caps=True)
    def shaft(pts,q):
        if q.y<-.70: return front(pts)
        return side([V((p.x,.124*D+(p.y if abs(q.x)>.7 else p.x)*.6,p.z)) for p in pts])
    round_body(m,at,W,[(1,.43),(.946,.43),(.938,.29),(.84,.21),(.28,.21),
                       (.24,.25),(.20,.18),(.132,.18)],
               [brass,radial(front),brass,radial(front),shaft,radial(front),
                brass,radial(front),brass],8)
    m.tube([at(.01,.106,.5),at(.99,.106,.5)],.029*H,8,lambda pts,q: front(pts) if abs(q.x)<.7 else brass(pts))

def tea(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n):
    weave = radial(front)
    leaf = pick((.51,.13))
    round_body(m,at,W,[(1,.218),(.954,.253),(.32,.37),(.29,.392),(.19,.382),
                       (.17,.336),(.108,.285),(.044,.16),(.009,.047)],
               [pick((.5,.93)),weave,weave,weave,weave,weave,weave,weave,weave,leaf],14)
    for sign in (-1,1):
        path = [at(.5+sign*x,v,w) for x,v,w in ((.36,.26,.48),(.411,.36,.45),
                (.464,.63,.40),(.477,.765,.38),(.462,.843,.37),(.419,.884,.37),(.35,.875,.38),(.254,.79,.42))]
        m.tube(path,.015,5,front)

WILD_SHEETS = {
 'jungle_props': [
  ('RuinedPillar', 3.0, [
   box(.06, .94, .82, 1, .06, .94),
   box(.16, .84, .74, .82, .16, .84),
   turn_low(.24, .76, .18, .74, .5, segs=8, eps=.045),
   box(.18, .78, 0, .18, .18, .82),
  ]),
  ('MossyLog', ('W', 3.0), [
   hcyl_x(0, 1, .50, .50, .48, 10),
  ]),
  ('RopeBridge', ('W', 3.0), [
   box(0, .10, .06, 1, .0, .20),
   box(0, .10, .06, 1, .80, 1),
   box(.90, 1, .06, 1, .0, .20),
   box(.90, 1, .06, 1, .80, 1),
   box(.06, .94, .80, .90, .06, .94),
   fcard_alpha(.06, .94, .12, .86, .10),
   fcard_alpha(.06, .94, .12, .86, .90),
  ]),
  ('CampTent', 2.0, [
   roof_y([(.04, .98), (.50, .06), (.96, .98)], .06, .94),
   box(0, .08, .92, 1, .02, .12),
   box(.92, 1, .92, 1, .02, .12),
   box(0, .08, .92, 1, .88, .98),
   box(.92, 1, .92, 1, .88, .98),
  ]),
 ],
 'hill_props': [
  ('ViewBench', ('W', 1.5), [
   box(.02, .98, .50, .58, .10, .70),
   box(.02, .98, .08, .50, .68, .92),
   box(0, .10, .58, 1, .08, .76),
   box(.90, 1, .58, 1, .08, .76),
   box(0, .08, .38, .52, .14, .70),
   box(.92, 1, .38, .52, .14, .70),
  ]),
  ('Telescope', 1.5, [telescope]),
  ('StoneWall', ('W', 2.0), [
   box(0, 1, .08, 1, .28, .96),
   box(0, 1, 0, .08, .22, 1),
   fcard_alpha(0, 1, .45, 1, .16),
  ]),
  ('TeaBasket', .6, [tea]),
 ],
}

WILD_OPEN = {'RuinedPillar', 'RopeBridge', 'CampTent', 'ViewBench', 'Telescope', 'StoneWall', 'TeaBasket'}
WILD_ALPHA = {'RopeBridge', 'StoneWall'}
WILD_TOPS = dict(
 RuinedPillar=(.25, .75, .35, .55), RopeBridge=(.15, .85, .81, .89),
 CampTent=(.20, .80, .35, .85),
 ViewBench=(.1, .9, .51, .57), StoneWall=(.1, .9, .01, .07), TeaBasket=(.2, .8, .08, .18),
)

# --- dispatch ---
SETS = {
 'IslandRoad': (ROAD_SHEETS, ROAD_OPEN, set(), ROAD_TOPS, dict(size=2048, metal=.35, alpha=True, alpha_set=ROAD_ALPHA, show_cols=8)),
 'IslandVillage': (VILLAGE_SHEETS, VILLAGE_OPEN, set(), VILLAGE_TOPS, dict(size=2048, metal=.15, alpha=True, alpha_set=VILLAGE_ALPHA, fix_box=village_fix, show_cols=5)),
 'IslandWild': (WILD_SHEETS, WILD_OPEN, set(), WILD_TOPS, dict(size=1024, metal=.10, alpha=True, alpha_set=WILD_ALPHA, show_cols=4)),
}

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
wanted = [a for a in args if a in SETS] or list(SETS)
show = 'show' in args
for name in wanted:
    sheets, op, dp, tp, kw = SETS[name]
    build_set(name, 'island_props', sheets, op, dp, tp, show=show, ground=True, **kw)
