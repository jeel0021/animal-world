"""Lookout furniture, garden wall and tea basket on the hill sheet."""
from prop_views import *


def bench(d):
    iron = d.strip('F',.039,.66,.061,.91)
    oak = d.strip('F',.12,.31,.88,.39)
    # Seat slats and reclined backrest, with a clear finger gap between slats.
    for a,b in ((0,26),(28,53),(55,80),(82,107)):
        d.box(24,323,a,b,78,91,lambda p,q: d.paint(p,q) if abs(q.z)>.7 or a==0 else oak(p,q))
    for y,z in ((108,134),(119,166),(128,198)):
        d.section(23,324,[(y,z),(y+13,z),(y+19,z+24),(y+6,z+24)],
                  lambda p,q: d.paint(p,q) if abs(q.y)>.7 else oak(p,q))
    for x in (18,329):
        for y in (20,125):
            d.box(x-18,x+18,y-16,y+16,0,12,bevel=3)
        d.section(x-9,x+9,[(10,10),(28,10),(32,34),(42,50),(56,58),(72,61),
                           (89,58),(102,50),(112,34),(117,10),(136,10),
                           (130,47),(133,82),(13,82),(16,47)])
        d.section(x-7,x+7,[(109,75),(122,75),(156,224),(143,226)])
        d.section(x-10,x+10,[(10,122),(14,134),(24,142),(42,144),(105,141),
                              (119,144),(120,132),(106,128),(31,132),(22,129),(17,120)],
                  lambda p,q: oak(p,q) if abs(q.z)>.7 else d.paint(p,q))
        # Cast scrolls on the inner and outer faces of the arm support.
        for y,sign in ((38,1),(91,-1)):
            path = [(y,81),(y+14*sign,89),(y+19*sign,103)]
            for i in range(17):
                angle = i*math.pi/8
                r = 19-i*.94
                path.append((y+sign*r*math.cos(angle),110+r*math.sin(angle)))
            d.m.tube([d.p(x,u,z) for u,z in path],3.5*d.k,4,iron)
        for y in (30,112):
            d.bar((x-10,y,61),(x+10,y,61),5,sides=8)


def telescope(d):
    # Control housing and revolving column share the same bearing centre.
    bronze = d.strip('R',.018,.024,.045,.141)
    d.box(5,94,93,182,0,20,bevel=4)
    for x in (17,82):
        for y in (104,171):
            d.bar((x,y,19),(x,y,25),5,sides=6)
    def column(pts,q):
        return bronze(pts,q) if abs(q.z)>.65 else d.paint(pts,q)
    profile = [(18,28),(35,25),(41,20),(250,20),(255,24),(266,23),(270,16),(302,16)]
    d.m.lathe(d.p(49.5,137,0),(0,0,1),[(z*d.k,r*d.k) for z,r in profile],16,column,True)
    d.box(34,65,101,126,176,240,bevel=3)
    d.bar((0,137,304),(99,137,304),11,sides=12)
    for x in (9,72):
        d.bar((x,137,304),(x+18,137,304),18,sides=12)
    # Wide objective and the stepped eyepiece have distinct end photographs.
    barrel = [(0,32),(11,32),(13,26),(49,21),(50,23),(59,23),
              (60,20),(100,18),(101,20),(111,20),(112,17),(188,15),
              (190,18),(199,18),(200,10),(219,10)]
    def tube(pts,q):
        if abs(q.y)>.9:
            if q.y<0: return [d.uv("F",.5+p.x/d.k/92,.103+(309-p.z/d.k)/315) for p in pts]
            return [d.uv('B',.5-p.x/d.k/99,(341-p.z/d.k)/341) for p in pts]
        return d.paint(pts,q)
    d.m.lathe(d.p(49.5,0,309),(0,1,0),[(y*d.k,r*d.k) for y,r in barrel],16,tube,True)


def wall(d):
    stone = d.strip('F',.05,.18,.95,.46)
    def blocks(pts,q):
        if q.z<-.7: return d.strip('B',.08,.74,.92,.96)(pts,q)
        if q.y<-.8 and max(p.z for p in pts)<90*d.k: return stone(pts,q)
        return d.paint(pts,q)
    d.box(7,340,56,128,0,81,blocks,4)
    d.box(7,340,56,128,80,145,blocks,4)
    for a,b in zip((0,66,118,161,209,244),(66,118,161,209,244,347)):
        d.box(a,b,47,133,142,166,blocks,3 if a==0 or b==347 else 0)
    # Flower beds taper into the stonework, with separate side and overhead paint.
    for x,w,h in ((62,58,80),(123,38,44),(210,57,67),(291,55,78)):
        rings=[]
        for z,r in ((0,1),(.35,.98),(.69,.85),(.91,.59),(1,.24)):
            rings.append([d.p(x+u*r*w,33+v*r*33,h*z) for u,v in
                          ((-.99,-.25),(-.72,-.74),(-.28,-1),(.44,-.87),(.92,-.46),(1,.45),(.66,1),(-1,1))])
        d.m.loft(rings,lambda p,q: d.strip('F',.12,.81,.34,.96)(p,q) if q.z<-.7 else d.paint(p,q))


def tea(d):
    def ring(r,z):
        return [d.p(111+r*math.cos(t),83+r*math.sin(t),z+(r*.08*math.sin(t) if z>10 else 0))
                for t in (2*math.pi*i/24 for i in range(24))]
    # Woven bottom, sloped sides and a rolled lip surround a mound of leaves.
    d.m.loft([ring(r,z) for r,z in ((54,0),(59,10),(77,152),(83,156),
              (83,175),(71,176),(49,203),(9,219.28))])
    braid = d.strip('F',.324,.40,.69,.57)
    for sign in (-1,1):
        path = [d.p(111+sign*x,y,z) for x,y,z in
                ((74,83,159),(88,90,152),(95,95,137),(105,110,81),(106,115,62),(105,118,43),(101,119,31),
                 (95,117,25),(87,113,22),(76,108,26),(68,102,34),(57,89,53))]
        d.m.tube(path,5*d.k,6,braid)


HILL = dict(ViewBench=(bench,347,156,226,1.5/347,1200),
            Telescope=(telescope,99,219,341,1.5/341,1200),
            StoneWall=(wall,347,133,166,2/347,1200),
            TeaBasket=(tea,222,166,220,.6/220,1200))
