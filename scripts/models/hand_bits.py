"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/hand_bits.py

Sheet dimensions and touch points in centimetres from left, front and bottom.
The grip axis is socket-local Z, towards the thumb. Head loads use local Y up.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot, save, start, _alpha_px


class Item(Drawing):
    def __init__(self, atlas, name, w, d, h):
        super().__init__(Mesh(None),atlas,name,w,d,h,.01)
        self.m.edge = .12

    def uv(self,key,x,y):
        return _alpha_px(self.a,self.name+key,x,y)

    def paint(self,pts,q):
        if q.z<-.71:
            return [self.uv('U',.5+p.x/.01/self.w,.5+p.y/.01/self.d) for p in pts]
        return super().paint(pts,q)

    def turn(self,profile,sides=8,paint=None,x=None):
        self.m.lathe(self.p(self.w/2 if x is None else x,self.d/2,0),(0,0,1),
                     [(z*.01,r*.01) for z,r in profile],sides,paint,True)

    def hoop(self,path,r,paint,sides=5):
        self.m.tube([self.p(x,self.d/2,z) for x,z in path],r*.01,sides,paint)


def phone(d):
    d.box(0,7.5,0,1,0,15,bevel=.36)
    d.box(.8,2.7,.95,1.12,13.1,14.4)


def tea(d):
    d.turn([(0,2.2),(.8,2.4),(9.9,3.5),(10,3.25),(8.4,3.05)],10)


def news(d):
    # Two leaves joined at the gutter.
    d.m.loft([[d.p(x,y+t,z) for t,z in [(0,0),(.32,0),(.32,32),(0,32)]]
              for x,y in [(0,2.68),(12,1),(24,0),(36,1),(48,2.68)]],flat=True)


def broom(d):
    cane = d.strip('F',.46,.04,.54,.50)
    d.turn([(47,1.3),(125,1.3)],6,cane)
    rings = []
    for z,w,b in [(0,16.5,4.5),(8,15,4),(47,3.3,3),(58,2.3,2.3)]:
        rings.append([d.p(16.5+w*math.cos(i*math.pi/4),4.5+b*math.sin(i*math.pi/4),z)
                      for i in range(8)])
    d.m.loft(rings)


def closed(d):
    d.turn([(0,.6),(9,1),(55,4.8),(63,5),(67,2)],6,d.strip('F',.24,.26,.4,.54),x=5)
    d.hoop([(5,66),(5,80),(7,83.5),(12,83.5),(14.5,81),(14.5,77)],1.45,
           d.strip('F',.27,.055,.4,.21),4)


def opened(d):
    def canopy(pts,q):
        return d.project('T' if q.z>0 else 'U',pts)
    d.turn([(78,1),(56,52.5),(59,52.5),(76,28),(83,1)],8,canopy)
    wood = d.strip('F',.485,.49,.515,.82)
    d.hoop([(52.5,81),(52.5,5),(50,1.4),(45,1.4),(42,5),(42,9)],1.18,wood,3)


def bag(d):
    h = 27 if d.name=='ShoppingBag' else 22
    w = d.w
    cloth = d.strip('F',.09,.48,.91,.85)
    def body(pts,q):
        if q.z>.8:
            return cloth(pts,q)
        return d.paint(pts,q)
    d.box(0,w,0,d.d,0,h,body,2)
    top = d.h-1.35
    for y in (1,d.d-1):
        path = [(w/2-8,y,h-1),(w/2-5,d.d/2,top),(w/2+5,d.d/2,top),(w/2+8,y,h-1)]
        # Both loops meet in a single grip.
        if y==1:
            d.m.tube([d.p(*p) for p in path],.013,4,cloth)
        else:
            for a,b in (path[:2],path[2:]):
                d.bar(a,b,1.25,cloth,4)


def vegetables(d):
    d.turn([(0,15),(11,21.5),(13,21.5),(15,20),(23,14),(26,6)],9)


def pot(d):
    d.turn([(0,9),(6,13),(15,14.5),(22,12),(26,5),(29,6),(30,5.5)],8)


def case(d):
    leather = d.strip('F',.35,.02,.65,.074)
    d.box(0,40,0,11,0,25,bevel=1.6)
    d.hoop([(13,24),(13,29),(15,30.7),(25,30.7),(27,29),(27,24)],1.25,leather,6)


def board(d):
    d.box(0,23,.6,1.6,0,30,bevel=.35)
    d.box(7,16,0,.8,26,30)
    d.box(10,13,.35,1.1,29,32,bevel=.3)


def tiffin(d):
    d.turn([(0,7),(1,7.8),(18,7.8),(19,6.9)],8)
    steel = d.strip('F',.15,.30,.85,.4)
    d.hoop([(.65,5),(.65,21),(3,24.2),(14,24.2),(16.35,21),(16.35,5)],.63,steel,4)


def tools(d):
    bag(d)


def sickle(d):
    d.turn([(0,2),(22,1.9),(24,1.5)],6,x=19)
    # Spine and cutting edge meet at the point.
    blade = [(17.8,23),(17.5,29),(14,34),(8,36),(.2,34),(4,39),(10,42),
             (16,41),(21,37),(23,32),(20.4,23)]
    d.m.loft([[d.p(x,y,z) for x,z in blade] for y in (1.72,2.28)],flat=True)


def fish(d):
    wicker = d.strip('F',.22,.825,.77,.92)
    rings = [[d.p(22.5+r*math.cos(i*math.pi/4),18.5+r*.82*math.sin(i*math.pi/4),z)
              for i in range(8)] for z,r in [(0,16),(11,22.5),(14,22),(18,14)]]
    def weave(pts,q):
        if q.z>.32:
            return d.project('T',pts)
        if q.z<-.85:
            return d.paint(pts,q)
        if abs(q.x)>.72:
            return d.project('R' if q.x>0 else 'L',pts)
        key = 'F' if q.y<0 else 'B'
        return [d.uv(key,.5+p.x*(1 if key=='F' else -1)*1.75,.88-p.z*1.96) for p in pts]
    d.m.loft(rings,weave)
    d.hoop([(1,12),(4,26),(14,34.8),(31,34.8),(41,26),(44,12)],1.1,wicker,4)


def camera(d):
    d.box(0,14,3,7,0,8.3,bevel=.65)
    d.m.tube([d.p(7.8,y,4.1) for y in (0,.6,3.4)],[.031,.034,.033],10)
    d.box(1,3,4,6,8,9)
    d.box(10,13,4,6,8,9)


# Socket-local permutations of the drawings. The origin is the centre of
# the material inside the grasp, or the bottom centre of a head load.
PARTS = [
    ('MobilePhone',7.5,1,15,(3.75,.5,6),phone),
    ('TeaGlass',7,7,10,(3.5,3.5,4.5),tea),
    ('Newspaper',48,3,32,(24,.16,30),news),
    ('Broom',33,9,125,(16.5,4.5,82),broom),
    ('Umbrella',16,10,85,(5,5,73),closed),
    ('UmbrellaOpen',105,105,84,(52.5,52.5,16),opened),
    ('ShoppingBag',36,14,38,(18,7,36.65),bag),
    ('VegBasket',46,43,26,(23,21.5,0),vegetables),
    ('WaterPot',29,29,30,(14.5,14.5,0),pot),
    ('Briefcase',40,11,32,(20,5.5,30.7),case),
    ('Clipboard',23,1.6,32,(11.5,.45,28),board),
    ('TiffinBox',17,17,25,(8.5,8.5,24.2),tiffin),
    ('ToolBag',42,19,29,(21,9.5,27.65),tools),
    ('Sickle',23,4,42,(19,2,10),sickle),
    ('FishBasket',45,37,36,(22.5,18.5,34.8),fish),
    ('CameraSmall',14,7,9,(2,5,4),camera),
]


def atlas():
    crops,masks = {},{}
    for bank in range(2):
        for suffix,keys in [('', 'FR'),('_back','BL'),('_top','TU')]:
            sheet = Sheet('props/hand_bits_'+'ab'[bank]+suffix+'.webp',rows=4,limit=.012)
            for i,(name,w,d,h,_,_) in enumerate(PARTS[bank*8:bank*8+8]):
                k = 234/max(w,d,h)
                for row,key in enumerate(keys):
                    a = round(k*(w if key in 'FBTU' else d))
                    b = round(k*(d if key in 'TU' else h))
                    x = (i%4)*384+192-a//2
                    y = (2*(i//4)+row)*256+128-b//2
                    rgb,mask = sheet.cut((x,y,x+a,y+b),name not in ('Newspaper','WaterPot'))
                    if name in ('Newspaper','WaterPot'):
                        rgb[mask] = sheet.rgb[y:y+b,x:x+a][mask]
                    crops[name+key] = (rgb,0,0,a,b,.72 if key=='U' else 1)
                    masks[name+key] = mask
    return Atlas(crops,1024,masks=masks)


def build():
    start()
    a = atlas()
    mat = material('HandBits',a,metal=.5)
    root = pivot('HandBits',(0,0,0))
    for name,w,d,h,hold,draw in PARTS:
        item = Item(a,name,w,d,h)
        draw(item)
        ob = item.m.build(name,mat,root)
        item.unfold_edges(ob)
        for v in ob.data.vertices:
            x,y,z = v.co-item.p(*hold)
            if draw in (pot,vegetables):
                v.co = (x,z,-y)
            elif draw in (broom,closed,opened,sickle,tea,phone,camera):
                v.co = (y,-x,z)
            else:
                v.co = (y,z,x)
        ob.data.update()
        print('PROP',name,item.m.tris)
        assert 20 <= item.m.tris <= 110,name
    bpy.data.images['HandBits_RMA'].scale(512,512)
    save('HandBits','hand_bits')
    for suffix,size in [('',1024),('_RMA',512)]:
        path = ROOT/f'assets/hand_bits/HandBits{suffix}.webp.import'
        if 'process/size_limit' not in path.read_text():
            with path.open('a') as f:
                f.write(f'process/size_limit={size}\n')


if __name__ == '__main__':
    build()
