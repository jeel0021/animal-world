"""Harbour tug. The bow faces -Y. Origin is amidships on the worn red waterline."""
from pathlib import Path
import sys
import math
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import picture, Atlas, Mesh, V, material, pivot, start, save
from hull import Hull


class Tug:
    name, folder = 'TugBoat', 'tug_boat'
    s = 14/958
    swatch = Hull.swatch

    def __init__(self):
        start()
        # Unwrap the red plate below the fenders. Preserve the changing
        # waterline, but replace the painted tyres with neighbouring steel.
        steel = picture('buildings/tug_boat.webp')
        yy, xx = np.mgrid[:188, :944]
        d = 504+xx
        sheer = np.interp(d, [504, 620, 790, 1050, 1448], [582, 603, 627, 632, 624])
        y = np.where(yy < 101, sheer+54+(774-sheer-54)*yy/101, 774+(yy-101)*.84)
        raw = steel[y.astype(int), d]
        clean = steel[(687+yy*.85).astype(int), 1070+np.abs(xx%310-155)]
        w = np.clip((d-553)/60, 0, 1)*np.clip((1320-d)/120, 0, 1)
        for pos in (603, 814, 1014):
            w *= 1-np.clip((58-np.abs(d-pos))/20, 0, 1)*np.clip((84-yy)/24, 0, 1)
        paint = raw*w[..., None]+clean*(1-w[..., None])
        crops = {k: ('buildings/tug_boat'+suffix+'.webp', *box, scale) for k, suffix, box, scale in (
            ('bow', '', (70, 168, 400, 858), .83), ('right', '', (490, 168, 1451, 858), 1),
            ('aft', '_back', (70, 168, 400, 858), .8), ('left', '_back', (490, 168, 1451, 858), .88),
            ('deck', '_top', (344, 30, 676, 993), 1), ('keel', '_top', (862, 32, 1190, 993), .83))}
        crops['plate'] = (paint, 0, 0, 944, 188, .96)
        self.A = Atlas(crops, 1024, masks={'plate': np.ones(yy.shape, bool)})
        # Remove the overhead mast, stack and bollards where real parts stand.
        ox, oy, k, v, l, t, *_ = self.A.at['deck']
        for a,b,c,e,u,w in ((447,574,316,501,420,318),(429,599,592,639,423,526),
                            (453,566,185,301,426,140),(455,565,43,96,430,101)):
            j,i = np.mgrid[int(oy+(c-t)*v):int(oy+(e-t)*v), int(ox+(a-l)*k):int(ox+(b-l)*k)]
            src = (ox+(u-l)*k+abs((i-i.min())%max(2,int(40*k))-int(20*k))).astype(int)
            self.A.rgb[j,i] = self.A.rgb[(oy+(w-t)*v+(j-j.min())%int(88*v)).astype(int),src]
        self.root = pivot(self.name, (0, 0, 0))
        self.m = Mesh(None)
        self.m.edge = .23
        self.M = material(self.name, self.A, metal=.3)

    def save(self):
        self.m.build('Body', self.M, self.root, angle=38)
        save(self.name, self.folder)


def tug_boat():
    h = Tug()
    m, A, s = h.m, h.A, h.s
    at = lambda x, d, y: V((x*s, (d-970)*s, (774-y)*s))
    def abc(p): return p.x/s, 970+p.y/s, 774-p.z/s
    def patch(view, l, t, r, b): return h.swatch(l, t, r, b, view)
    red = patch('right', 1078, 692, 1200, 748)
    black = patch('right', 1110, 640, 1220, 679)
    iron = patch('right', 967, 395, 1009, 441)
    white = patch('right', 751, 556, 842, 607)
    rope = patch('right', 809, 624, 818, 649)
    brass = patch('right', 1304, 774, 1314, 789)
    lamp = patch('bow', 226, 179, 236, 192)
    def box(a, b, d, e, y, z, paint):
        m.box(at(a, d, z), at(b, e, y), paint)
    def rod(a, b, r, paint=white, sides=5):
        m.tube([at(*a), at(*b)], r*s, sides, paint)
    def round_part(x, d, profile, paint, count=8):
        m.lathe(at(x, d, 774), (0, 0, 1), [((774-y)*s, r*s) for y, r in profile], count, paint, caps=True)
    def wall(q, n):
        if abs(n.y) > .72:
            return A.face('bow' if n.y < 0 else 'aft', [(233+(x if n.y < 0 else -x), y) for x, d, y in map(abc, q)])
        return A.face('right' if n.x > 0 else 'left', [(d if n.x > 0 else 1940-d, y) for x, d, y in map(abc, q)])

    # Sections follow the rake of the stem, the flat keel and the cut-away stern.
    # Station, beam radius, sheer, bottom row, half-width at the turn of the bilge.
    stations = [(514, 6, 582, 628, 4), (535, 43, 586, 732, 17), (561, 70, 592, 798, 26),
                (600, 97, 600, 838, 42), (661, 118, 610, 849, 57), (766, 134, 624, 849, 76),
                (954, 138, 632, 849, 80), (1140, 135, 632, 847, 76), (1230, 128, 630, 834, 51),
                (1270, 124, 629, 800, 27), (1295, 121, 628, 753, 35), (1388, 108, 625, 738, 63),
                (1420, 95, 624, 725, 70), (1435, 67, 625, 685, 56)]
    def hull(q, n):
        if n.z < -.84:
            return A.face('keel', [(1026+x*.88, 85+(d-514)*.76) for x, d, y in map(abc, q)])
        if n.z > .76: return red(q,n)
        if n.y > .84: return A.face('aft', [(233-x, min(y, 742)) for x,d,y in map(abc,q)])
        def pixel(x,d,y):
            edge = np.interp(d, [a[0] for a in stations], [a[2] for a in stations])+44
            return d-504, (y-edge)*101/(774-edge) if y < 774 else 101+(y-774)/.87
        return A.face('plate', [pixel(*abc(p)) for p in q])
    rings = []
    for d, w, y, b, r in stations:
        half = [(w, y+44), (.93*w, min(b-3, y+44+(b-y-44)*.55)), (r, b-(b-y-44)*.12), (min(8, r), b)]
        rings.append([at(x,d,z) for x,z in half]+[at(-x,d,z) for x,z in half[::-1]])
    m.loft(rings, hull)
    # Raised gunwale, rubber rubbing strake and recessed steel deck.
    path = [(w,d,y) for d,w,y,b,r in stations]+[(-w,d,y) for d,w,y,b,r in stations[::-1]]
    rail = [[at(x+math.copysign(min(abs(x)*.7,abs(delta)), x)*(1 if delta>=0 else -1), d, y+z)
             for x,d,y in path] for delta,z in ((0,46),(9,42),(10,24),(0,20),(-3,0),(-11,1),(-12,16))]
    for row in rail[1:3]:
        for p in row:
            if p.y/s+970 > 1434: p.y = 479*s
    m.loft(rail, black, caps=False)
    def deck(q,n):
        rear = sum(p.y for p in q) > 0
        if rear:
            return A.face('deck', [(511+x*.73, 180-(d-1058)*.26) for x,d,y in map(abc,q)])
        return A.face('deck', [(511+x*.8, 898-(d-514)*1.05 if d < 702 else 701+(d-702)*.31) for x,d,y in map(abc,q)])
    for k in range(len(stations)-1):
        m.face([rail[-1][i] for i in (k,k+1,-2-k,-1-k)], deck)
    m.face(rail[0][::-1], lambda q,n: [A.uv('right',1134,648)]*len(q))
    # Keel, rudder and four-bladed screw.
    box(-7,7,638,1349,844,855,red)
    box(-7,7,1252,1271,791,851,red)
    box(-9,9,1329,1395,749,847,lambda q,n: wall(q,n) if abs(n.x) > .7 else red(q,n))
    rod((0,1340,730),(0,1340,753),7,red)
    rod((0,1250,801),(0,1320,801),8,brass,7)
    for k in range(4):
        a = math.tau*(k+.5)/4
        def blade(u,v,d): return at(u*math.cos(a)-v*math.sin(a),d,801+u*math.sin(a)+v*math.cos(a))
        m.loft([[blade(u,v,d+.24*v) for u,v in ((5,-3),(25,-10),(37,-6),(36,7),(24,10),(6,3))]
                for d in (1304,1308)], brass)

    # Wheelhouse with raked windscreen and clipped corners.
    def cabin(y, f, b, w, cut):
        return [at(x,d,y) for x,d in ((-w+cut,f),(w-cut,f),(w,f+cut),(w,b),(-w,b),(-w,f+cut))]
    def cabin_paint(q,n):
        if n.z > .7: return deck(q,n)
        if n.z < -.7: return white(q,n)
        if n.y > .7:
            return white(q,n)
        if n.y < -.86:
            return A.face('bow', [(233+x*1.21, y if y <= 550 else 550+(y-550)*.32) for x,d,y in map(abc,q)])
        if abs(n.y) > .4:
            return A.face('right', [(d+3,y) for x,d,y in map(abc,q)])
        return wall(q,n)
    m.loft([cabin(642,702,936,101,26),cabin(550,705,936,101,26),cabin(465,687,936,101,26)],cabin_paint)
    box(-104,104,936,1058,574,642,lambda q,n: patch('deck', 431, 159, 474, 241)(q,n) if n.z > .7 else (white(q,n) if abs(n.x)<.7 else wall(q,n)))
    def roof(q,n):
        if n.z > .85:
            return A.face('deck',[(511+x*.97,652-(d-691)*1.36) for x,d,y in map(abc,q)])
        return red(q,n) if abs(n.y) > .35 or n.z < -.7 or min(p.y for p in q) < -3.7 else wall(q,n)
    m.loft([cabin(467,676,953,116,25),cabin(460,676,953,116,25),cabin(431,704,929,99,18)],roof)
    # Stack, bands, mast, sidelights and stays.
    round_part(0,988,[(576,43),(481,32),(450,27),(390,27),(386,31),(395,21),(424,21)],iron,10)
    round_part(0,988,[(452,31),(444,31)],black)
    rod((0,871,431),(0,871,204),6,white,6)
    rod((-37,871,241),(37,871,241),3)
    for sign in (-1,1):
        rod((0,871,334),(sign*57,790,432),2.6)
        round_part(sign*74,710,[(439,10),(414,10),(410,5)],lamp,6)
    round_part(0,871,[(206,8),(197,7),(175,7),(169,3)],lamp,6)
    for y in (277,367):
        rod((0,871,y+8),(14,857,y+8),2,black)
        round_part(14,857,[(y+8,7),(y-7,7)],brass,5)
    for sign in (-1,1):
        x = sign*110
        for d in (953,1007,1055): rod((x,d,575),(x,d,517),2.6)
        for y in (517,554): rod((x,951,y),(x,1057,y),2.6)
        rod((x,685,608),(x,685,585),2.7)
        rod((x,685,585),(x,734,585),2.7)
        rod((x,1056,581),(x,1074,581),2.7)
        rod((x,1074,581),(x,1074,644),2.7)
        round_part(sign*66,1308,[(644,11),(607,10),(605,15),(599,15)],black,6)

    # Six hanging fenders and the bow tyre, all with an open centre.
    def tyre(x,d,y,fore=False):
        def point(a,r,t):
            u,v = math.cos(a)*r, math.sin(a)*r
            return at(u,d+t,y+v) if fore else at(x+t,d+u,y+v)
        def tread(q,n):
            return A.face('right', [(814+(u if fore else b-d),696+c-y) for u,b,c in map(abc,q)]) if abs(n.y if fore else n.x) > .65 else black(q,n)
        m.loft([[point(math.tau*k/11*(1 if fore else -1),r,t) for k in range(11)] for r,t in
                ((36,-10),(38,9),(20,10),(19,-10),(36,-10))],tread,caps=False)
        rod((x,d,y-21),(x,d,y-70),4,rope)
    for sign in (-1,1):
        for d,w,y in ((605,115,670),(814,154,694),(1014,155,696)):
            tyre(sign*w,d,y)
            rod((sign*w,d,y-70),(sign*(w-29),d,y-70),4,rope)
    tyre(0,501,664,True)
    rod((0,501,594),(0,535,594),4,rope)
    return h


if __name__ == '__main__':
    tug_boat().save()
