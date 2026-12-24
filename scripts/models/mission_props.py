"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/mission_props.py
Six views per row, front, right, back, left, top, underside.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0,str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot, save, start

# Width, depth, height and optional hand centre from left, front and ground (cm).
PARTS = {
    'CrateWood': (60,42,42,(30,21,32)),
    'CrateFish': (60,36,32,(30,18,25)),
    'ParcelStack': (48,34,44,(24,17,14)),
    'MailBag': (40,16,34,(20,9.8,32.65)),
    'MilkCan': (32,26,46,(16,13,34)),
    'SackRice': (40,28,55,(20,14,46)),
    'ToolBox': (44,22,27,(22,11,25.8)),
    'TyreSpare': (64,19,64,(32,9.5,56)),
    'FuelCan': (34,16,42,(21,8,40.7)),
    'SchoolBoard': (145,42,110,None),
    'MarketStall': (160,90,180,None),
    'CameraTripod': (72,70,132,None),
    'PoliceBarrier': (180,45,88,None),
    'Megaphone': (24,28,30,(12,17,6)),
    'TrophyCup': (25,15,28,(12.5,7.5,11)),
    'CashBundle': (16,4,8,(8,2,4)),
    'FlagPole': (148,52,180,None),
    'StartGate': (600,108,396,None),
    'CheckPost': (32,32,72,None),
    'CricketKit': (62,12,78,None),
    'BoxingBag': (64,64,146,None),
    'FirstAidBox': (36,15,36,(18,7.5,34.1)),
    'WheelBarrow': (62,125,73,None),
    'Loudspeaker': (46,38,74,None),
    'FestivalLamp': (32,32,72,None),
}


def atlas():
    crops, masks = {}, {}
    for i,(name,(w,d,h,_)) in enumerate(PARTS.items()):
        if i%5==0:
            sheet = Sheet(f'props/mission_{i//5+1}.webp',rows=5,limit=.035)
        k = min(240/max(w,d),190/max(d,h))
        for j,key in enumerate('FRBLTU'):
            a,b = (w,d) if j>=4 else (d if j%2 else w,h)
            a,b = round(a*k),round(b*k)
            x,y = j*256+128-a//2,round((i%5+.5)*1024/5)-b//2
            rgb,mask = sheet.cut((x,y,x+a,y+b),True)
            masks[name+key] = mask
            crops[name+key] = (rgb,0,0,a,b,.65 if key=='U' else 1)
    return Atlas(crops,1024,masks=masks)


class Prop(Drawing):
    def tube(self,points,r,n=6,paint=None):
        self.m.tube([self.p(*p) for p in points],r*self.k,n,paint)

    def turn(self,profile,n=16,paint=None,x=None,y=None):
        self.m.lathe(self.p(self.w/2 if x is None else x,self.d/2 if y is None else y,0),
                     (0,0,1),[(z*self.k,r*self.k) for z,r in profile],n,paint,True)

    def shell(self,levels,paint=None):
        rings = []
        for z,x,y,a,b,e in levels:
            rings.append([self.p(u,v,z) for u,v in
                          ((x+e,y),(a-e,y),(a,y+e),(a,b-e),(a-e,b),(x+e,b),(x,b-e),(x,y+e))])
        self.m.loft(rings,paint,flat=True)

    def handle(self,x,y,z,half,r,paint):
        self.tube([(x-half,y,z),(x-half,y,self.h-2*r),(x-half+r,y,self.h-r),
                   (x+half-r,y,self.h-r),(x+half,y,self.h-2*r),(x+half,y,z)],r,5,paint)


def crate(d):
    for x in (0,53):
        for y in (0,35):
            d.box(x,x+7,y,y+7,0,42)
    for z,h in ((.5,10),(12.5,8),(22.5,8),(33,8.5)):
        for y in (1,38):
            d.box(6,54,y,y+3,z,z+h)
        for x in (1,56):
            d.box(x,x+3,6,36,z,z+h)
    for z in (1,39):
        d.box(3,57,3,39,z,z+2)


def fish_crate(d):
    d.shell([(0,2,2,58,34,1.6),(2,1.5,1,58.5,35,1.6),(25,1,1,59,35,1.6)])
    d.shell([(24,.5,.5,59.5,35.5,2),(28,.5,.5,59.5,35.5,2),
             (29,1,1,59,35,2),(32,2,2,58,34,2)])
    for x in (10,44):
        d.box(x,x+6,0,2,22,28,bevel=.5)
        d.box(x,x+6,34,36,22,28,bevel=.5)


def parcels(d):
    for i,(z,h) in enumerate(((0,13),(12.9,13),(25.8,16.2))):
        x = i*1.05
        d.shell([(z+t,x+r,r+i*.65,48-x-r,34-r-i*.65,1.5) for t,r in ((0,1),(1,0),(h-(5 if i==2 else 1),0),(h,8 if i==2 else 1))])
    string = d.strip('T',.39,.46,.61,.55)
    for s in (-1,1):
        d.tube([(24,17,41),(24+5*s,17+s*2.4,43.5),(24+7*s,17+s*2.6,42),(24,17,41.9)],.5,5,string)


def bag(d):
    d.shell([(0,2,2,38,15,2),(2,1,1.7,39,16,2),(10,0,1,40,16,2),(28,2,4.8,38,14,2)])
    d.shell([(14,1,1,39,4,.6),(26,1.5,4.6,38.5,15,1),(28.5,2,4.6,38,14,1)])
    d.box(17.7,22.3,0,3,8,20,bevel=.4)
    d.handle(20,9.8,27,7,1.35,d.strip('T',.36,.38,.64,.53))


def milk(d):
    def churn(pts,q):
        if abs(q.x)>.65:
            # Use the side's steel either side of the bail, keeping the rolled rims.
            if min(p.z for p in pts)>.26 and max(p.z for p in pts)<.41:
                return [d.uv('F',.5+p.y*1.8,1-p.z/.46) for p in pts]
            key = 'R' if q.x>0 else 'L'
            return [d.uv(key,.5+(1 if q.x>0 else -1)*p.y*2.3,1-p.z/.46)
                    for p in pts]
        return d.paint(pts,q)
    d.turn([(0,13),(28,12.7),(35,8.5),
            (40.4,9.4),(42,9.4),(43,7.8)],14,churn)
    steel = d.strip('F',.24,.49,.75,.87)
    d.handle(16,13,42,4,.55,steel)
    for s in (-1,1):
        d.tube([(16+s*x,y,z) for x,y,z in ((12,9,25),(15,9,34.5),(15,17,34.5),(12,17,25))],1,4,steel)


def sack(d):
    levels = [(0,19,6),(4,20,11),(14,18,14),(29,17,13),(37,15,11),
              (42,11,9),(45,5,5),(48,5,5),(54,9,8)]
    d.m.loft([[d.p(20+a*math.cos(t),14+(.5 if z>=37 or z==4 else 0)+b*math.sin(t),z+(i%2 if z==54 else 0))
               for i in range(16) for t in [math.tau*i/16]] for z,a,b in levels])


def case(d):
    red = d.name=='ToolBox'
    w,y,z = d.w,d.d,d.h-(6 if red else 8)
    seam = z*(.64 if red else .81)
    d.shell([(0,.4,1,w-.4,y,1),(seam,.4,1,w-.4,y,1)])
    d.shell([(seam-.2,0,.6,w,y,1),(z-2,0,.6,w,y,1),(z,1,3,w-1,y-2,1)])
    d.handle(w/2,y/2 if red else 7.5,z-1,w*(.17 if red else .19),1.25 if red else 1.9,
             d.strip('F',.37,.03,.63,.067))
    for x in (.21*w,.79*w):
        d.box(x-2,x+2,0,1.5,seam-4,seam+2,bevel=.35)


def spare(d):
    rings = []
    for r,y in ((17,2),(20,0),(28,0),(32,3),(32,16),(28,19),(20,19),(17,17)):
        rings.append([d.p(32+r*math.cos(i*math.pi/8),y,32+r*math.sin(i*math.pi/8))
                      for i in range(16)])
    def rubber(pts,q):
        if abs(q.y)>.6:
            return d.paint(pts,q)
        if max(math.hypot(p.x,p.z-.32) for p in pts)<.23:
            return d.strip('F',.14,.35,.21,.65)(pts,q)
        return d.paint(pts,q)
    for a,b in zip(rings,rings[1:]+rings[:1]):
        for i in range(16):
            d.m.face([a[i],a[i-1],b[i-1],b[i]],rubber)


def fuel(d):
    d.shell([(0,1,1,33,15,2),(2,0,0,34,16,2),(33,0,0,34,16,2),(36.5,2,1,33,15,2)])
    d.tube([(10,8,33),(16,8,40.5),(29,8,40.5),(32,8,38),(32,8,33)],1.5,8,
           d.strip('F',.47,.02,.76,.05))
    d.m.lathe(d.p(7,8,33),(-.4,0,.92),[(0,.045),(.045,.045),(.046,.057),(.065,.057)],16,None,True)


def board(d):
    d.box(6,139,16,26,37,110)
    wood = d.strip('B',.12,.09,.84,.23)
    for x in (12,133):
        u = 7 if x==12 else 138
        d.box(u-7,u+7,0,42,0,8,wood)
        d.box(x-11,x+11,15,27,1,10,wood)
        d.box(x-4.5,x+4.5,17,25,7,39,wood)
        d.box(x-3,x+3,25,27,37,89,wood)
    for z in (43,78):
        d.box(13,132,25,27,z,z+6,wood)


def stall(d):
    blue = d.strip('B',.18,.68,.82,.92)
    for x in (12,148):
        for y in (18,82):
            d.box(x-6,x+6,y-4,y+5,0,144+y*.115,blue)
    d.box(6,154,15,85,5,71)
    def counter(pts,q):
        if q.z>.9: return d.strip('U',.14,.15,.85,.85)(pts,q)
        return d.paint(pts,q)
    d.box(3,157,10,88,69,75,counter)
    def canopy(pts,q):
        if abs(q.x)>.75:
            return d.strip('T',.04,.04,.13,.96)(pts,q)
        return d.paint(pts,q)
    d.m.loft([[d.p(x,y,z) for x,y,z in level] for level in (
        ((0,0,142),(160,0,142),(160,90,151),(0,90,151)),
        ((7,0,157),(153,0,157),(149,89,180),(11,89,180)))],canopy)


def camera(d):
    alloy = d.strip('F',.465,.53,.53,.86)
    for x,y in ((3,67),(69,67),(36,3)):
        # Horizontal end rings ensure a flat foot on all three slopes.
        d.m.loft([[d.p(u+r*math.cos(i*math.pi/3),v+r*math.sin(i*math.pi/3),z)
                   for i in range(6)] for u,v,r,z in
                  ((x,y,3,0),(x,y,3,5),(36+(x-36)*.11,35+(y-35)*.11,3,76))],alloy)
    black = d.strip('B',.22,.13,.78,.24)
    d.turn([(72,7),(80,7),(81,4),(95,4)],10,black)
    def housing(pts,q):
        if abs(q.y)>.9:
            return d.paint(pts,q)
        return black(pts,q)
    d.box(10,62,28,46,92,125,housing,bevel=4)
    d.box(28,44,29,41,124,132,housing)
    def lens(pts,q):
        return d.project('F',pts) if q.y<-.9 else black(pts,q)
    d.m.lathe(d.p(36,29,107),(0,-1,0),[(0,.11),(.26,.12)],14,lens,True)


def barrier(d):
    steel = d.strip('F',.089,.4,.119,.9)
    for x in (17.5,162.5):
        shoe = d.strip('T',.009,.08,.043,.88)
        u = 6 if x<90 else 174
        d.box(u-6,u+6,0,45,0,5,shoe)
        d.box(x-16,x+16,18,26,.3,5.5,shoe)
        d.box(x-4,x+4,19,27,4,88,steel)
    d.box(8,172,15,22,58,88)


def megaphone(d):
    cream = d.strip('R',.12,.27,.47,.45)
    blue = d.strip('R',.69,.25,.88,.51)
    def horn(pts,q):
        if abs(q.y)>.92: return d.paint(pts,q)
        if max(p.y for p in pts)<.035 and q.y<0: return cream(pts,q)
        return d.paint(pts,q)
    d.m.lathe(d.p(12,0,18),(0,1,0),[(z*.01,r*.01) for z,r in
              ((15,2),(6,7),(0,11),(0,12),(1.6,12),(10,6),(18,5),
               (19,5.6),(25,5.6),(28,3))],14,horn,True)
    d.section(10,14,[(13,0),(18,0),(21,14),(16,14)],blue)
    d.box(11,13,12,16,7,13,d.strip('R',.46,.63,.51,.72))


def trophy(d):
    d.box(6,19,1,14,0,1.5)
    d.box(7,18,2,13,1.4,6.5)
    gold = d.strip('F',.32,.14,.68,.34)
    def bowl(pts,q):
        if q.z>.35 or q.z<-.3: return gold(pts,q)
        return d.paint(pts,q)
    d.turn([(6,4),(9,2),(13,2),(17,6),(27,7.5),(27,6.6),(17,4.8)],14,bowl)
    for s in (-1,1):
        d.tube([(12.5+s*x,7.5,z) for x,z in
                ((5,16),(10,20),(12,24),(11,27),(8,27),(7,24))],.5,3,gold)


def cash(d):
    d.box(0,16,.1,3.9,.1,7.9,bevel=.25)
    d.box(6.8,9.2,0,4,0,8,bevel=.15)


def flag(d):
    brass = d.strip('R',.46,.11,.52,.8)
    def metal(pts,q):
        if max(p.z for p in pts)<.25:
            if abs(q.z)>.6: return d.strip('U',.22,.20,.78,.80)(pts,q)
            return d.paint(pts,q)
        return brass(pts,q)
    d.turn([(0,26),(10,26),(15,16),(20,6),(23,4),(24,2.4),
            (170,2.4),(175,5),(180,1)],14,metal,26)
    d.m.loft([[d.p(x,y+a,z) for a,z in ((f-1,b),(f+1,b),(1-f,t),(-1-f,t))]
              for x,y,b,t,f in ((27,26,109,165,0),(58,27,106,161,2),(94,26,105,158,5),
                              (131,26,104,156,2),(148,27,104,157,0))])


def gate(d):
    # The semicircular ends of the lintel share the columns' last rings.
    rings = []
    # A spherical outer bend and a mitred inner joint share the same seam.
    for side,steps in ((1,range(-1,5)),(-1,range(4,-2,-1))):
        for step in steps:
            ring = []
            for i in range(14):
                t = math.tau*i/14
                r = 54*math.cos(t)
                angle = max(0,step)*math.pi/8
                if step<0:
                    x,z = 54-r,0
                elif r<0:
                    x,z = 54-r,342+1.13*r
                else:
                    x,z = 54-r*math.cos(angle),342+r*math.sin(angle)
                ring.append(d.p(x if side==1 else 600-x,54+55.39*math.sin(t),z))
            rings.append(ring)
    def fabric(pts,q):
        if min(p.z for p in pts)>2.8 and abs(q.z)>.6:
            return d.project('T' if q.z>0 else 'U',pts)
        if abs(q.x)>.6:
            return d.strip('R' if q.x>0 else 'L',.19,.24,.81,.88)(pts,q)
        return d.paint(pts,q)
    d.m.loft(rings,fabric)


def post(d):
    d.turn([(0,16),(6,16),(8,9),(8.5,7),(19,7),(21,6),(68,6),(70,5),(72,2)])


def cricket(d):
    d.shell([(0,.2,4,12,8,1),(49,0,4,12,8,1),(54,4,4,8,8,.7)])
    d.turn([(53,2.1),(77,2.1),(78,1.5)],10,d.strip('F',.08,.06,.11,.26),6)
    for x in (21,32,42):
        d.turn([(0,2),(54,2)],7,d.strip('F',x/62-.02,.36,x/62+.02,.94),x)
    d.bar((19,6,54),(44,6,54),1.45,d.strip('F',.32,.27,.69,.29),6)
    d.turn([(0,1.8),(3.4,5.5),(8.2,5.5),(11.6,1.8)],14,
           d.strip('F',.84,.86,.96,.975),56)


def boxing(d):
    def leather(pts,q):
        if q.z>.6 and max(p.z for p in pts)<.5:
            return d.strip('U',.22,.23,.78,.77)(pts,q)
        return d.paint(pts,q)
    d.turn([(0,27),(5,32),(23,31),(28,28),(30,7),(49,7),(51,18),(56,20),
            (135,19),(142,16),(146,10)],13,leather)


def barrow(d):
    def basin(pts,q):
        if q.z>.4:
            return d.strip('T',.28,.4,.72,.76)(pts,q)
        if q.z<-.4:
            return d.strip('U',.31,.43,.69,.63)(pts,q)
        return d.paint(pts,q)
    # Narrow bow over the wheel, full width at the handles.
    d.m.loft([[d.p(31+s*x,y,z) for s,side in ((1,profile),(-1,reversed(profile)))
               for x,y in side] for z,profile in (
        (33,((10,32),(17,37),(21,66),(16,71))),
        (57,((14,6),(26,26),(31,80),(25,89))),
        (60,((14,6),(26,26),(31,80),(25,89))),
        (60,((13,9),(24,27),(29,79),(24,87))),
        (35,((9,34),(15,38),(19,65),(15,69))))],basin,flat=True)
    def wheel(pts,q):
        if abs(q.x)>.9:
            return d.project('R' if q.x>0 else 'L',pts)
        return d.strip('F',.432,.55,.56,.93)(pts,q)
    d.bar((25,18,18),(37,18,18),18,wheel,16)
    steel = d.strip('T',.16,.15,.20,.26)
    d.bar((16,18,18),(46,18,18),2.4,steel)
    for s in (-1,1):
        x = 31+s*12
        d.tube([(x,18,18),(x,39,34),(x,72,34),(x+s*12,101,68),
                (x+s*10,124,71)],2,5,steel)
        first = len(d.m.v)
        d.tube([(x,53,34),(x+s*7,72,2),(x+s*7,77,2),(x,74,35)],2,4,steel)
        base = min(v.z for v in d.m.v[first:])
        for v in d.m.v[first:]:
            if v.z < .1:
                v.z -= base


def speaker(d):
    d.box(0,46,0,38,0,74,bevel=2)
    for x in (0,41):
        for z in (0,69):
            d.box(x,x+5,0,5,z,z+5,bevel=1)
    d.m.lathe(d.p(23,1,25),(0,-1,0),[(0,.18),(.013,.18),(.014,.15)],16,None,True)


def lamp(d):
    d.turn([(0,14),(3,14),(11,9),(15,4),(24,3),(30,4),(41,2),
            (47,10),(50,16),(51,4),(58,2)],10)
    gold = d.strip('F',.4,.65,.59,.84)
    d.turn([(56,2),(61,5),(64,3)],5,gold)
    d.tube([(22,16,70),(20,16,64),(16,16,60),(13,16,67),(10,16,65)],1.9,4,gold)
    d.turn([(65,1.5),(70,2),(72,.5)],4,gold,13)


BUILDERS = [crate,fish_crate,parcels,bag,milk,
            sack,case,spare,fuel,board,
            stall,camera,barrier,megaphone,trophy,
            cash,flag,gate,post,cricket,
            boxing,case,barrow,speaker,lamp]


def build():
    start()
    a = atlas()
    mat = material('MissionProps',a,metal=.38)
    root = pivot('MissionProps',(0,0,0))
    for (name,(w,depth,h,grip)),draw in zip(PARTS.items(),BUILDERS):
        d = Prop(Mesh(None),a,name,w,depth,h,.01)
        draw(d)
        at = d.p(*grip) if grip else V()
        ob = d.m.build(name,mat,root,at)
        ob.location = V()
        d.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,d.m.tris,tuple(round(v,4) for v in ob.dimensions))
        assert 40 <= d.m.tris <= 300,name
        assert abs(min(v.co.z for v in ob.data.vertices)+at.z)<.0001,name
    bpy.data.images['MissionProps_RMA'].scale(512,512)
    save('MissionProps','mission_props')
    for suffix,size in (('',1024),('_RMA',512)):
        path = ROOT/f'assets/mission_props/MissionProps{suffix}.webp.import'
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as f:
                print('process/size_limit='+str(size),file=f)


if __name__=='__main__':
    build()
