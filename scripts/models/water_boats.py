"""Broadside is the front on this sheet. Both boats run along X."""
from prop_views import *


def hull(d):
    fish = d.name=='FishingBoat'
    # Stations give longitudinal position, half beam, rail and keel heights.
    if fish:
        stations = [(13,35,75,20),(20,38,74,13),(31,41,73,8),
                    (46,45,72,6),(68,51,69,3),(103,56,66,3),(140,58,64,3),
                    (174,58.5,63,3),(214,58,64,3),(252,55,66,3),(283,51,69,3),
                    (304,44,72,6),(319,36,76,15),(330,25,80,33),(338,15,84,62),(343,6,88,81)]
    else:
        stations = [(0,8,32,29),(2,15,33,25),(6,24,35,18),(12,34,38,10),
                    (21,42,42,5),(34,47,45,2),(52,50,40,0),(82,51,34,0),
                    (115,52,31,0),(149,52.5,31,0),(183,52,31,0),(216,51,34,0),
                    (246,50,40,0),(264,47,45,2),(277,42,41,6),(286,34,38,11),
                    (292,24,35,18),(296,15,33,25),(298,8,32,29)]
    # Follow the same plank at every station. A chine never switches projection
    # midway down the hull, even when a curved face points toward the keel.
    profile = [(.10,0),(.44,.055),(.70,.19),(.86,.39),(.95,.65),
               (1,.88),(1,1),(.90,1),(.84,.63),(.69,.37),(.49,.23)]
    if not fish: profile.pop(4)
    count = len(profile)
    def ring(x,r,t,b):
        def point(w,z,sign):
            u = x+max(0,1-x/46)*13*(1-z) if fish else x
            # The sheer rises at the gunwale, leaving the centre of each end low.
            rail = t if fish else 31+(t-31)*w*w
            return d.p(u,d.d/2+sign*r*w,b+(rail-b)*z)
        return [point(w,z,sign) for sign in (-1,1) for w,z in (profile if sign<0 else profile[::-1])]
    rings = [ring(*s) for s in stations]
    def inner(pts,q):
        # Stay within the timber beyond the red stem fittings at either tip.
        return [d.uv('T',.5+p.x/d.k/d.w*(.94 if fish else .93),
                     .5-p.y/d.k/d.d*.82) for p in pts]
    for idx,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(2*count):
            j = (i+1)%(2*count)
            band = min(i,2*count-2-i)
            end = 3 if fish else 5
            if (0 if not fish else 1)<=band<count-5 and (idx<end or idx>=len(rings)-1-end):
                key='L' if idx<end else 'R'
            elif band<=0: key='U'
            elif band<count-5: key='F' if i<count else 'B'
            else: key='T'
            uv = inner if band>=count-4 else lambda pts,q: d.project(key,pts)
            if band==count-4:
                uv = d.strip('T',.22,.37,.37,.58)
            d.m.face([a[i],b[i],b[j],a[j]],uv)
    for ring_,key in ((rings[0],'L'),(rings[-1][::-1],'R')):
        d.m.face(ring_,lambda pts,q:d.project(key,pts),True)
    # Close the rising floor into each stem, up to the inner edge of the rail.
    for end,start,key in ([(rings[0],True,'L'),(rings[-1],False,'R')] if fish else []):
        cut = count-4
        inside = end[cut:-cut]
        if start: inside=inside[::-1]
        d.m.loft([inside,[p+V((d.k if start else -d.k,0,0)) for p in inside]],
                 lambda p,q: d.project(key,p) if abs(q.x)>.75 else inner(p,q))
    if fish:
        oak = d.strip('T',.32,.24,.41,.76)
        for x,r in ((80,47),(137,50),(203,50),(257,47)):
            d.box(x-6,x+6,58.5-r,58.5+r,43,49,
                  lambda p,q: d.paint(p,q) if q.z>.7 else oak(p,q))
        d.bar((201,58.5,12),(201,58.5,194),6,sides=10)
        for z in (66,175,184):
            d.bar((201,58.5,z),(201,58.5,z+5),9,sides=8)
        # Curved stem and stern timbers run into a continuous red keel.
        path = [(2,81),(13,76),(18,57),(22,32),(30,13),(48,6),(69,3),
                (283,3),(303,6),(316,15),(327,34),(335,60),(341,81),(345,91)]
        def keel(pts,q):
            if q.z<-.65: return d.project('U',pts)
            if abs(q.x)>.6: return d.project('R' if q.x>0 else 'L',pts)
            return d.strip('U',.16,.48,.84,.52)(pts,q)
        d.m.tube([d.p(x,58.5,z) for x,z in path],3*d.k,6,keel)
    else:
        for x in (0,295):
            d.box(x,x+3,46,59,30,32,d.strip('T',.35,.007,.65,.06))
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
    # Thin knotted mesh, one open-weave image on each face between the ropes.
    faces = []
    for y,key in ((9.5,'F'),(10.5,'B')):
        pts = [d.p(x,y,z) for x,z in ((15,35),(306,35),(306,199),(15,199))]
        def weave(ps,q):
            x,y,sx,sy,l,t,w,h = d.a.at[d.name+key]
            return [((x+(.5+(1 if key=='F' else -1)*p.x/d.k/d.w)*w*sx)/d.a.size,
                     1-(y+(1-p.z/d.k/d.h)*h*sy)/d.a.size) for p in ps]
        d.m.face(pts if key=='F' else pts[::-1],weave)
        faces.append(pts)
    # Close the sheet edges with the same cutout as the weave.
    a,b = faces
    for i in range(4):
        d.m.face([a[i-1],b[i-1],b[i],a[i]],rope)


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
             Canoe=(hull,298,105,45,4/298,800),
             FishingNet=(net,321,21,240,2/321,300),
             Jetty=(jetty,348,166,126,3/348,300))
