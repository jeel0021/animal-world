"""Old City roadside objects. Run blender -b --factory-startup -P scripts/models/street_old.py
Dimensions and part stations are centimetres from the left, front and ground.
Each 5-column drawing has two pairs of rows, with 238 pixels on the longest axis.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import *
from prop_kit import _apply_alpha, _alpha_px


class Part(Drawing):
    def __init__(self, atlas, name, w, d, h):
        super().__init__(Mesh(None), atlas, name, w, d, h, .01)
        self.m.edge = .28

    def uv(self, key, x, y):
        # The cutouts already carry neighbouring paint beyond the silhouette.
        # Keep edge rows parallel instead of snapping corners independently.
        return _alpha_px(self.a,self.name+key,x,y)

    def patch(self, key, u, v, w, h):
        # Map a bounded area from an unobstructed part of the same material.
        def paint(pts,q):
            return [self.uv(key,u+w*(.5+p.x/.01/self.w),v+h*(.5-p.y/.01/self.d)) for p in pts]
        return paint

    def stand(self, top, foot, radius, paint):
        first = len(self.m.v)
        self.bar(top, (*foot,0), radius, paint)
        for p in self.m.v[first:]:
            if p.z < radius*self.k:
                p.z = 0

    def round(self, x, y, profile, sides, paint=None):
        self.m.lathe(self.p(x,y,0), (0,0,1), [(z*.01,r*.01) for z,r in profile],
                     sides, paint, True)

    def rod(self, points, radius, paint, sides=3):
        self.m.tube([self.p(*p) for p in points], radius*.01, sides, paint)

    def surface(self, key):
        return lambda pts,q: self.project(key,pts)

    def paint(self, pts, q):
        if q.z < -.71:
            return [self.uv('U', .5+p.x/self.k/self.w, .5+p.y/self.k/self.d) for p in pts]
        return super().paint(pts,q)


def post(d):
    def enamel(pts,q):
        if q.z>.32 and min(p.z for p in pts)>1.07:
            return d.patch('T',.015,0,.97,.86)(pts,q)
        return d.paint(pts,q)
    d.round(29,33,[(0,27),(10,27),(20,23),(103,23),(108,29),
                   (112,27),(124,16),(129,3),(135,3)],10,enamel)
    d.box(15,43,0,16,80,91)


def kiosk(d):
    for x in (18,162):
        for y in (23,136):
            d.box(x,x+10,y,y+10,0,25)
    d.box(18,172,22,146,20,72)
    d.box(14,176,17,148,72,79)
    d.box(18,172,130,146,79,205)
    for x in (18,160):
        d.box(x,x+12,58,131,79,192)
    def tin(pts,q):
        if q.z>.8:
            return d.patch('T',.02,.02,.96,.66)(pts,q)
        if q.z<-.8:
            return d.strip('U',.12,.13,.88,.37)(pts,q)
        return d.paint(pts,q)
    d.section(0,190,[(0,182),(156,202),(156,210),(0,190)],tin)
    # Packet strips suspended from the front fascia.
    for x,X,z in [(11,36,94),(37,65,127),(127,169,100)]:
        d.box(x,X,11,15,z,185)
    for x in (54,92,132):
        d.box(x-12,x+12,24,48,79,111)


def vegetables(d):
    cloth = d.strip('F',.13,.973,.84,.996)
    d.box(5,205,0,168,0,2,cloth)
    d.round(105,105,[(0,3),(201,3)],4,d.strip('F',.477,.42,.51,.73))
    # Closed, thin shell with painted ribs below the crown.
    def canopy(pts,q):
        if q.z>.1:
            return d.patch('T',.03,.018,.94,.81)(pts,q)
        if q.z<-.1:
            return d.surface('U')(pts,q)
        return d.strip('F',.29,.19,.70,.25)(pts,q)
    d.round(105,105,[(199,3),(137,105),(149,105),(180,73),(205,3)],8,canopy)
    for x,y,r,z in [(31,44,24,24),(75,44,24,26),(122,44,23,23),(170,44,27,31),
                    (53,99,32,44),(150,99,32,47)]:
        def crop(pts,q):
            if q.z>.8:
                return [d.uv('F',.5+p.x/2.1,1-z/205*.55+(p.y+.01*(105-y))*.24) for p in pts]
            key = 'LR'[q.x>0] if abs(q.x)>.74 else 'FB'[q.y>0]
            return d.project(key,pts)
        d.round(x,y,[(2,r*1.09),(z,r*.64)],5,crop)


def wheel(d,x,y,r,width,tyre,spokes=True):
    # A real tread with two masked end faces. Use the unobstructed front
    # wheel of each side view so the rear hub doesn't carry the chain guard.
    def paint(pts,q):
        if abs(q.x)<.9:
            return tyre(pts,q)
        key = 'R' if q.x>0 else 'L'
        if not spokes:
            return d.project(key,pts)
        return [_alpha_px(d.a,d.name+key+'w',.5+(1 if q.x>0 else -1)*(p.y*100+d.d/2-y)/(2*r),
                          1-p.z*100/(2*r)) for p in pts]
    d.m.tube([d.p(x+s*width/2,y,r) for s in (-1,1)],r*.01,12 if spokes else 8,paint)


def cycle(d):
    cab = d.name=='CycleRickshaw'
    c = d.w/2
    f,r,back = (43,43,211) if cab else (37,37,148)
    steel = d.strip('R',.12,.57,.26,.64) if cab else d.strip('R',.33,.222,.55,.26)
    tyre = d.strip('F',.475,.69,.52,.96)
    wheel(d,c,f,r,5,tyre)
    for x in ([6,110] if cab else [c]):
        wheel(d,x,back,r,6,tyre)
    stem = (c,64,103)
    hub = (c,113,37) if cab else (c,95,32)
    seat = (c,127,95) if cab else (c,114,90)
    d.rod([(c,f,r),stem,(c,60,d.h-2)],2.6,steel,4)
    d.rod([(c-31,68,d.h-2),(c-22,60,d.h-2),(c+22,60,d.h-2),(c+31,68,d.h-2)],2,steel)
    d.rod([stem,hub,seat],2.4,steel)
    d.bar((c,57 if cab else 56,87),(c,seat[1],87),1.8,steel,3)
    d.box(c-11,c+11,seat[1]-15,seat[1]+10,seat[2]-4,seat[2]+5,d.strip('F',.355,.18,.65,.236) if not cab else d.strip('R',.42,.17,.53,.23))
    d.bar(hub,(c,back,r),2.5,steel,3)
    d.bar((c-17,*hub[1:]),(c+17,*hub[1:]),2,steel,3)
    if cab:
        d.bar((6,back,r),(110,back,r),4,steel,4)
        d.box(12,104,148,255,45,92)
        d.box(13,103,152,240,92,107)
        d.section(13,103,[(217,103),(239,98),(254,137),(232,137)])
        d.box(9,107,234,260,123,147)
        for x in (6,99):
            d.rod([(x+5,154,103),(x+5,236,103)],8,steel)
    else:
        d.bar(seat,(c,back,r),1.8,steel,3)
        d.rod([(c,119,80),(c,169,80),(c,back,r)],1.6,steel)
        d.stand((c,back,r),(c+14,143),1.6,steel)
        d.round(c+14,143,[(0,2),(2,2)],4,steel)


def scooter(d):
    tyre = d.strip('F',.45,.81,.55,.98)
    for y in (22,143):
        wheel(d,34,y,22,13,tyre,False)
    d.section(20,48,[(16,42),(34,44),(49,34),(62,32),(95,32),(99,42),
                      (159,42),(175,32),(100,25),(48,25),(31,36),(16,35)])
    teal = d.strip('F',.22,.24,.45,.58)
    def shell(pts,q):
        if q.y<-.55 or q.z<-.7:
            return teal(pts,q)
        return d.paint(pts,q)
    def shield(pts,q):
        if q.y>.55:
            return teal(pts,q)
        return d.paint(pts,q)
    d.section(10,58,[(91,34),(102,78),(139,84),(163,69),(175,34)],shell)
    d.box(17,51,86,153,76,91,d.strip('T',.32,.144,.68,.516),bevel=6)
    d.section(12,56,[(26,51),(44,107),(52,104),(42,43),(55,27),(43,27)],shield)
    d.section(21,47,[(1,38),(9,51),(32,54),(48,34),(38,36),(21,44)])
    d.bar((34,22,22),(34,34,52),4)
    d.bar((34,143,22),(34,132,46),4)
    d.bar((0,49,110),(68,49,110),3,d.strip('F',.02,.085,.22,.14),6)
    d.m.tube([d.p(34,39,114),d.p(34,56,114)],.10,8)
    for x in (16,52):
        d.stand((34,90,29),(x,83),2.3,tyre)


def barber(d):
    def glass(pts,q):
        if abs(q.y)>.9:
            return [d.uv('F' if q.y<0 else 'B',.5+p.x/1.18 if q.y<0 else .5-p.x/1.18,
                         (1-p.z/1.85)*.60) for p in pts]
        return d.paint(pts,q)
    d.box(19,99,141,154,99,185,glass)
    for x in (6,101):
        d.box(x,x+11,122,150,0,95)
    d.box(0,118,112,154,93,99)
    d.round(59,62,[(0,32),(5,32),(14,13),(40,13)],4)
    d.box(27,91,29,88,39,59)
    d.section(33,85,[(74,55),(89,50),(103,109),(88,111)],d.strip('F',.32,.41,.68,.605))
    d.box(47,71,91,105,105,124)
    for x in (24,87):
        d.bar((x+3,39,46),(x+3,39,74),3.5,sides=3)
        d.box(x,x+7,35,90,71,78)
    d.bar((59,35,46),(59,23,11),3,sides=3)
    d.box(35,83,0,27,9,13)
    for x in (13,105):
        d.box(x-5,x+5,120,132,99,122)


def shoes(d):
    def wood(pts,q):
        if abs(q.x)>.9:
            return [d.uv('R' if q.x>0 else 'L',.28+p.y*.85 if q.x>0 else .72-p.y*.85,
                         .96-p.z*1.45) for p in pts]
        return d.paint(pts,q)
    d.box(2,65,1,53,0,29,wood)
    d.box(0,67,0,54,29,33,d.strip('U',.12,.23,.55,.65))
    d.box(71,100,10,46,24,29)
    for x in (73,94):
        for y in (11,41):
            d.box(x,x+4,y,y+4,0,24,d.strip('F',.05,.61,.2,.91))
    for x,z in [(9,47),(21,44)]:
        d.round(x,18,[(33,6),(z,6)],6)
    for x,z in [(32,55),(41,48),(45,47)]:
        d.bar((x,25,33),(x+1,25,z),2)
    d.box(25,41,22,28,53,58)
    d.section(47,64,[(9,33),(39,33),(35,43),(24,43),(19,38),(9,37)])


def wall(d):
    d.box(4,226,3,23,14,143)
    d.box(0,230,0,26,143,155)
    d.box(3,227,2,24,0,14)
    d.box(10,47,1,25,154,158)


def bricks(d):
    for i in range(7):
        inset = (0,2,0,1,2,3,5)[i]
        def course(pts,q):
            if abs(q.x) > .9:
                return [d.uv('R' if q.x>0 else 'L',
                             .25+(p.y-.145)*(.78 if q.x>0 else -.78),
                             .95-p.z*1.08) for p in pts]
            if q.y<-.9:
                return [d.uv('F',.01+(p.x+.60)*.79,.81-p.z*.92) for p in pts]
            if q.z>.9:
                return d.patch('T',.02,.015,.95,.80)(pts,q)
            return d.paint(pts,q)
        d.box(inset,96-inset,29,84,12*i,12*i+12,course)
    clay = d.strip('F',.225,.328,.36,.424)
    for x,y,a,z in [(75,14,.28,0),(102,16,-.4,0),(104,19,-.47,11)]:
        d.m.loft([[d.p(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),h)
                   for u,v in ((-13,-7),(13,-7),(13,7),(-13,7))] for h in (z,z+11)],clay)


PROPS = [
    ('PostBox',58,62,135,post), ('PaanStall',190,156,210,kiosk),
    ('VegMat',210,210,205,vegetables), ('Bicycle',64,185,112,cycle),
    ('CycleRickshaw',116,260,147,cycle), ('Scooter',68,175,124,scooter),
    ('BarberCorner',118,154,185,barber), ('ShoeRepair',100,54,58,shoes),
    ('NoticeWall',230,26,158,wall), ('BrickPile',120,84,89,bricks),
]


def atlas():
    crops, masks, wheels = {}, {}, set()
    for suffix,keys in [('', 'FR'),('_back','BL'),('_top','TU')]:
        sheet = Sheet('props/street_old'+suffix+'.webp',rows=1,limit=.012)
        for i,(name,w,d,h,draw) in enumerate(PROPS):
            scale = 238/max(w,d,h)
            for row,key in enumerate(keys):
                a = round(scale*(w if key in 'FBTU' else d))
                b = round(scale*(d if key in 'TU' else h))
                x = int((i%5+.5)*307.2)-a//2
                y = (2*(i//5)+row)*256+128-b//2
                rgb,mask = sheet.cut((x,y,x+a,y+b),True)
                detail = .65 if key=='U' else 1
                crops[name+key] = (rgb,0,0,a,b,detail)
                masks[name+key] = mask
                if draw==cycle and key in 'RL':
                    n = name+key+'w'
                    k = round(a*(.395 if name=='Bicycle' else .33))
                    left = 0 if key=='R' else a-k
                    wheel_rgb = sheet.rgb[y+b-k:y+b,x+left:x+left+k]
                    # Trace evenly spaced spokes through the painted hub. At atlas
                    # scale the grey threshold alone breaks them into small dots.
                    v,u = np.indices((k,k))+.5-k/2
                    radius = np.hypot(u,v)*2/k
                    angle = np.arctan2(v,u)
                    wire = np.abs(np.sin(angle*10))*radius*k/20 < .62
                    spoke = (radius>.855) | (radius<.09) | wire
                    rim = wheel_rgb[(k*(.5+.425*np.abs(np.sin(angle)))).astype(int),
                                    (k*(.5+.425*np.cos(angle))).astype(int)]
                    wheel_rgb = np.where(((radius>.09)&(radius<.855))[...,None],rim,wheel_rgb)
                    crops[n] = (wheel_rgb,0,0,k,k,1.9)
                    masks[n] = spoke
                    wheels.add(n[:-1])
    a = Atlas(crops,1024,masks=masks)
    _apply_alpha(a,masks,wheels,1024)
    return a


def build():
    start()
    a = atlas()
    mat = material('StreetOld',a,metal=.35)
    root = pivot('StreetOld',(0,0,0))
    for name,w,d,h,draw in PROPS:
        part = Part(a,name,w,d,h)
        draw(part)
        ob = part.m.build(name,mat,root)
        part.unfold_edges(ob)
        lo,hi = [V([fn(v.co[i] for v in ob.data.vertices) for i in range(3)]) for fn in (min,max)]
        centre = (lo+hi)/2
        centre.z = lo.z
        for v in ob.data.vertices:
            v.co -= centre
        ob.data.update()
        print('PROP',name,part.m.tris,tuple(round(q,4) for q in hi-lo))
        assert 40 <= part.m.tris <= (300 if draw in (cycle,scooter) else 200), name
    save('StreetOld','street_old')
    for suffix,size in [('',1024),('_RMA',512)]:
        path = ROOT/f'assets/street_old/StreetOld{suffix}.webp.import'
        if 'process/size_limit' not in path.read_text():
            with path.open('a') as f:
                f.write(f'process/size_limit={size}\n')


build()
