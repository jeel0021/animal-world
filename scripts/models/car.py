"""Parts shared by the car and the jeep: panels, wheels, seats and the steering wheel.
Every driver sits the same way, so one driving clip fits all: the wheel and floor keep these places from the seat."""
from kit import *
WHEEL_FROM_SEAT, WHEEL_RADIUS, FLOOR_FROM_SEAT = V((0, -.42, .29)), .185, -.36
COLUMN = V((0, .80, .60))   # the way the steering wheel faces

class View:
    """Measures on the pictures. s: metres per side pixel, x0: side pixel at the middle, ground: side pixel of the road.
    xs: metres across per end-view pixel, k: side pixels per end-view pixel."""
    def __init__(self, atlas, s, x0, ground, xs, k, front, back, end_ground): self.A, self.s, self.x0, self.ground, self.xs, self.k, self.fc, self.bc, self.eg = atlas, s, x0, ground, xs, k, front, back, end_ground
    def y(self, px): return -(px-self.x0)*self.s
    def z(self, py): return (self.ground-py)*self.s
    def at(self, px, py, x=0): return V((x, self.y(px), self.z(py)))
    def px(self, p): return self.x0-p.y/self.s
    def py(self, p): return self.ground-p.z/self.s
    def side(self, pts, n=None): return [self.A.uv('side', self.px(p), self.py(p)) for p in pts]
    def front(self, pts, n=None): return [self.A.uv('front', self.fc+p.x/self.xs, self.eg-(self.ground-self.py(p))/self.k) for p in pts]
    def back(self, pts, n=None): return [self.A.uv('back', self.bc-p.x/self.xs, self.eg-(self.ground-self.py(p))/self.k) for p in pts]
    def dot(self, crop, px, py): return lambda pts, n=None: [self.A.uv(crop, px, py)]*len(pts)

def finish(A, crop, l, t, r, b, density=400):
    """Fit a clean swatch to a return or lining, retaining equal scale on both axes."""
    def paint(pts, n=None):
        edge = max((p-pts[i-1] for i,p in enumerate(pts)), key=lambda v:v.length).normalized()
        if n is None: n = (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized()
        if edge.x+edge.y+edge.z < 0: edge.negate()
        across = n.cross(edge).normalized()
        uv = np.array([(p.dot(edge),p.dot(across)) for p in pts])
        uv -= (uv.max(0)+uv.min(0))*.5
        w,h = np.maximum(.0001,np.ptp(uv,0))
        scale = min(density,(r-l)/w,(b-t)/h)
        return [A.uv(crop,(l+r)/2+x*scale,(t+b)/2+y*scale) for x,y in uv]
    return paint

def mirror_shell(m, v, x, px, py, front, glass, trim, side=None):
    """Tapered casing with a rolled lip and an inset reflector, inside the original envelope."""
    outline = [(-.72,-1),(.72,-1),(1,-.72),(1,.72),(.72,1),(-.72,1),(-1,.72),(-1,-.72)]
    def ring(d,k):
        return [v.at(px+d,py+31*b*k,x+.09+.075*a*k) for a,b in outline]
    def outside(q,n):
        if n.y < -.6: return front(q,n)
        if abs(n.x) > .6: return (side or v.side)(q,n)
        return trim(q,n)
    rings = [ring(d,k) for d,k in ((22,.78),(15,.97),(-18,1),(-22,.94),(-22,.82),(-20,.80))]
    for a,b in zip(rings,rings[1:]):
        for i in range(8): m.face([a[i-1],a[i],b[i],b[i-1]],outside)
    m.face(rings[0][::-1],front,True)
    m.face(rings[-1],glass,True)

def skin(m, pts, paint, inside=None, out=None, gap=.005):
    """One sheet of metal: painted outside, lined inside. out: a direction pointing outwards."""
    pts = [V(p) for p in pts]; n = sum(((pts[i]-pts[0]).cross(pts[i+1]-pts[0]) for i in range(1, len(pts)-1)), V())
    if out is not None and n.dot(V(out)) < 0: pts.reverse(); n = -n
    m.face(pts, paint)
    if inside: n.normalize(); m.face([p-n*gap for p in pts[::-1]], inside)
def disc(A, crop, cx, cy, r, c, size, axis): 
    """Paint a round part from a picture of its face. axis: the way it points, x or y."""
    return lambda pts, n=None: [A.uv(crop, cx+((c.y-p.y) if axis == 'x' else (p.x-c.x))/size*r, cy-(p.z-c.z)/size*r) for p in pts]
def road_wheel(A, c, r, half, rim, face, tread, axis='x', segs=24):
    """rim: rim size as a part of the tyre. face: (crop, centre x, centre y, radius). tread: (crop, centre x, half width, top, bottom)."""
    m = Mesh(None); c = V(c); d = V((1, 0, 0)) if axis == 'x' else V((0, 1, 0)); w = disc(A, *face, c, r, axis); crop, tx, tw, t0, t1 = tread
    def rubber(pts, n):
        a = [math.atan2((p-c).dot(V((0, 1, 0)) if axis == 'x' else V((1, 0, 0))), p.z-c.z) for p in pts]; b = min(a); a = [q-2*math.pi if q-b > math.pi else q for q in a]; b = min(a); step = (b/(2*math.pi)*8) % 1
        return [A.uv(crop, tx+(p-c).dot(d)/half*tw, t0+(t1-t0)*min(1, step*.66+(q-b)/(2*math.pi)*8)) for p, q in zip(pts, a)]
    sect = [(-half*.8, r*rim), (-half, r*(rim+1)/2), (-half*.86, r*.965), (0, r), (half*.86, r*.965), (half, r*(rim+1)/2), (half*.8, r*rim)]
    for i, q in enumerate(zip(sect, sect[1:])): m.lathe(c, d, q, segs, rubber if i in (2, 3) else w)
    for s in (1, -1): m.lathe(c, d*s, [(half*.8, r*rim), (half*.35, r*rim*.86), (half*.42, r*rim*.42), (half*.72, r*rim*.3), (half*.76, .001)], 16, w)
    return m
def steering_wheel(A, c, crop, cx, cy, r):
    """crop shows the wheel from the driver's place, r is its outer radius in pixels."""
    m = Mesh(None); c = V(c); a = COLUMN.normalized(); up = (V((0, 0, 1))-a*a.z).normalized(); w = up.cross(a); R = WHEEL_RADIUS
    paint = lambda pts, n=None: [A.uv(crop, cx+(p-c).dot(w)/(R+.014)*r, cy-(p-c).dot(up)/(R+.014)*r) for p in pts]
    ring = [[c+a*(.014*math.sin(q))+(up*math.cos(t)+w*math.sin(t))*(R+.014*math.cos(q)) for q in (2*math.pi*k/6 for k in range(6))] for t in (2*math.pi*k/20 for k in range(21))]; m.loft(ring, paint, False)
    for t in (90, 180, 270):
        t = math.radians(t); d = up*math.cos(t)+w*math.sin(t); e = d.cross(a); m.loft([[c+d*q+e*(s*h)+a*(g*.007-(.02 if q < .1 else 0)) for s, g in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for q, h in ((.02, .032), (R*.96, .017))], paint, False)
    m.lathe(c-a*.02, a, [(-.02, .05), (.022, .05), (.028, .038), (.03, .001)], 10, paint); m.tube([c-a*.035, c-a*.30+V((0, 0, -.02))], .024, 6, finish(A, crop, cx-r*.28, cy-r*.16, cx+r*.28, cy+r*.10), False); return m
def seat(m, A, at, w, crop, l, r, back, cushion, height=.56, head=None, lean=.20, depth=.46, gap=.17):
    """at: the hip point. back and cushion: top and bottom pixels of each part. head: the same for a separate headrest.
    gap: room behind the hips for a tail."""
    c = V(at); mid, half = (l+r)/2, (r-l)/2
    cloth = lambda t, b, z0, z1: lambda pts, n: [A.uv(crop, mid+(p.x-c.x)/w*half*.96, t+(z1-p.z)/(z1-z0)*(b-t)) for p in pts]
    def pad(rows, paint):
        fabric = finish(A, crop, l+.16*(r-l), t+.18*(b-t), r-.16*(r-l), b-.18*(b-t), 540)
        def cover(q,n):
            if abs(n.x) > .55 or n.z < -.6 or (n.z > .6 and t != cushion[0]): return fabric(q,n)
            return paint(q,n)
        m.loft([[c+V((q*w*i, y1 if e == 2 else y0+.03*e, z)) for q, e in ((-1, 2), (-1, 1), (-.82, 0), (.82, 0), (1, 1), (1, 2))] for z, y0, y1, i in rows], cover, True, True)
    t, b = cushion; seatpaint = lambda pts, n: [A.uv(crop, mid+(p.x-c.x)/w*half, t+(b-t)*(.55*max(0, min(1, 1-(p.y-c.y+depth-.14)/depth)) if n.z > .6 else .55+.45*max(0, min(1, (c.z-p.z)/.15)))) for p in pts]
    f = -depth+.14; pad(((-.15, f+.03, gap+.04, .95), (-.05, f, gap+.04, 1), (-.012, f+.015, gap+.04, .99), (0, f+.05, gap+.04, .93)), seatpaint)
    t, b = back; pad(((-.03, gap, gap+.12, 1), (height*.5, gap+lean*.5, gap+.10+lean*.5, .98), (height*.93, gap+.01+lean*.93, gap+.08+lean*.93, .88), (height, gap+.03+lean, gap+.07+lean, .78)), cloth(t, b, c.z-.03, c.z+height))
    if head: t, b = head; pad(((height+.012, gap+.015+lean, gap+.09+lean, .46), (height+.09, gap+.01+lean*1.1, gap+.10+lean*1.1, .50), (height+.17, gap+.03+lean*1.2, gap+.09+lean*1.2, .42)), cloth(t, b, c.z+height, c.z+height+.17))
def sockets(root, seat, hub_f, hub_r, wheel, back, half):
    """Named places the game looks for. Two front wheels turn, each on its own pivot. wheel: builds one wheel at a place."""
    tris = 0
    for s, n in ((1, 'L'), (-1, 'R')):
        c = V((s*half, hub_f.y, hub_f.z)); st = pivot('Steering_'+n, c, root); so = pivot('Socket_Wheel_F'+n, c, st); m, M = wheel(c); m.build('Wheel_F'+n, M, pivot('Spin_F'+n, c, so), c); tris += m.tris
        c = V((s*half, hub_r.y, hub_r.z)); so = pivot('Socket_Wheel_R'+n, c, root); m, M = wheel(c); m.build('Wheel_R'+n, M, pivot('Spin_R'+n, c, so), c); tris += m.tris
    pivot('Socket_Seat_Driver', seat, root); pivot('Socket_Seat_Passenger', V((-seat.x, seat.y, seat.z)), root); pivot('Socket_Rear', back, root); return tris
