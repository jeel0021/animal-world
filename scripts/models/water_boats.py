"""Broadside is the front on this sheet. Both boats run along X."""
from prop_views import *


def hull(d):
    fishing = d.name=='FishingBoat'
    # x, half beam, sheer and keel height. The two stems rise above the keel.
    stations = ([(0,4,94,87),(12,19,81,54),(27,35,76,22),(46,44,72,5),
                 (78,52,68,0),(116,56,65,0),(174,58.5,63,0),(228,56,65,0),
                 (270,52,68,0),(304,44,72,6),(323,31,76,24),(337,16,84,61),(348,4,91,85)]
                if fishing else
                [(0,3,45,39),(9,19,38,20),(21,30,35,7),(43,41,33,1),
                 (83,49,32,0),(149,52.5,31,0),(215,49,32,0),(255,41,33,1),
                 (277,30,35,7),(289,19,38,20),(298,3,45,39)])
    def ring(x,r,t,b):
        if fishing and b==0: b=3
        h = t-b
        section = [(.12,0),(.50,.09),(.78,.30),(.94,.64),(.98,.87),
                   (1,.89),(1,1),(.89,1),(.86,.87),(.80,.62),(.65,.37),(.49,.23)]
        return [d.p(x,d.d/2+sign*r*w,b+h*z) for sign in (-1,1)
                for w,z in (section if sign<0 else section[::-1])]
    def wood(pts,q):
        centre = sum(pts,V())/len(pts)
        if q.y*centre.y<0 and q.z<.36:
            return [d.uv("T",.5+p.x/d.k/d.w,.5-p.y/d.k/d.d*.84) for p in pts]
        if q.z>.36:
            return d.project('T',pts)
        if abs(q.x)>.55:
            return d.project('R' if q.x>0 else 'L',pts)
        if q.z<-.975: return d.project('U',pts)
        return d.paint(pts,q)
    sections = [ring(*s) for s in stations]
    d.m.loft(sections,wood)
    # Cross planks rest on the inside slope. The mast passes through the third.
    if fishing:
        oak = d.sample('T',.4,.66)
        for x,r in ((80,47),(137,50),(203,50),(257,47)):
            d.box(x-6,x+6,58.5-r,58.5+r,43,49,
                  lambda p,q: d.paint(p,q) if q.z>.7 else oak(p,q))
        d.bar((201,58.5,12),(201,58.5,194),6,sides=10)
        for z in (66,175,184):
            d.bar((201,58.5,z),(201,58.5,z+5),9,sides=8)
        # The red keel is visible along the bottom and turns up the bow.
        d.box(78,270,55,62,0,6,lambda p,q: d.project("U",p) if q.z<-.8 else d.sample("U",.5,.5)(p,q))
        d.bar((323,58.5,26),(343,58.5,86),5,d.sample('R',.5,.71),6)
        for x in (0,326):
            d.box(x,x+22,51,66,81,91,d.sample('F',.04,.55))
    else:
        for x in (0,289):
            d.box(x,x+9,49,56,38,45,d.sample('T',.015,.49))
        for y in (38,67):
            d.box(44,254,y,y+2,6,8,d.sample('T',.58,.57))


def net(d):
    rope = d.sample('F',.5,.856)
    def pole(pts,q):
        return d.sample('F',.03,.98)(pts,q) if q.z<-.5 else d.paint(pts,q)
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
        d.m.face([a[i-1],b[i-1],b[i],a[i]],weave)


def jetty(d):
    timber = d.sample('F',.32,.18)
    d.box(0,348,0,166,111,126)
    for y in (23,143):
        d.box(6,342,y-9,y+9,96,112)
        for x in (34,174,314):
            d.bar((x,y,0),(x,y,99),12,sides=7)
            for s in (-1,1):
                if 0<x+s*45<348:
                    d.bar((x,y,62),(x+s*40,y,100),6,timber,3)
    d.box(17,331,76,90,94,112)
    for x in (34,174,314):
        d.box(x-7,x+7,23,143,66,80)


BOATS = dict(FishingBoat=(hull,348,117,194,6/348,1500),
             Canoe=(hull,298,105,45,4/298,1500),
             FishingNet=(net,321,21,240,2/321,300),
             Jetty=(jetty,348,166,126,3/348,300))
