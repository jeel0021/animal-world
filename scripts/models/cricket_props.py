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
            if q.z<-.6: return d.strip('U',.424,.26,.58,.73)(pts,q)
            return d.paint(pts,q)
        d.m.lathe(d.p(x,15,390), (1,0,0),
                  [(a*d.k,r*d.k) for a,r in ((0,5),(13,5),(16,9),(52,9),(55,5),(68,5))],
                  5, paint=bail, caps=True)


def screen(d):
    steel = d.strip('T',.06,.45,.94,.58)
    d.box(18,329,43,55,47,220,lambda p,q: d.paint(p,q) if abs(q.y)>.5 or q.z>.5 else steel(p,q))
    for x in (16,331):
        d.box(x-6,x+6,9,91,16,23,steel)
        d.box(x-6,x+6,42,56,19,220,lambda p,q: steel(p,q) if abs(q.z)>.6 else d.paint(p,q))
        for y in (10,90):
            d.bar((x-16,y,10),(x+16,y,10),10,sides=12)
        for y in (12,88):
            d.bar((x,y,21),(x,49,51),3,steel)
        d.bar((x,49,21),(x+(49 if x<100 else -49),49,50),3,steel)
        d.bar((x,37,20),(x+(56 if x<100 else -56),63,20),3,steel)
    for y in (37,63):
        d.box(12,335,y-3,y+3,16,23,steel)
    d.box(166,181,34,66,16,23,steel)
    d.box(15,332,41,57,46,53,steel)
    d.box(15,332,41,57,213,220,steel)
    for x in (21,326):
        d.bar((x,56,48),(347-x,56,209),4,steel)


def board(d):
    rail = d.strip("T",.06,.49,.94,.93)
    trim = d.strip("T",.07,.50,.93,.95)
    d.box(15,333,32,58,72,258)
    d.box(12,336,27,64,68,76,lambda p,q: d.paint(p,q) if q.z<-.8 else trim(p,q))
    d.section(0,348,[(0,255),(62,259),(62,267),(0,263)],lambda p,q: d.paint(p,q) if q.z>.8 else trim(p,q))
    # Grating is visible on both faces, with deeper rolled edges and joists.
    def grating(pts,q):
        if abs(q.z)<.8: return trim(pts,q)
        return [d.uv("T" if q.z>0 else "U",.5+(1 if q.z>0 else -1)*p.x/d.k/351,
                     (.38 if q.z>0 else .34)-(p.y/d.k-4.5)*.0053) for p in pts]
    d.box(11,337,58,104,83,87,grating)
    for y in (59,102):
        d.box(10,338,y-2,y+2,77,86,trim)
    for x in (14,46,121,174,227,302,334):
        d.box(x-2,x+2,58,104,78,84,trim)
    d.box(22,326,57,62,178,183,trim)
    for x in (46,302):
        d.box(x-17,x+17,30,60,0,69)
        d.bar((x,56,51),(x,87,80),3,rail)
    for x in (24,121,227,324):
        d.box(x-4,x+4,57,63,86,259,trim)
    for x in (19,95,174,253,329):
        d.bar((x,103,85),(x,103,139),1.8,rail)
    for z in (110,137):
        for a,b in ((18,64),(89,330)):
            d.bar((a,103,z),(b,103,z),1.8,rail)
        for x in (19,329):
            d.bar((x,103,z),(x,58,z),1.8,rail)
    for x in (65,88):
        d.bar((x,104,0),(x,104,138),1.6,rail)
    for z in range(9,81,11):
        d.bar((65,104,z),(88,104,z),1.3,rail)


def mast(d):
    strut = d.strip('G',.02,.05,.98,.95)
    concrete = d.strip('U',.21,.73,.30,.89)
    d.box(0,138,20,24,375,471,lambda p,q: d.paint(p,q) if abs(q.y)>.7 else strut(p,q))
    def housing(pts,q):
        if abs(q.y)>.96:
            key = 'F' if q.y<0 else 'B'
            return [d.uv(key, .5+(-1 if q.y>0 else 1)*(x-69+(p.x/d.k-x+69)*.88)/138,
                         (471-z+(z-p.z/d.k)*.88)/471) for p in pts]
        if q.z<-.55: return d.strip("U",.39,.43,.60,.59)(pts,q)
        if q.z>.55:
            return [d.uv("T", .5+(x-69)/138+(p.x/d.k-x+69)/160,
                         .98-(p.y/d.k+39.5)*.010) for p in pts]
        return (d.strip('R',.06,.020,.24,.042) if q.x>0 else
                d.strip('L',.76,.020,.94,.042))(pts,q)
    for x in range(15,124,27):
        for z in (388,411,434,457):
            # Flared reflectors taper toward the equipment at the rear.
            if z==457:
                d.m.lathe(d.p(x,0,z),(0,1,0),[(a*d.k,r*d.k) for a,r in
                          ((0,6),(7,13),(17,13),(25,6))],6,housing,True)
            else:
                d.bar((x,4,z),(x,22,z),10,housing,sides=6)
    def leg(i, z):
        r = 25-12*z/375
        return (69+(-1,1,1,-1)[i]*r, 44+(-1,-1,1,1)[i]*r, z)
    for i in range(4):
        x,y,_ = leg(i,0)
        d.box(x-10,x+10,y-10,y+10,0,14,concrete)
        d.bar(leg(i,13),leg(i,383),3,strut)
        for j in range(6):
            z = 14+60*j
            a,b = (i,(i+1)%4) if j%2 else ((i+1)%4,i)
            if i!=2: d.bar(leg(a,z),leg(b,z+60),1.9,strut,3)
            if i==0: d.bar(leg(b,z),leg(a,z+60),1.9,strut,3)
            if i==0 or j%2: d.bar(leg(a,z),leg(b,z),1.5,strut,3)
    for x in (59,79):
        d.bar((x,77,0),(x,77,352),1.5,strut,3)
        for z in (74,194,314):
            d.bar((x,77,z),(x,leg(2,z)[1],z),1.5,strut,3)
    for z in range(12,353,20):
        d.bar((59,77,z),(79,77,z),1.3,strut,3)
    for i in (2,3):
        d.bar(leg(i,329),(128 if i==2 else 10,22,378),2,strut)
    d.box(54,84,21,61,362,385,lambda p,q: d.project('B',p) if q.y>.8 else strut(p,q))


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
    if name=='FloodlightMast':
        # Sample the long galvanized edge strip on the same sheet.
        rgb,mask = dict(views('cricket_props',2))['T']
        rgb,mask = rgb[73:91,18:-18],mask[73:91,18:-18]
        crops[name+'G'] = (rgb,0,0,mask.shape[1],mask.shape[0],1)
        masks[name+'G'] = mask
    atlas = Atlas(crops,1024,masks=masks)
    mesh = Mesh(None)
    draw(Drawing(mesh,atlas,name,w,depth,h,k))
    ob = mesh.build(name,material(name,atlas,metal=.3))
    bpy.context.view_layer.update()
    print('PROP',name,mesh.tris,tuple(round(x,4) for x in ob.dimensions))
    assert mesh.tris <= budget
    save(name,'island_props')
