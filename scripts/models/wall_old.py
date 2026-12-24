"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/wall_old.py

Wall elevations in centimetres. Measure from left, front and bottom, then
translate the centre of the rear attachment to the origin for placement.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import (Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot,
                      save, start, _alpha_px, _apply_alpha)


class Fixture(Drawing):
    def __init__(self, atlas, name, width, depth, height):
        super().__init__(Mesh(None), atlas, name, width, depth, height, .01)
        self.m.edge = .15

    def uv(self, key, x, y):
        return _alpha_px(self.a, self.name+key, x, y)

    def paint(self, pts, q):
        if q.z < -.71:
            return [self.uv('U', .5+p.x/.01/self.w, .5+p.y/.01/self.d) for p in pts]
        return super().paint(pts,q)

    def rod(self, stations, radius, paint=None, sides=4):
        self.m.tube([self.p(*p) for p in stations], radius*.01, sides, paint)

    def turn(self, x, y, profile, sides, paint=None):
        self.m.lathe(self.p(x,y,0), (0,0,1), [(z*.01,r*.01) for z,r in profile],
                     sides, paint, True)

    def screen(self, x, X, y, Y, z, Z, trim=None):
        # Separate cutout crops retain the gaps without perforating solid trim.
        def paint(pts,q):
            if abs(q.y)>.9:
                return self.project('Fa' if q.y<0 else 'Ba',pts)
            if trim:
                return trim(pts,q)
            # Fold the silhouette over the edge. A solid strip would leave a
            # rectangular border around the gaps in foliage, wire and fabric.
            uv = []
            for p in pts:
                u,v = p.x/.01+self.w/2,p.z/.01
                t = (p.y/.01+self.d/2-y)/(Y-y)
                u -= q.x*t*min(1.5,(X-x)/4)
                v -= q.z*t*min(1.5,(Z-z)/4)
                uv.append(self.uv('Fa',u/self.w,1-v/self.h))
            return uv
        self.box(x,X,y,Y,z,Z,paint)

    def project(self, key, pts):
        if key in ('Fa','Ba'):
            return [self.uv(key,.5+(1 if key=='Fa' else -1)*p.x/.01/self.w,
                            1-p.z/.01/self.h) for p in pts]
        return super().project(key,pts)


def awning(d):
    iron = d.strip('R',.94,.12,.99,.87)
    for x in (9,231):
        d.box(x-4,x+4,109,116,0,96,iron)
        d.bar((x,113,9),(x,42,41),3,iron)
        d.bar((x,112,41),(x,3,41),3,iron)
    def canvas(pts,q):
        if q.z>.6:
            return [d.uv('T',.046+.908*(.5+p.x/2.4),.05+.86*(.5-p.y/1.16)) for p in pts]
        return d.paint(pts,q)
    d.section(0,240,[(0,39),(113,87),(113,91),(0,44)],canvas)
    # Twelve alternating scallops, with a continuous hem.
    d.screen(0,240,0,3,20,44)


def sign(d):
    iron = d.strip('F',.13,.242,.86,.29)
    d.box(37,58,35,40,68,90)
    d.rod([(47.5,38,80),(47.5,10,80),(47.5,7,67)],2.5,iron)
    d.bar((0,7,67),(95,7,67),3,iron,6)
    for x in (21,74):
        d.screen(x-3,x+3,5,8,40,67,iron)
    d.box(6,89,0,9,0,42,bevel=2)
    d.rod([(47.5,36,72),(47.5,27,64),(47.5,19,80)],1.5,iron)


def lamp(d):
    brass = d.strip('F',.36,.232,.67,.30)
    d.box(8,16,32,36,14,48,d.strip('B',.37,.35,.61,.72))
    d.rod([(12,34,40),(12,31,55),(12,23,61),(12,13,60),(12,12,49)],1.6,brass)
    def glass(pts,q):
        if q.y>.6:
            return d.project('L' if q.x<0 else 'R',pts)
        return d.paint(pts,q)
    d.turn(12,12,[(0,1),(6,3),(11,7),(33,12),(36,12),(43,6),(46,3),(51,2)],6,glass)


def air(d):
    steel = d.strip('R',.896,.11,.963,.85)
    for x in (13,73):
        d.box(x-3,x+3,34,38,0,74,steel)
        d.box(x-3,x+3,1,37,14,18,steel)
        d.bar((x,35,3),(x,6,16),1.7,steel)
    def case(pts,q):
        if q.z<-.9:
            return d.strip('U',.23,.046,.68,.29)(pts,q)
        return d.paint(pts,q)
    d.box(0,83,0,35,18,74,case,2)
    d.rod([(81,30,46),(91,30,43),(92,29,22),(89,22,17),(80,22,17)],3,
          d.strip('F',.94,.43,.983,.72),4)


def wash(d):
    iron = d.strip('F',.11,.1,.88,.15)
    for x in (6,184):
        d.box(x-5,x+5,10,17,0,104,iron)
        for z in (9,91):
            d.bar((x,15,z),(x,22,z),5,iron,3)
    for z in (8,90):
        d.box(5,185,10,15,z-3,z+3,iron)
    d.screen(11,179,11,13,10,87)
    for x,X,z in [(18,72,19),(79,119,25),(131,167,24)]:
        d.screen(x,X,6,11,z,91)


def flowers(d):
    wicker = d.strip('F',.19,.48,.42,.64)
    for x in (4,58):
        d.box(x-3,x+3,28,34,29,42,wicker)
    # Elliptical half rings, cut flush against the wall.
    rings = []
    for z,r in [(9,8),(16,19),(32,27),(36,27),(43,22),(51,12)]:
        rings.append([d.p(31+r*math.cos(i*math.pi/7),34-r*1.23*math.sin(i*math.pi/7),z)
                      for i in range(8)])
    d.m.loft(rings)
    # Taper the trailing leaves below the woven rim, following the side profile.
    def vine(pts,q):
        if abs(q.y)>.65:
            return d.project('Fa',pts) if q.y<0 else d.strip('L',.73,.56,.85,.74)(pts,q)
        return d.paint(pts,q)
    d.m.loft([[d.p(31-r,y,z) for r,y in ((a,b),(-a,b),(-a,c),(a,c))]
              for z,a,b,c in [(0,1,1,3),(39,7,0,7)]],vine)
    d.screen(7,55,17,18,34,54)


def wires(d):
    cable = d.strip('F',.085,.39,.15,.67)
    d.box(41,65,3,17,21,55,bevel=1)
    d.box(11,17,4,17,49,58)
    d.screen(0,41,4,5,0,56)
    d.screen(0,40,10,11,0,56)
    d.rod([(54,9,22),(54,9,11),(45,9,8),(36,9,12),(33,9,33),(15,9,51)],1.25,cable,3)
    d.rod([(47,6,21),(47,6,13),(38,6,11),(31,6,27)],1.2,cable,3)


def flags(d):
    cord = d.strip('F',.49,.405,.55,.47)
    for x in (6,394):
        d.box(x-6,x+6,5,12,65,87)
    knots = [(x,5,28+48*((x-200)/194)**2) for x in (6,70,135,200,265,330,394)]
    def line(x):
        for (a,_,z),(b,_,Z) in zip(knots,knots[1:]):
            if x<=b:
                return z+(Z-z)*(x-a)/(b-a)
    d.rod(knots,1.4,cord,3)
    for i in range(9):
        x = 19+i*40.3
        X = x+40
        d.m.loft([[d.p(u,y,z) for u,z in ((x,line(x)),(X,line(X)),
                  (x+20,line(x+20)-28))] for y in (4.5,5.5)],flat=True)


def drain(d):
    zinc = d.strip('F',.43,.19,.51,.32)
    d.rod([(16,19,300),(16,19,29),(16,16,19),(16,6,14)],6,zinc,6)
    rust = d.strip('F',.35,.14,.62,.177)
    for z in (74,144,249):
        d.box(8,24,17,27,z-4,z+4,rust)
        d.turn(16,19,[(z-5,8),(z+5,8)],5,rust)
    def damp(pts,q):
        return [d.uv('Fa',.5+p.x/.32,.946+.05*(.5-p.y/.27)) for p in pts]
    d.box(0,32,0,27,0,.45,damp)


def tap(d):
    stone = d.strip('F',.08,.69,.57,.88)
    def basin(pts,q):
        if q.z>.9:
            return [d.uv('T',.07+.58*(.5+p.x/.9),.58+.21*(.5-p.y/.4)) for p in pts]
        if abs(q.x)>.9:
            return d.strip('L',.18,.65,.88,.88)(pts,q)
        return d.paint(pts,q)
    d.box(0,62,3,40,0,25,basin)
    for x in (0,57):
        d.box(x,x+5,3,40,25,31,stone)
    for y in (3,35):
        d.box(5,57,y,y+5,25,31,stone)
    brass = d.strip('F',.311,.16,.39,.25)
    d.rod([(32,40,53),(32,23,53),(32,20,46)],3,brass,3)
    d.bar((32,29,53),(32,29,67),2,brass,3)
    d.bar((25,29,66),(39,29,66),2,brass,3)
    d.turn(77,19,[(0,7),(7,13),(17,13),(24,8),(27,10)],5)


# Width, projection, height, mounting datum from bottom (cm), placement (m).
PARTS = [
    ('ShopAwning',240,116,96,48,2.6,awning),
    ('HangingSign',95,40,90,79,3,sign),
    ('WallLamp',24,36,62,31,2.8,lamp),
    ('AirUnit',95,38,74,37,3.2,air),
    ('BalconyWash',190,22,104,50,3.4,wash),
    ('FlowerBasket',62,34,54,35.5,2.2,flowers),
    ('WireBundle',65,17,58,39.5,3,wires),
    ('ToranFlags',400,12,87,76,3.4,flags),
    ('DrainPipe',32,27,300,0,0,drain),
    ('WallTap',90,40,68,0,0,tap),
]


def atlas():
    crops, masks, cutouts = {}, {}, set()
    for suffix,keys in [('', 'FR'),('_back','BL'),('_top','TU')]:
        sheet = Sheet('props/wall_old'+suffix+'.webp',rows=4,limit=.012)
        for i,(name,w,d,h,_,_,draw) in enumerate(PARTS):
            scale = 238/max(w,d,h)
            for row,key in enumerate(keys):
                a = round(scale*(w if key in 'FBTU' else d))
                b = round(scale*(d if key in 'TU' else h))
                x = int((i%5+.5)*307.2)-a//2
                y = (2*(i//5)+row)*256+128-b//2
                rgb,mask = sheet.cut((x,y,x+a,y+b),True)
                if draw==wires and key in 'FB':
                    # Preserve low-contrast flecks in the closed steel box.
                    l,r = (.66,.96) if key=='F' else (.04,.34)
                    area = slice(int(.08*b),int(.58*b)),slice(int(l*a),int(r*a))
                    rgb[area] = sheet.rgb[y:y+b,x:x+a][area]
                detail = .65 if key=='U' else 1
                crops[name+key] = (rgb,0,0,a,b,detail)
                masks[name+key] = mask
                if draw in (awning,sign,wash,flowers,wires,drain) and key in 'FB':
                    n = name+key
                    cutouts.add(n)
                    crops[n+'a'] = (sheet.rgb[y:y+b,x:x+a],0,0,a,b,1.12)
                    masks[n+'a'] = mask
    a = Atlas(crops,1024,masks=masks)
    _apply_alpha(a,masks,cutouts,1024)
    return a


def build():
    start()
    a = atlas()
    mat = material('WallOld',a,metal=.45)
    root = pivot('WallOld',(0,0,0))
    for name,w,d,h,datum,mount,draw in PARTS:
        part = Fixture(a,name,w,d,h)
        draw(part)
        ob = part.m.build(name,mat,root)
        part.unfold_edges(ob)
        for v in ob.data.vertices:
            v.co -= V((0,d*.005,datum*.01))
        ob.data.update()
        lo,hi = [V([fn(v.co[i] for v in ob.data.vertices) for i in range(3)]) for fn in (min,max)]
        print('PROP',name,part.m.tris,tuple(round(q,4) for q in hi-lo),round(hi.y,6),round(lo.z+mount,5))
        assert 20 <= part.m.tris <= 140 and abs(hi.y)<1e-5 and lo.z+mount>=-1e-5, name
    bpy.data.images['WallOld_RMA'].scale(512,512)
    save('WallOld','wall_old')
    for suffix,size in [('',1024),('_RMA',512)]:
        path = ROOT/f'assets/wall_old/WallOld{suffix}.webp.import'
        if 'process/size_limit' not in path.read_text():
            with path.open('a') as f:
                f.write(f'process/size_limit={size}\n')


if __name__ == '__main__':
    build()
