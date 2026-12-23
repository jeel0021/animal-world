"""blender -b --factory-startup -P scripts/models/cricket_props.py -- [Wicket ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_views import *


def wicket(d):
    for x in (13,74,135):
        d.bar((x,15,0),(x,15,387),13,sides=12)
    for x in (5,75):
        def bail(pts,q):
            if q.z>.6: return [d.uv('T', .5+p.x/d.k/148, .5-p.y/d.k/70) for p in pts]
            if q.z<-.6: return d.sample('U',.5,.5)(pts,q)
            return d.paint(pts,q)
        d.m.lathe(d.p(x,15,390), (1,0,0),
                  [(a*d.k,r*d.k) for a,r in ((0,5),(13,5),(16,9),(52,9),(55,5),(68,5))],
                  5, paint=bail, caps=True)


def screen(d):
    steel = d.sample('B',.47,.406)
    d.box(18,329,43,55,47,220,lambda p,q: d.paint(p,q) if abs(q.y)>.5 or q.z>.5 else steel(p,q))
    for x in (16,331):
        d.box(x-6,x+6,9,91,16,23)
        d.box(x-6,x+6,42,56,19,220)
        for y in (10,90):
            d.bar((x-16,y,10),(x+16,y,10),10,sides=12)
        for y in (12,88):
            d.bar((x,y,22),(x,49,51),2,steel)
        d.bar((x,49,22),(x+(49 if x<100 else -49),49,48),2,steel)
    d.box(16,331,46,52,17,23,steel)
    for x in (21,326):
        d.bar((x,56,48),(347-x,56,209),4,steel)


def board(d):
    rail = d.sample("B",.73,.48)
    trim = d.sample("T",.5,.69)
    d.box(15,333,32,58,72,258)
    d.box(12,336,27,64,68,76,lambda p,q: d.paint(p,q) if q.z<-.8 else trim(p,q))
    d.section(0,348,[(0,255),(62,259),(62,267),(0,263)],lambda p,q: d.paint(p,q) if q.z>.8 else trim(p,q))
    d.box(10,338,58,105,78,87,lambda p,q: d.paint(p,q) if q.z>.8 else trim(p,q))
    for x in (46,302):
        d.box(x-17,x+17,30,60,0,69)
        d.bar((x,56,51),(x,87,80),3,rail)
    for x in (24,121,227,324):
        d.box(x-4,x+4,57,63,86,259,trim)
    for x in (19,95,174,253,329):
        d.bar((x,103,85),(x,103,139),1.8,rail)
    for z in (110,137):
        d.bar((18,103,z),(330,103,z),1.8,rail)
        for x in (19,329):
            d.bar((x,103,z),(x,58,z),1.8,rail)
    for x in (65,88):
        d.bar((x,104,0),(x,104,86),1.6,rail)
    for z in range(9,81,11):
        d.bar((65,104,z),(88,104,z),1.3,rail)


def mast(d):
    strut = d.sample('B',.33,.16)
    d.box(0,138,15,23,375,471,lambda p,q: d.paint(p,q) if abs(q.y)>.7 else strut(p,q))
    def housing(pts,q):
        if abs(q.y)>.7:
            key = 'F' if q.y<0 else 'B'
            return [d.uv(key, .5+(-1 if q.y>0 else 1)*p.x/d.k/143,
                         (471-p.z/d.k)*.96/471+.004) for p in pts]
        if q.z<-.7: return d.sample("U",.5-(x-69)/145,.51)(pts,q)
        if q.z>.7:
            return [d.uv("T" if q.z>0 else "U", .5+(x-69)/138+(p.x/d.k-x+69)/215,
                         .89-(p.y/d.k+39.5)*.005) for p in pts]
        return [d.uv('R' if q.x>0 else 'L', .06+(p.y/d.k+39.5)*.007 if q.x>0 else .94-(p.y/d.k+39.5)*.007,
                     (471-p.z/d.k)*.96/471+.004) for p in pts]
    for x in range(15,124,27):
        for z in (388,411,434,457):
            d.bar((x,0,z),(x,27,z),11,housing,sides=6)
    def leg(i, z):
        r = 25-12*z/375
        return (69+(-1,1,1,-1)[i]*r, 44+(-1,-1,1,1)[i]*r, z)
    for i in range(4):
        x,y,_ = leg(i,0)
        d.box(x-10,x+10,y-10,y+10,0,14,lambda p,q: d.paint(p,q) if abs(q.y)>.7 else d.sample("U",.26,.87)(p,q))
        d.bar(leg(i,13),leg(i,383),3,strut)
        for j in range(8):
            z = 14+45*j
            a,b = (i,(i+1)%4) if j%2 else ((i+1)%4,i)
            d.bar(leg(a,z),leg(b,z+45),1.9,strut,3)
            if i==0: d.bar(leg(b,z),leg(a,z+45),1.9,strut,3)
            d.bar(leg(a,z),leg(b,z),1.5,strut,3)
    for z in range(36,365,45):
        d.bar(leg(2,z),leg(3,z),1.2,strut,3)
    for i in (2,3):
        d.bar(leg(i,329),(128 if i==2 else 10,22,378),2,strut)
    d.box(54,84,22,60,368,386,strut)


ITEMS = [('Wicket',wicket,148,30,399,.71/399,250),
         ('SightScreen',screen,347,100,220,6/347,500),
         ('Scoreboard',board,348,107,267,8/348,900),
         ('FloodlightMast',mast,138,79,471,34/471,1200)]
for i,(name,draw,w,depth,h,k,budget) in enumerate(ITEMS):
    if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:] and name not in sys.argv: continue
    start()
    crops, masks = {}, {}
    for key,(rgb,mask) in views('cricket_props',i):
        crops[name+key] = (rgb,0,0,mask.shape[1],mask.shape[0],1)
        masks[name+key] = mask
    atlas = Atlas(crops,1024,masks=masks)
    mesh = Mesh(None)
    draw(Drawing(mesh,atlas,name,w,depth,h,k))
    ob = mesh.build(name,material(name,atlas,metal=.3))
    bpy.context.view_layer.update()
    print('PROP',name,mesh.tris,tuple(round(x,4) for x in ob.dimensions))
    assert mesh.tris <= budget
    save(name,'island_props')
