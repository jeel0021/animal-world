"""Broadside is the front on this sheet. Both boats run along X."""
from prop_views import *


def canoe(d):
    # Nested closed waterlines, each going round both ends without a cap seam.
    # The rail turns continuously from the painted outer lip into the well.
    plan = [(0,52.5),(2,40),(8,29),(17,20),(30,12),(47,6),(68,3),
            (92,1),(121,0),(149,0),(186,0),(211,1),(235,4),(256,8),
            (272,14),(284,22),(292,32),(297,43),(298,52.5),(296,65),
            (290,76),(281,85),(268,93),(250,99),(229,102),(204,104),
            (176,105),(149,105),(112,105),(86,104),(62,101),(42,97),
            (26,91),(14,83),(6,73),(1,62)]
    def line(length,beam,z):
        return [d.p(149+(x-149)*length,52.5+(y-52.5)*beam,
                    z+max(z-8,0)/24*(4*(abs(x-149)/149)**4+9*(abs(y-52.5)/52.5)**2*min(1,abs(x-149)/88)**2)) for x,y in plan]
    levels = [(.77,.53,0),(.87,.75,2),(.95,.91,10),(.985,.98,20),
              (1,1,26),(1,1,32),(.972,.914,32),(.966,.905,26),
              (.92,.82,15),(.82,.63,7),(.74,.49,6)]
    rings = [line(*level) for level in levels]
    def paint(pts,q):
        if i<2: return d.project('U',pts)
        if q.z>.55: return d.project('T',pts)
        if abs(q.x)>.60:
            key = 'R' if q.x>0 else 'L'
            return [d.uv(key,.5+(1 if key=='R' else -1)*p.y/d.k/117,
                         .92-.54*p.z/d.k/31) for p in pts]
        return d.paint(pts,q)
    def lip(pts,q):
        if q.z>.6:
            return d.strip('T',.32,.014,.68,.052)(pts,q)
        k = ('R' if q.x>0 else 'L') if abs(q.x)>.65 else ('F' if q.y<0 else 'B')
        return d.strip(k,.36,.23,.64,.335)(pts,q)
    for i,(lower,upper) in enumerate(zip(rings,rings[1:])):
        if i in (4,5,6): uv = lip
        elif i>=7: uv = lambda p,q: d.project('T',p)
        else: uv = paint
        d.m.loft([lower,upper],uv,caps=False)
    d.m.face(rings[0][::-1],lambda p,q:d.project('U',p),True)
    d.m.face(rings[-1],lambda p,q:d.project('T',p),True)


def hull(d):
    # Each waterline turns around the stem and runs across the flat transom.
    # The lower lines draw in beneath the bow so that no course pinches out.
    plan = [(14,23),(25,18),(39,14),(61,9),(85,5),(116,2),(150,0),(176,0),
            (215,1),(250,5),(279,11),(301,19),(320,30),(334,44),(342,58.5),
            (334,73),(320,87),(301,98),(279,106),(250,112),(215,116),(176,117),
            (150,117),(116,115),(85,112),(61,108),(39,103),(25,99),(14,94),
            (14,76),(14,58.5),(14,41)]
    # Stern x, stem x, beam fraction, centre height, sheer at either end.
    profiles = [(42,307,.27,3,0),(32,316,.57,8,1),(25,324,.75,16,2),
                (21,330,.90,31,6),(17,336,.97,51,11),(14,341,1,56,13),
                (13,342,1,66,15),(19,336,.91,66,15),(21,333,.90,56,13),
                (27,322,.82,34,6),(39,310,.65,18,2),(55,295,.47,15,0)]
    def line(left,right,beam,z,rise):
        return [d.p(left+(right-left)*(x-14)/328,58.5+(y-58.5)*beam,
                    z+rise*(abs(x-174)/168)**2*(1.28 if x>174 else .78))
                for x,y in plan]
    rings = [line(*row) for row in profiles]
    def plank(pts,q):
        # Sample corresponding plank boundaries in the four side drawings.
        key = 'L' if j>=28 else 'R' if 12<=j<16 else 'F' if j<12 else 'B'
        def uv(n,h):
            x,y = plan[n]
            if key in 'FB':
                u = np.interp(x,[14,61,116,176,250,320],
                               [40,66,116,176,247,302] if key=='F' else [305,279,232,172,101,44])
                top = np.interp(u,[40,84,139,174,250,305],
                                 [113,118,124,126,125,119] if key=='F' else [117,124,126,128,125,119])
                v = [188,181,175,top+39,top+17,top+12,top+3][h]
                return d.uv(key,u/348,v/194)
            if key=='L':
                u = 58.5-(y-58.5)*profiles[h][2]
                v = [188,180,172,155,133,128,119][h]
            else:
                side = -1 if j<14 else 1
                u = 58.5+side*(9+abs(y-58.5)*1.38*profiles[h][2])
                v = [187,180,173,151,129,122,113][h]+abs(y-58.5)*.24
            return d.uv(key,u/117,v/194)
        return [uv(j,i),uv(k,i),uv(k,i+1),uv(j,i+1)]
    for i,(low,high) in enumerate(zip(rings,rings[1:])):
        for j in range(len(plan)):
            k = (j+1)%len(plan)
            if i<2:
                # Stay inside the blue bottom planks at the approach to the keel.
                paint = lambda pts,q:[d.uv('U',.5-p.x/d.k/400,.5-p.y/d.k/146) for p in pts]
            elif i<6: paint = plank
            elif i==6: paint = d.strip('T',.30,.016,.70,.052)
            elif i==7: paint = d.strip('T',.28,.072,.72,.108)
            else: paint = lambda pts,q:[d.uv('T',.5+p.x/d.k/395,.5-p.y/d.k/139) for p in pts]
            d.m.face([low[j],low[k],high[k],high[j]],paint)
    d.m.face(rings[0][::-1],lambda p,q:d.project('U',p),True)
    d.m.face(rings[-1],lambda p,q:d.project('T',p),True)
    oak = d.strip('T',.32,.24,.41,.76)
    for x,r in ((80,47),(137,50),(203,50),(257,47)):
        d.box(x-6,x+6,58.5-r,58.5+r,43,49,
              lambda p,q: d.paint(p,q) if q.z>.7 else oak(p,q))
    d.bar((201,58.5,14),(201,58.5,194),6,sides=10)
    for z in (66,175,184):
        d.bar((201,58.5,z),(201,58.5,z+5),9,sides=8)
    # Curved stem and stern timbers run into a continuous red keel.
    path = [(2,80),(13,77),(17,57),(21,32),(26,16),(33,8),(42,3),
            (307,3),(316,8),(324,17),(330,38),(336,65),(342,85),(345,91)]
    def keel(pts,q):
        if q.z<-.65: return d.project('U',pts)
        if abs(q.x)>.6: return d.strip('R',.48,.56,.52,.96)(pts,q)
        return d.strip('U',.16,.48,.84,.52)(pts,q)
    d.m.tube([d.p(x,58.5,z) for x,z in path],3*d.k,6,keel)
    lo,hi = min(p.x for p in d.m.v),max(p.x for p in d.m.v)
    base = min(p.z for p in d.m.v)
    for p in d.m.v:
        p.x = ((p.x-lo)/(hi-lo)-.5)*d.w*d.k
        p.z -= base


def net(d):
    rope = d.strip('F',.09,.852,.91,.861)
    def pole(pts,q):
        return d.strip('F',.015,.66,.046,.972)(pts,q) if q.z<-.5 else d.paint(pts,q)
    for x in (10,311):
        d.bar((x,10.5,0),(x,10.5,240),10,pole,8)
        for z in (34,103,196):
            d.bar((x,10.5,z),(x,10.5,z+8),10.5,rope,6)
    d.bar((10,10,35),(311,10,35),2,rope)
    for i in range(5):
        a,b = 10+i*60.2,10+(i+1)*60.2
        height = lambda x: 184+13*((x-160.5)/150.5)**2
        d.bar((a,10,height(a)),(b,10,height(b)),2,rope)
    # The two diagonal families cross at the rope centre. Clip each strand
    # to the posts and to the sagging upper cord so the holes remain open.
    for slope in (-1.18,1.18):
        for n in range(-8,23):
            x0 = 10+n*20
            low,high = sorted(((10-x0)*slope+35,(311-x0)*slope+35))
            low,high = max(low,35),min(high,197)
            if high<=low: continue
            for _ in range(5):
                high = min(high if high<184 else 197, height(x0+(high-35)/slope),
                           max((10-x0)*slope+35,(311-x0)*slope+35))
            if high-low<2: continue
            a,b = [(x0+(z-35)/slope,10.5,z) for z in (low,high)]
            d.bar(a,b,.94,rope,3)


def jetty(d):
    timber = d.strip('U',.11,.15,.89,.23)
    d.box(0,348,0,166,111,126)
    for y in (23,143):
        d.box(6,342,y-9,y+9,96,112)
        for x in (34,174,314):
            d.bar((x,y,0),(x,y,99),12,sides=7)
            for s in (-1,1):
                if 0<x+s*45<348:
                    d.bar((x,y,62),(x+s*40,y,100),6,timber,3)
    for x in (34,174,314):
        d.box(x-7,x+7,23,143,66,80)


BOATS = dict(FishingBoat=(hull,348,117,194,6/348,1100),
             Canoe=(canoe,298,105,45,4/298,800),
             FishingNet=(net,321,21,240,2/321,1200),
             Jetty=(jetty,348,166,126,3/348,300))
