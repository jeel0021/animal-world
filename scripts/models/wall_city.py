"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/wall_city.py

Wall plane Y=0, outward -Y. Place the bottom centre at the listed height.
All stations in drawing pixels from left, front and bottom.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot, save, start

NAME = 'WallCity'
FOLDER = 'wall_city'
# Drawing width, depth, height, metres per pixel, mounting height in metres.
PARTS = {
    'GlassCanopy': (288,156,102,2.4/288,2.8),
    'ShopSignLong': (288,24,78,3/288,3.2),
    'WallSpot': (190,174,184,.36/190,3),
    'SecurityCam': (110,236,174,.16/110,3.2),
    'IntercomPanel': (94,36,214,.12/94,1.4),
    'VentGrille': (288,40,162,.92/288,2.4),
    'FireHose': (210,80,210,.8/210,1),
    'RollShutter': (232,44,232,2.6/232,0),
    'LoadingLight': (140,80,206,.24/140,3),
    'PipeRun': (98,62,240,3/240,0),
}


def atlas():
    crops, masks = {}, {}
    for suffix,keys in (('', 'FR'),('_back','BL'),('_top','TU')):
        sheet = Sheet(f'props/{FOLDER}{suffix}.webp',rows=4,limit=.035)
        for i,(name,(w,d,h,_,_)) in enumerate(PARTS.items()):
            for row,key in enumerate(keys):
                a,b = (w,d) if key in 'TU' else (d if row else w,h)
                x = round((i%5+.5)*1536/5)-a//2
                y = (2*(i//5)+row)*256+128-b//2
                rgb,mask = sheet.cut((x,y,x+a,y+b),True)
                crops[name+key] = (rgb,0,0,a,b,.75 if key=='B' else 1)
                masks[name+key] = mask
    return Atlas(crops,1024,masks=masks)


class WallDrawing(Drawing):
    def project(self,key,pts):
        if key=='U':
            return [self.uv('U',.5+p.x/(self.w*self.k),.5+p.y/(self.d*self.k)) for p in pts]
        return super().project(key,pts)


def canopy(d):
    steel = d.strip('R',.08,.365,.46,.39)
    dark = d.strip('F',.12,.54,.17,.84)
    def glass(pts,q):
        if abs(q.z)<.8:
            return steel(pts,q)
        return [d.uv('T' if q.z>0 else 'U',.02+.96*(.5+p.x/(288*d.k)),
                     .97-.77*(.5+p.y/(156*d.k)) if q.z>0 else .04+.62*(.5+p.y/(156*d.k)))
                for p in pts]
    d.section(0,288,[(0,62),(156,96),(156,102),(0,68)],glass)
    for x in (41,247):
        d.box(x-10,x+10,147,156,0,97,dark)
        d.box(x-5,x+5,4,150,56,64,steel)
        d.bar((x,76,60),(x,151,16),6,dark)
        d.section(x-4,x+4,[(3,61),(151,61),(151,97)],steel)
    d.box(0,288,0,6,61,69,steel)


def sign(d):
    d.box(0,288,3,24,0,78)
    d.box(11,277,0,5,9,69)


def spot(d):
    black = d.strip('F',.45,.65,.55,.82)
    d.box(65,125,163,174,0,58)
    d.bar((95,168,31),(95,99,44),13,black,6)
    d.bar((95,103,41),(95,87,94),14,black,6)
    def lamp(pts,q):
        if q.y<-.8:
            return [d.uv('F',.5+p.x/(190*d.k),.07+.53*(159-p.z/d.k)/92) for p in pts]
        if abs(q.x)>.9: return d.paint(pts,q)
        return d.strip('R',.14,.12,.23,.24)(pts,q)
    d.section(0,190,[(0,159),(47,67),(89,88),(42,180)],lamp)
    def fins(pts,q):
        if abs(q.x)>.9: return d.paint(pts,q)
        return d.strip('B',.03,.11,.97,.53)(pts,q)
    d.section(9,181,[(40,164),(80,88),(109,105),(69,184)],fins)


def camera(d):
    white = d.strip('R',.21,.26,.70,.42)
    d.box(24,86,222,236,0,56)
    d.bar((55,229,29),(55,139,29),13,white,6)
    d.bar((55,141,23),(55,141,99),13,white,6)
    def housing(pts,q):
        if abs(q.x)>.95:
            key = 'R' if q.x>0 else 'L'
            if min(p.z for p in pts)>136*d.k:
                return d.strip(key,.23,.04,.79,.17)(pts,q)
            return d.strip(key,.24,.26,.76,.44)(pts,q)
        if q.z>.8:
            return [d.uv('T',.10+.8*(.5+p.x/(110*d.k)),.89-.50*(.5+p.y/(236*d.k))) for p in pts]
        if q.z<-.8: return d.strip('U',.2,.15,.8,.42)(pts,q)
        if abs(q.y)>.9 and min(p.z for p in pts)>136*d.k: return white(pts,q)
        return d.paint(pts,q)
    d.box(10,100,29,193,84,156,housing)
    d.section(0,110,[(0,174),(19,143),(199,143),(199,174)],housing)
    d.m.lathe(d.p(55,16,118),(0,1,0),[(0,32*d.k),(16*d.k,32*d.k)],10,
              lambda pts,q: d.project('F',pts) if abs(q.y)>.9 else d.strip('F',.33,.22,.65,.41)(pts,q),True)


def panel(d):
    d.box(0,94,7,36,0,214,bevel=3)
    for z,r in ((44,17),(171,23)):
        d.m.lathe(d.p(47,0,z),(0,1,0),[(0,r*d.k),(9*d.k,r*d.k)],10,caps=True)


def vent(d):
    d.box(0,288,23,40,0,162)
    def blade(pts,q):
        return d.strip('F',.09,.26,.91,.36)(pts,q)
    for z in range(20,141,20):
        d.section(17,271,[(0,z-5),(25,z+10),(25,z+14),(0,z-1)],blade)


def hose(d):
    d.box(0,210,9,80,0,210)
    d.box(12,198,4,12,12,198)
    for z in (39,143):
        d.box(8,16,2,11,z,z+30)
    d.m.lathe(d.p(189,0,105),(0,1,0),[(0,7*d.k),(7*d.k,7*d.k)],8,caps=True)


def shutter(d):
    d.box(12,220,17,38,0,220)
    for x in (0,216):
        d.box(x,x+16,6,44,0,230)
    d.box(0,232,0,44,213,232)
    d.box(16,216,10,22,0,12)
    for x in (37,185):
        d.box(x,x+10,4,19,1,14)


def bulkhead(d):
    def ring(y,w,h):
        return [d.p(70+w*math.cos(i*math.pi/4),y,103+h*math.sin(i*math.pi/4))
                for i in range(8)]
    def lens(pts,q):
        if max(p.y for p in pts)<10*d.k:
            return d.strip('F',.405,.36,.60,.55)(pts,q)
        return d.paint(pts,q)
    d.m.loft([ring(80,70,103),ring(56,70,103),ring(48,53,88),
              ring(12,46,77),ring(6,35,68)],lens)
    iron = d.strip('F',.18,.305,.81,.326)
    for x in (50,90):
        d.bar((x,5,47),(x,5,159),5,iron,3)
    for z in (75,143):
        d.bar((31,9,z),(109,9,z),6,iron)


def pipes(d):
    metal = d.strip('F',.69,.23,.84,.62)
    for x in (24,74):
        d.m.lathe(d.p(x,42,0),(0,0,1),[(0,14*d.k),(240*d.k,14*d.k)],5,metal,True)
    for z in (73,197):
        d.box(0,98,26,62,z-6,z+6,d.strip('F',.56,.15,.96,.19))
    d.bar((24,3,130),(24,40,130),7,metal)
    red = d.strip('R',.035,.37,.08,.51)
    # Three-sided section swept round a six-sided valve wheel.
    def ring(y,r):
        return [d.p(24+r*math.cos(i*math.pi/3),y,130+r*math.sin(i*math.pi/3))
                for i in range(6)]
    a,b,c = ring(0,22),ring(7,22),ring(4,16)
    d.m.loft([a,c,b,a],red,caps=False)
    for x,z in ((19,0),(0,18)):
        d.bar((24-x,4,130-z),(24+x,4,130+z),3,red,3)


def build():
    start()
    a = atlas()
    mat = material(NAME,a,metal=.45)
    root = pivot(NAME,(0,0,0))
    builders = (canopy,sign,spot,camera,panel,vent,hose,shutter,bulkhead,pipes)
    for (name,(w,depth,h,k,height)),draw in zip(PARTS.items(),builders,strict=True):
        mesh = Mesh(None)
        d = WallDrawing(mesh,a,name,w,depth,h,k)
        draw(d)
        # Project in drawing space first, then put the back on the wall.
        for p in mesh.v:
            p.y -= depth*k/2
        ob = mesh.build(name,mat,root)
        d.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,mesh.tris,tuple(round(v,4) for v in ob.dimensions),height)
        assert 12 <= mesh.tris <= 120,name
        assert abs(max(v.co.y for v in ob.data.vertices)) < 1e-5,name
        assert abs(min(v.co.z for v in ob.data.vertices)) < 1e-5,name
    bpy.data.images[NAME+'_RMA'].scale(512,512)
    save(NAME,FOLDER)
    for suffix,limit in (('',1024),('_RMA',512)):
        path = ROOT/'assets'/FOLDER/f'{NAME}{suffix}.webp.import'
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as f:
                print('process/size_limit='+str(limit),file=f)


if __name__ == '__main__':
    build()
