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
    'MailBag': (40,16,34,(20,8,33)),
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
    'FirstAidBox': (36,15,36,(18,7.5,34.5)),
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
    for i,(z,h) in enumerate(((0,13),(12.9,13),(25.8,15))):
        x = i*1.1
        d.shell([(z+t,x+r,r,48-x-r,34-r,1.5) for t,r in ((0,1),(1,0),(h-1,0),(h,1))])
    string = d.strip('T',.39,.46,.61,.55)
    for s in (-1,1):
        d.tube([(24,17,40),(24+5*s,17,43.5),(24+7*s,17,42),(24,17,41)],.5,5,string)


def bag(d):
    d.shell([(0,2,2,38,15,2),(2,1,1,39,16,2),(10,0,1,40,16,2),(28,2,3,38,14,2)])
    d.shell([(14,1,1,39,4,.6),(26,1.5,1.5,38.5,15,1),(28.5,2,3,38,14,1)])
    d.box(17.7,22.3,0,3,8,20,bevel=.4)
    d.handle(20,8,27,7,.95,d.strip('T',.36,.38,.64,.53))


def milk(d):
    def churn(pts,q):
        if abs(q.x)>.65 and max(p.z for p in pts)>.23:
            return d.strip('F',.28,.5,.72,.9)(pts,q)
        return d.paint(pts,q)
    d.turn([(0,13),(28,12.7),(35,8.5),
            (40.4,9.4),(42,9.4),(43,7.8)],14,churn)
    steel = d.strip('F',.24,.49,.75,.87)
    d.handle(16,13,42,4,.55,steel)
    for s in (-1,1):
        d.tube([(16+s*x,y,z) for x,y,z in ((12,9,25),(15,9,33),(15,17,33),(12,17,25))],1,4,steel)


def sack(d):
    levels = [(0,19,8),(3,20,12),(14,18,14),(29,17,13),(37,15,11),
              (42,11,9),(45,5,5),(48,5,5),(54,9,7)]
    d.m.loft([[d.p(20+a*math.cos(t),14+b*math.sin(t),z+(i%2 if z==54 else 0))
               for i in range(16) for t in [math.tau*i/16]] for z,a,b in levels])


def case(d):
    red = d.name=='ToolBox'
    w,y,z = d.w,d.d,d.h-(6 if red else 8)
    seam = z*(.64 if red else .81)
    d.shell([(0,.4,1,w-.4,y,1),(seam,.4,1,w-.4,y,1)])
    d.shell([(seam-.2,0,.6,w,y,1),(z-2,0,.6,w,y,1),(z,1,2,w-1,y-1,1)])
    d.handle(w/2,y/2,z-1,w*.17,1.25,d.strip('T',.36,.43,.64,.54))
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
    d.shell([(0,1,1,33,15,2),(2,0,0,34,16,2),(33,0,0,34,16,2),(35,2,1,33,15,2)])
    d.tube([(10,8,33),(16,8,40.5),(29,8,40.5),(32,8,38),(32,8,33)],1.5,8,
           d.strip('F',.47,.02,.76,.05))
    d.m.lathe(d.p(7,8,33),(-.33,0,.94),[(0,.045),(.045,.045),(.046,.049),(.065,.049)],16,None,True)


def board(d):
    d.box(6,139,16,26,37,110)
    wood = d.strip('B',.12,.09,.84,.23)
    for x in (10,135):
        d.box(x-10,x+10,0,42,0,8,wood)
        d.box(x-4,x+4,17,25,7,39,wood)
        d.box(x-4,x+4,25,29,37,89,wood)
    for z in (43,78):
        d.box(13,132,25,27,z,z+6,wood)


def stall(d):
    blue = d.strip('B',.18,.68,.82,.92)
    for x in (10,150):
        for y in (18,82):
            d.box(x-4,x+4,y-4,y+4,0,151+y*.23,blue)
    d.box(9,151,15,85,5,71)
    def counter(pts,q):
        if q.z>.9: return d.strip('U',.14,.15,.85,.85)(pts,q)
        return d.paint(pts,q)
    d.box(3,157,10,88,69,75,counter)
    d.section(0,160,[(0,142),(90,151),(90,180),(0,160)])


def camera(d):
    alloy = d.strip('F',.465,.53,.53,.86)
    for x,y in ((3,67),(69,67),(36,3)):
        # Horizontal end rings ensure a flat foot on all three slopes.
        d.m.loft([[d.p(u+r*math.cos(i*math.pi/3),v+r*math.sin(i*math.pi/3),z)
                   for i in range(6)] for u,v,r,z in
                  ((x,y,3,0),(x,y,3,5),(36+(x-36)*.11,35+(y-35)*.11,3,76))],alloy)
    black = d.strip('B',.22,.13,.78,.24)
    d.turn([(72,8),(80,8),(81,5),(95,5)],10,black)
    d.box(10,62,23,43,92,125,bevel=2)
    d.box(28,44,25,38,124,132)
    def lens(pts,q):
        return d.project('F',pts) if q.y<-.9 else black(pts,q)
    d.m.lathe(d.p(36,24,107),(0,-1,0),[(0,.11),(.22,.12)],14,lens,True)


def barrier(d):
    steel = d.strip('F',.089,.4,.119,.9)
    for x in (17.5,162.5):
        d.box(x-17.5,x+17.5,0,45,0,5,d.strip('T',.009,.08,.043,.88))
        d.box(x-4,x+4,19,26,4,88,steel)
    d.box(8,172,16,21,58,87)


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
    d.turn([(0,26),(10,26),(15,10),(18,5),(23,4),(24,2.4),
            (170,2.4),(175,5),(180,1)],14,metal,26)
    d.m.loft([[d.p(x,y+a,z) for a,z in ((-1,b),(1,b),(1,t),(-1,t))]
              for x,y,b,t in ((27,26,109,165),(58,28,106,161),(94,31,105,158),
                              (131,28,104,156),(148,26,104,157))])


def gate(d):
    # The semicircular ends of the lintel share the columns' last rings.
    rings = []
    for x,z,angle in ((54,0,0),(54,286,0),(61.5,314,30),(82,334.5,60),
                      (110,342,90),(490,342,90),(518,334.5,120),(538.5,314,150),
                      (546,286,180),(546,0,180)):
        a = math.radians(angle)
        rings.append([d.p(x+54*math.cos(t)*math.cos(a),54+55.39*math.sin(t),
                          z-54*math.cos(t)*math.sin(a)) for i in range(14)
                      for t in [math.tau*i/14]])
    def fabric(pts,q):
        if min(p.z for p in pts)>2.8 and abs(q.z)>.6:
            return d.project('T' if q.z>0 else 'U',pts)
        if abs(q.x)>.6:
            return d.strip('R' if q.x>0 else 'L',.19,.24,.81,.88)(pts,q)
        return d.paint(pts,q)
    d.m.loft(rings,fabric)


def post(d):
    d.turn([(0,16),(5,16),(7,9),(8,7),(19,7),(21,6),(68,6),(70,5),(72,2)])


def cricket(d):
    d.shell([(0,.2,4,12,8,1),(49,0,4,12,8,1),(54,4,4,8,8,.7)])
    d.turn([(53,2.1),(77,2.1),(78,1.5)],10,d.strip('F',.08,.06,.11,.26),6)
    for x in (21,32,42):
        d.turn([(0,2),(54,2)],7,d.strip('F',x/62-.02,.36,x/62+.02,.94),x)
    d.bar((19,6,54),(44,6,54),1.45,d.strip('F',.32,.27,.69,.29),6)
    d.turn([(0,1.8),(3.4,5.5),(8.2,5.5),(11.6,1.8)],14,
           d.strip('F',.84,.86,.96,.975),56)


BUILDERS = [crate,fish_crate,parcels,bag,milk,
            sack,case,spare,fuel,board,
            stall,camera,barrier,megaphone,trophy,
            cash,flag,gate,post,cricket]


def build():
    start()
    mat = material('MissionProps',a:=atlas(),metal=.38)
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
