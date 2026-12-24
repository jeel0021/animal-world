"""Build Traffic with blender -b --factory-startup --python-exit-code 1 -P scripts/models/traffic.py.

Side profile stations are (distance from nose, height from ground) in
drawing pixels. +X is vehicle left as in car.py, the nose points down -Y.
The six views are registered to the same physical box before projection.
"""
import json
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from traffic_cab import cab
from prop_kit import Atlas, Drawing, Mesh, ROOT, V, bpy, material, np, picture, pivot, save, start

# Name, sheet, length, body width, height, budget. The axle table gives
# station, radius in the side drawing, half track and tyre width in metres.
# The last six boxes are the two sides, front, back, roof and underside.
FLEET = [
    ('CityBus','bus',10.5,2.5,3.34,1600,
     [('F',217,37,1.08,.28),('R',541,37,1.08,.28),('RI',541,37,.785,.28)],
     [(31,75,748,309),(788,75,1505,309),(247,355,522,670),(1009,355,1284,670),(31,758,747,948),(791,755,1516,950)]),
    ('CargoTruck','truck',7.5,2.42,3.32,1700,
     [('F',115,52,1.01,.28),('R',525,52,1.04,.28),('RI',525,52,.74,.28)],
     [(47,26,732,331),(804,26,1490,331),(249,361,519,675),(1001,364,1302,675),(38,734,736,976),(802,734,1500,976)]),
    ('MiniVan','van',3.7,1.56,1.91,1300,
     [('F',140,53,.67,.18),('R',492,53,.67,.18)],
     [(101,13,710,337),(826,13,1435,337),(245,351,530,675),(1008,351,1294,675),(78,716,691,984),(845,711,1458,988)]),
    ('TaxiCar','taxi',4.32,1.7,1.68,1500,
     [('F',123,58,.70,.18),('R',540,58,.70,.18)],
     [(40,29,737,312),(799,29,1496,312),(223,354,550,665),(982,354,1318,665),(46,718,721,983),(804,718,1499,982)]),
    ('TempoVan','tempo',3.32,1.5,1.79,1300,
     [('F',48,48,0,.15),('R',443,52,.62,.18)],
     [(104,12,700,334),(836,12,1432,334),(267,351,502,675),(1006,351,1297,673),(87,715,677,983),(838,710,1448,984)]),
    ('WaterTanker','tanker',7,2.42,2.96,1900,
     [('F',126,54,1.02,.28),('R',525,54,1.05,.28),('RI',525,54,.75,.28)],
     [(28,16,726,311),(810,16,1508,311),(260,341,511,676),(1011,341,1290,676),(38,735,741,967),(808,729,1500,969)]),
    ('DeliveryScooter','scooter',1.9,.70,1.23,1100,
     [('F',63,62,0,.10),('R',402,62,0,.10)],
     [(146,9,670,342),(866,9,1390,342),(291,360,479,680),(1058,360,1244,680),(68,701,704,991),(835,705,1468,995)]),
    ('Tractor','tractor',6.8,2.02,2.36,1900,
     [('F',44,.375*689/6.8,.72,.20),('R',251,.675*689/6.8,.77,.44),('T',566,49,.84,.30)],
     [(57,52,746,294),(790,52,1479,294),(258,356,514,668),(1014,356,1290,668),(45,743,735,965),(811,741,1508,964)]),
]


def atlas():
    crops, masks = {}, {}
    for name,sheet,*_,bounds in FLEET:
        image = picture(f'vehicles/traffic_{sheet}.webp')
        for key,(l,t,r,b),scale in zip('RLFBTU',bounds,(1,1,.94,.87,.78,.53)):
            rgb = image[t:b,l:r].copy()
            if name=='CityBus' and key=='L':
                # Register the opposite elevation at both hubs and retain
                # the original tyre diameters on either side of each hub.
                columns = np.interp(np.arange(717),[0,134,218,458,542,716],
                                    [0,156,240,546,630,716])
                rgb = rgb[:,columns.round().astype(int)]
            mask = abs(rgb-.49).max(2)>.052
            # Retain neutral grey detail within panels and metal hubs.
            def enclosed(m,axis):
                return np.maximum.accumulate(m,axis) & np.flip(np.maximum.accumulate(np.flip(m,axis),axis),axis)
            mask |= enclosed(mask,0) & enclosed(mask,1)
            valid = mask.copy()
            for _ in range(5):
                for axis in (0,1):
                    for step in (-1,1):
                        take = ~valid & np.roll(valid,step,axis)
                        rgb[take] = np.roll(rgb,step,axis)[take]
                        valid |= take
            rgb[~valid] = rgb[mask].mean(0)
            masks[name+key] = mask
            crops[name+key] = (rgb,0,0,r-l,b-t,scale)
    return Atlas(crops,2048,masks=masks)


class Vehicle(Drawing):
    def __init__(self,a,spec):
        name,self.kind,self.length,self.width,self.height,self.limit,self.axles,bounds = spec
        l,t,r,b = bounds[0]
        super().__init__(Mesh(None),a,name,1,r-l,b-t,self.length/(r-l))
        self.kz = self.height/self.h
        self.dark = self.strip('U',.33,.42,.58,.57)
        _,c,r,*_ = self.axles[-1 if self.kind in ('tempo','scooter') else 0]
        self.rubber = self.strip('R',(c-.27*r)/self.d,1-1.90*r/self.h,
                                (c+.27*r)/self.d,1-1.74*r/self.h)
        if self.kind=='scooter':
            self.rubber = self.strip('R',.086,.952,.153,.966)
        self.distant = False

    def pt(self,x,y,z):
        return V((x*self.width/2,(y-self.d/2)*self.k,z*self.kz))

    def project(self,key,pts):
        def coords(p):
            u,v,t = .5+p.x/self.width,.5+p.y/self.length,1-p.z/self.height
            return dict(R=(v,t),L=(1-v,t),F=(u,t),B=(1-u,t),T=(v,u),U=(v,1-u))[key]
        return [self.uv(key,*coords(p)) for p in pts]

    def paint(self,pts,q):
        if self.kind=='scooter':
            y = sum(p.y for p in pts)/len(pts)
            if y<-.23 and q.y>.38:
                return self.strip('T',.315,.43,.399,.57)(pts,q)
            if y<-.23 and q.y<-.38 and max(p.z for p in pts)<.46:
                return self.strip('R',.075,.58,.149,.607)(pts,q)
            if y>.41 and max(p.z for p in pts)<.56 and abs(q.x)<.8:
                return self.rubber(pts,q)
            if y>.39 and q.y<-.55 and min(p.z for p in pts)>.69:
                return self.strip('T',.773,.28,.954,.70)(pts,q)
        if self.distant and abs(q.x)<.64 and max(p.z for p in pts)<self.height*.38:
            return self.project("U",pts) if q.z<-.95 else self.dark(pts,q)
        if abs(q.x)>.64:
            return self.project('R' if q.x>0 else 'L',pts)
        if abs(q.y)>.70:
            return self.project('F' if q.y<0 else 'B',pts)
        return self.project('T' if q.z>0 else 'U',pts)

    def box(self,y,Y,z,Z,w=1,x=0,paint=None,bevel=0):
        self.m.box(self.pt(x-w,y,z),self.pt(x+w,Y,Z),paint,bevel)

    def rod(self,a,b,r,paint=None,n=4):
        self.m.tube([self.pt(*a),self.pt(*b)],r,n,paint or self.dark)

    def profile(self,points,w=1,x=0,paint=None):
        self.m.loft([[self.pt(u,y,z) for y,z in points] for u in (x-w,x+w)],paint,flat=True)

    def shell(self,rows,paint=None):
        # Height, nose, tail, half width, end chamfer in drawing pixels.
        rings = []
        for z,y,Y,w,e in rows:
            a = w-e*self.k*2/self.width
            rings.append([self.pt(x,t,z) for x,t in ((-a,y),(a,y),(w,y+e),(w,Y-e),
                                                       (a,Y),(-a,Y),(-w,Y-e),(-w,y+e))])
        self.m.loft(rings,paint)

    def arch(self,y,Y,z,Z,axles,w=1):
        # The outer panel goes around each tyre. The narrower floor spans
        # the space between the wheels, leaving real wells at both sides.
        path = [(y,z)]
        for _,c,r,_,_ in axles:
            a = r+.069/self.k
            path += [(c-a,z)]
            path += [(c-a*math.cos(i*math.pi/8),(r+a*math.sin(i*math.pi/8))*self.k/self.kz) for i in range(9)]
            path += [(c+a,z)]
        path += [(Y,z),(Y,Z),(y,Z)]
        def panels(pts,q):
            if abs(q.x)>.9: return self.paint(pts,q)
            if abs(q.y)>.9 and (min(p.y for p in pts)<=self.pt(0,y,0).y or
                                max(p.y for p in pts)>=self.pt(0,Y,0).y):
                return self.paint(pts,q)
            return self.project("U",pts) if q.z<-.95 else self.dark(pts,q)
        if self.kind=='taxi':
            # Pull the lower panel corners in to meet the rounded bonnet and boot.
            self.profile([(y+24,z),*path[1:-3],(Y-24,z),(Y-24,Z),(y+24,Z)],w,paint=panels)
            for tip,base in ((y,y+24),(Y,Y-24)):
                self.m.loft([[self.pt(x,t,h) for x,h in [(-u,z),(u,z),(u,Z),(-u,Z)]]
                             for u,t in ((.8,tip),(1,base+(.4 if tip<base else -.4)))])
        else:
            self.profile(path,w,paint=panels)
        self.box(y+3,Y-3,z+2,Z-2,.475,paint=lambda p,q: self.project("U",p) if q.z<-.95 else self.dark(p,q))

    def fender(self,c,r,w,x=0):
        def arc(extra):
            radius = r+extra/self.k
            return [(c+radius*math.sin(a),(r+radius*math.cos(a))*self.k/self.kz)
                    for a in np.linspace(-.64 if self.kind=="scooter" and c<100 else -.79 if c<100 else -1.18,1.18,7)]
        self.profile(arc(.068)+arc(.097)[::-1],w,x,self.rubber if self.kind=='tempo' or (self.kind=='scooter' and c>100) else None)

    def mirrors(self,y,z,size):
        reach = 1.025 if self.kind=="taxi" else 1.13
        for sign in (-1,1):
            self.rod((.72*sign,y+size*.86,z+size*.38),(reach*sign,y,z+size*.4),size*self.k*.06)
            self.box(y-size*.15,y+size*.15,z-size*.55,z+size*.55,.06,reach*sign,self.dark)

    def bed(self,y,Y,z,Z,w=1):
        wood = self.strip('T',(y+12)/self.d,.19,(Y-12)/self.d,.81)
        self.box(y,Y,z,z+10,w,paint=wood)
        for s in (-1,1):
            self.box(y,Y,z+4,Z,.04*w,.96*w*s)
        planks = self.strip('R',(y+15)/self.d,1-(Z-6)/self.h,(Y-12)/self.d,1-(z+9)/self.h)
        self.box(y,y+9,z+4,Z,.94*w,paint=planks)
        self.box(Y-9,Y,z+4,Z,.94*w,paint=lambda p,q: planks(p,q) if q.y<-.7 else self.paint(p,q))

    def wheel(self,c,r,x,width,suffix,parent,mat):
        hub = self.pt(0,c,0)
        hub.x,hub.z = x,r*self.k
        radius = hub.z
        # A fork covers the front hub on the drawing. Sample the unobstructed rear.
        _,cy,rr,*_ = self.axles[-1] if self.kind in ('tempo','scooter') else (None,c,r)
        def paint(pts,q):
            if abs(q.x)>.72 and self.kind=='scooter':
                # Take the two clean lower quadrants of the front wheel.
                # The fork masks the other half of the hub in both elevations.
                return [self.uv('R',(63+.94*(p.y-hub.y)/self.k)/self.d,
                                1-(62-.94*abs(p.z-radius)/self.k)/self.h) for p in pts]
            if abs(q.x)>.72:
                # Project both faces on one circular patch, inset from the tyre edge.
                return [self.uv('R',(cy+.94*rr*(p.y-hub.y)/radius)/self.d,
                                1-(rr+.94*rr*(p.z-radius)/radius)/self.h) for p in pts]
            return self.rubber(pts,q)
        m = self.m if self.distant else Mesh(paint)
        h = width/2
        shoulder = min(.028,width*.18)
        profile = [(-h+.03,.59*radius),(-h,.87*radius),(-h+shoulder,radius),
                   (h-shoulder,radius),(h,.87*radius),(h-.03,.59*radius)]
        segments = 14 if self.kind in ('bus','truck','tanker','tractor') else 16
        if self.distant:
            profile = [(-h,radius),(h,radius)]
            segments = 8
        edge = m.edge
        m.edge = 0
        m.lathe(hub,(1,0,0),profile,segments,paint,caps=self.kind!='scooter')
        if self.kind=='scooter':
            # Split at the diameter so triangles never cross the mirrored UV seam.
            for sign,(offset,rad) in ((-1,profile[0]),(1,profile[-1])):
                for start in (-math.pi/2,math.pi/2):
                    angles = np.linspace(start,start+math.pi,segments//2+1)
                    m.face([hub+V((offset,-rad*math.sin(t),rad*math.cos(t))) for t in angles[::sign]],paint,True)
        m.edge = edge
        if self.distant:
            return 0
        ob = m.build(self.name+'_Wheel_'+suffix,mat,parent,hub)
        assert abs(min(v.co.z+hub.z for v in ob.data.vertices))<1e-5
        print('HUB',self.name,suffix,tuple(round(q,4) for q in hub))
        return m.tris

    def wheels(self,parent,mat):
        total = 0
        for label,c,r,track,width in self.axles:
            if self.distant and label=='RI':
                continue
            if self.distant and label=='R' and self.axles[-1][0]=='RI':
                pair = track-self.axles[-1][3]
                track -= pair/2
                width += pair
            for sign,side in (((1,'L'),(-1,'R')) if track else ((0,''),)):
                total += self.wheel(c,r,sign*track,width,label+side,parent,mat)
        return total


def bus(d):
    d.arch(5,712,24,84,d.axles[:2])
    d.shell([(82,5,712,1,7),(111,5,712,1,8),(198,16,710,.98,10),
             (214,19,707,.94,12),(221,26,698,.86,14)])
    for y,Y in ((158,284),(551,631)):
        d.box(y,Y,219,234,.57,bevel=.07)
    for y in (52,355):
        d.box(y,y+44,219,226,.27)
    d.box(0,20,30,52,1,bevel=.05)
    d.box(699,717,32,57,1,bevel=.05)
    d.mirrors(7,161,28)
    for y in (96,408):
        d.box(y,y+76,26,201,.018,.993)
    for s in (-1,1):
        for y in (258,581):
            d.box(y,y+3,14,46,.14,s*.84,d.dark)
    for y in (217,541):
        d.rod((-.89,y,37),(.89,y,37),.12)
    d.box(58,649,23,33,.48)
    for sign in (-1,1):
        d.box(1,6,62,81,.19,.685*sign,bevel=.02)
        d.box(710,715,52,109,.074,.907*sign,bevel=.02)


def car(d):
    taxi = d.kind=='taxi'
    if taxi:
        d.arch(19,679,55,138,d.axles)
        d.shell([(136,19,679,1,22),(153,28,674,.99,31),(177,58,642,.95,36),
                 (190,204,572,.92,21),(248,253,529,.81,19),(272,279,497,.74,21),
                 (283,323,461,.62,15)])
        d.box(0,48,71,98,1,bevel=.075)
        d.box(656,697,76,98,1,bevel=.06)
        d.mirrors(240,199,16)
        for sign in (-1,1):
            # Lamp bezels, bumper guards, tail lenses and sill trim.
            d.m.lathe(d.pt(.728*sign,22,143),(0,1,0),[(-.038,.092),(-.02,.119),(.088,.119)],12,caps=True)
            d.box(662,682,108,164,.072,.776*sign,bevel=.02)
            for y in (0,684):
                d.box(y,y+13,66,111,.043,.544*sign,bevel=.012)
            d.box(198,468,56,65,.037,.972*sign)
        for _,c,r,*_ in d.axles:
            d.rod((-.84,c,r),(.84,c,r),.072)
        d.box(12,25,99,142,.49,bevel=.03)
        d.box(100,607,47,70,.46)
    else:
        d.arch(11,600,52,125,d.axles)
        d.shell([(124,11,600,1,12),(175,15,598,.98,12),(205,38,590,.95,13),(292,119,564,.87,14),
                 (310,137,557,.81,14),(324,195,521,.69,16)])
        d.box(0,40,58,114,1,bevel=.054)
        d.box(583,609,61,103,1,bevel=.04)
        d.mirrors(94,226,31)
        for sign in (-1,1):
            d.box(10,17,126,162,.17,.71*sign,bevel=.012)
            d.box(596,603,113,175,.095,.855*sign,bevel=.013)
            for y in (196,548):
                d.box(y,y+5,28,73,.128,.837*sign,d.dark)
        for _,c,r,*_ in d.axles:
            d.rod((-.88,c,r),(.88,c,r),.064)
        d.box(55,565,48,64,.47)
        d.box(286,332,321,324,.49)
        d.box(386,430,321,324,.49)


def commercial(d):
    tanker = d.kind=='tanker'
    end = 661 if tanker else 685
    d.box(36,end-(14 if tanker else 29),63,127 if tanker else 116,.46,paint=lambda p,q: d.project("U",p) if q.z<-.95 else d.dark(p,q))
    for y in (d.axles[0][1],525):
        d.rod((-.90,y,65),(.90,y,65),.175,n=3)
    d.arch(11,193 if tanker else 178,51,122,d.axles[:1],.96)
    d.shell([(120,10,188 if tanker else 174,.96,9),(176,11,174,.97,9),(258,40,171,.91,10),
             (275 if tanker else 293,51,166,.85,11)])
    d.box(0,36,65,88,.99,bevel=.045)
    for sign in (-1,1):
        d.box(6,15,95,119,.16,.7*sign,bevel=.023)
        d.box(16,54,47,59,.14,.8*sign)
        d.box(end-9,end,87,101,.13,.79*sign)
    d.box(end-52,end-3,68,108,.97)
    d.mirrors(48 if tanker else 19,216,46)
    for s in (-1,1):
        d.box(235,355,50,101,.19,.72*s,
              lambda p,q: d.dark(p,q) if abs(q.y)>.8 else d.paint(p,q))
        d.box(587,592,32,132,.24,.76*s,d.dark)
        d.profile([(456,75),(475,127),(566,127),(596,76),(590,74),
                   (562,120),(479,120),(462,74)],.24,.76*s)
    if not tanker:
        d.bed(174,685,113,235)
        # Keep the whole headboard inside the painted inner cargo panel.
        def headboard(pts,q):
            if q.y>.9:
                return [d.uv('B',.5-.30*p.x,.39-.141*(p.z-1.11)) for p in pts]
            return d.paint(pts,q)
        d.box(170,185,103,305,paint=headboard)
        for s in (-1,1):
            for y in (182,253,325,394,463,533,605,674):
                d.box(y-4,y+4,114,232,.025,s*1.005)
        return
    # Elliptical tank sections, rolled end caps, hatch and top handrails.
    rings = []
    for y,r in ((191,.32),(198,.78),(219,1),(644,1),(665,.78),(673,.32)):
        rings.append([d.pt(.91*r*math.cos(i*math.pi/8),y,199+68*r*math.sin(i*math.pi/8))
                      for i in range(16)])
    def metal(pts,q):
        if abs(q.y)>.54:
            return d.project('B',pts)
        return d.project('R' if q.x>0 else 'L',pts) if abs(q.x)>.56 else d.project('T',pts)
    d.m.loft(rings,metal)
    d.box(209,655,117,140,.72)
    d.m.lathe(d.pt(0,429,257),(0,0,1),[(0,.26),(.29,.26),(.30,.33),(.38,.33)],10,d.paint,caps=True)
    for s in (-1,1):
        d.rod((s*.42,234,282),(s*.42,634,282),.025,n=3)
        for y in (234,634):
            d.rod((s*.42,y,246),(s*.42,y,282),.026,n=3)
    d.rod((0,646,142),(0,698,142),.09,n=6)
    for sign in (-1,1):
        d.rod((.17*sign,677,127),(.17*sign,677,278),.022)
        d.rod((.17*sign,677,278),(.17*sign,634,263),.022)
        d.box(207,453,47,60,.052,.95*sign)
    for z in range(140,275,24):
        d.rod((-.17,677,z),(.17,677,z),.017,n=3)


def tempo(d):
    d.shell([(58,108,246,.69,13),(90,96,258,.81,21),(125,66,258,.86,18),(179,53,260,.89,19),
             (221,74,260,.9,18),(300,129,259,.79,18),(322,154,245,.68,17)])
    d.box(212,579,99,128,.59,paint=d.dark)
    d.bed(257,596,124,215)
    d.mirrors(132,234,32)
    d.m.lathe(d.pt(0,54,165),(0,1,0),[(-.062,.088),(-.049,.116),(.058,.116)],14,caps=True)
    d.fender(48,48,.16)
    for sign in (-1,1):
        d.fender(443,52,.21,.80*sign)
        d.box(501,507,40,127,.175,.8*sign,paint=d.dark)
        d.box(60,78,162,178,.105,.55*sign,bevel=.017)
        for y in (264,364,484,583):
            d.box(y-4,y+4,125,215,.025,sign)
    for s in (-1,1):
        d.rod((s*.115,47,48),(s*.13,85,155),.023)
        d.box(553,580,93,132,.15,.79*s)
        d.box(280,344,54,111,.14,.55*s)
    d.rod((-.87,443,52),(.87,443,52),.058)
    d.box(412,470,48,107,.25,paint=d.dark)


def scooter(d):
    d.shell([(46,135,173,.36,8),(72,127,180,.47,12),(135,84,159,.475,17),
             (160,65,151,.472,20),(201,87,158,.46,17),(231,132,169,.43,10)])
    d.profile([(129,72),(292,77),(323,100),(294,51),(139,38)],.46)
    d.profile([(225,67),(250,169),(374,193),(472,187),(450,158),
               (380,142),(341,119),(307,79)],.51)
    d.shell([(155,244,366,.42,12),(173,234,391,.51,24),
             (198,249,395,.49,21),(221,258,400,.49,12)],d.strip("T",.52,.35,.66,.65))
    d.profile([(291,216),(291,221),(316,239),(395,239),(402,232),(402,215)],.45,paint=d.rubber)
    def cargo(pts,q):
        if q.y<-.7: return d.strip('T',.773,.28,.954,.70)(pts,q)
        return d.paint(pts,q)
    d.box(408,518,201,305,.56,paint=cargo,bevel=.018)
    d.box(407,522,284,313,.593,paint=cargo,bevel=.018)
    d.box(391,491,183,203,.5,paint=d.rubber)
    d.shell([(229,115,170,.43,11),(251,113,186,.46,16),(276,138,165,.23,8)])
    d.fender(63,62,.164)
    d.fender(402,62,.203)
    d.rod((-.36,314,36),(.36,314,36),.011)
    d.box(282,356,42,127,.31,paint=d.rubber)
    d.rod((.26,404,64),(.28,375,142),.027,d.rubber)
    d.box(310,432,40,85,.118,-.298,paint=d.strip('R',.622,.767,.802,.87),bevel=.034)
    for s in (-1,1):
        d.rod((s*.28,253,65),(s*.34,314,36),.011)
        d.rod((s*.55,154,254),(s*.78,134,244),.008,n=3)
        d.rod((s*.20,63,62),(s*.24,118,165),.017)
        d.rod((s*.20,402,62),(s*.24,281,80),.03)
        d.rod((.53*s,154,253),(.82*s,169,319),.009)
        d.m.lathe(d.pt(.88*s,169,319),(0,1,0),
                  [(-.026,.031),(-.006,.048),(.015,.043)],9,d.rubber,caps=True)


def tractor(d):
    red = d.strip("R",.053,.372,.136,.419)
    d.box(11,310,61,86,.30,paint=d.dark)
    d.shell([(74,4,140,.32,5),(120,0,158,.39,9),(149,4,160,.38,7),(157,15,145,.32,8)])
    d.rod((-.28,92,146),(-.28,92,240),.05)
    d.box(199,260,77,151,.26,paint=d.dark)
    d.box(161,210,72,82,.46,paint=d.dark)
    d.box(219,286,113,141,.54,paint=red)
    seat = d.strip('T',.306,.43,.367,.57)
    d.box(209,270,148,163,.31,paint=seat,bevel=.056)
    d.profile([(253,158),(261,194),(271,194),(265,157)],.31,paint=seat)
    d.box(1,7,76,125,.283,bevel=.019)
    d.rod((-.28,92,144),(-.28,92,205),.072,n=8)
    d.rod((-.28,92,239),(-.28,84,238),.039,n=6)
    d.rod((.21,122,146),(.21,122,178),.045,n=6)
    d.rod((.21,122,173),(.21,122,180),.072,n=6)
    d.box(138,166,77,117,.21,paint=d.dark)
    for s in (-1,1):
        d.m.lathe(d.pt(s*.421,13,129),(0,1,0),[(-.062,.078),(.07,.078)],8,d.paint,caps=True)
        d.rod((.26*s,14,126),(.425*s,14,126),.028)
        d.profile([(177,129),(207,159),(289,159),(314,132),(308,128),
                   (284,150),(209,150),(181,124)],.225,s*.74,red)
        d.rod((s*.24,245,129),(s*.64,245,155),.037,red)
        d.rod((0,331,70),(s*.63,416,88),.055,n=3)
    d.rod((0,280,70),(0,345,70),.06,n=3)
    d.bed(375,689,107,166,.85)
    d.box(394,660,81,112,.63)
    d.box(534,607,45,90,.42,paint=d.dark)
    for _,c,r,track,_ in d.axles:
        d.rod((-track*2/d.width,c,r),(track*2/d.width,c,r),.08)
    d.box(35,59,39,81,.2,paint=d.dark)
    for sign in (-1,1):
        for y in (383,459,535,611,681):
            d.box(y-3,y+3,107,164,.026,.852*sign)
        d.box(677,689,93,113,.116,.665*sign)
    d.rod((0,335,60),(0,335,83),.042,n=6)


def far(d):
    d.distant = True
    d.m = Mesh(d.paint)
    d.wheels(None,None)
    if d.kind=='bus':
        d.profile([(0,30),(5,115),(22,221),(699,221),(710,208),
                   (717,34),(580,24),(580,51),(561,75),(521,75),(502,51),
                   (502,24),(256,24),(256,51),(237,75),(197,75),(178,51),(178,24)])
        for y,Y in ((158,284),(551,631)):
            d.box(y,Y,219,234,.57)
        for sign in (-1,1):
            d.profile([(4,145),(12,146),(7,177)],.06,1.13*sign,d.dark)

    elif d.kind=='truck':
        d.profile([(0,65),(9,175),(46,292),(176,305),(176,61),(160,94),
                   (140,110),(89,110),(58,65)],.96)
        d.m.loft([[d.pt(x,t,z) for x,t in [(-w,y),(w,y),(w,Y),(-w,Y)]]
                  for z,y,Y,w in [(112,174,685,1),(235,174,685,1),(235,184,676,.93),(123,184,676,.93)]])
        d.box(180,676,62,116,.47,paint=d.dark)
        d.box(235,355,50,106,.91)
        for sign in (-1,1):
            d.profile([(12,194),(31,199),(16,238)],.06,1.10*sign,d.dark)
        d.profile([(638,111),(682,68),(682,112)],.97)


    elif d.kind=='van':
        d.profile([(0,61),(11,124),(600,124),(609,67),(550,54),(532,97),(508,111),
                   (471,111),(447,95),(435,52),(197,52),(183,92),(160,111),
                   (120,111),(97,92),(84,55)])
        d.m.loft([[d.pt(x,t,z) for x,t in [(-w,y),(w,y),(w,Y),(-w,Y)]]
                  for z,y,Y,w in [(124,11,600,1),(181,15,598,.98),(307,133,558,.83),(324,195,521,.69)]])
        for sign in (-1,1):
            d.profile([(87,213),(102,212),(96,241)],.065,1.12*sign,d.dark)


    elif d.kind=='taxi':
        d.profile([(0,77),(21,148),(60,175),(202,188),(573,188),(666,163),(697,79),
                   (608,61),(583,108),(545,123),(502,115),(473,53),(191,53),
                   (169,101),(128,123),(82,111),(55,66)])
        d.m.loft([[d.pt(x,t,z) for x,t in [(-w,y),(w,y),(w,Y),(-w,Y)]]
                  for z,y,Y,w in [(185,198,579,.92),(261,266,519,.78),(283,318,464,.61)]])
        for sign in (-1,1):
            d.profile([(233,189),(252,196),(237,208)],.06,1.1*sign,d.dark)


    elif d.kind=='tempo':
        d.profile([(108,60),(54,168),(62,209),(132,313),(249,322),(257,58)],.84)
        d.m.loft([[d.pt(x,t,z) for x,t in [(-w,y),(w,y),(w,Y),(-w,Y)]]
                  for z,y,Y,w in [(124,257,596,1),(215,257,596,1),(215,268,585,.93),(135,268,585,.93)]])
        d.box(252,582,66,125,.55,paint=d.dark)
        d.profile([(1,97),(35,125),(77,119),(103,83),(65,101)],.16)
        for sign in (-1,1):
            d.profile([(380,74),(405,120),(483,120),(507,74),(478,112),(410,112)],.18,.82*sign)
            d.profile([(121,217),(144,221),(132,249)],.06,1.10*sign,d.dark)


    elif d.kind=='tanker':
        d.profile([(0,65),(9,175),(46,275),(176,275),(190,61),
                   (153,108),(100,108),(70,65)],.96)
        d.m.loft([[d.pt(.92*math.cos(i*math.pi/4),y,199+68*math.sin(i*math.pi/4))
                   for i in range(8)] for y in (197,669)])
        d.box(188,658,65,136,.48,paint=d.dark)
        d.box(205,454,51,127,.91)
        d.box(613,661,68,134,.95)
        d.box(400,456,260,295,.25)


    elif d.kind=='scooter':
        d.profile([(65,157),(133,230),(169,220),(149,157),(176,71),(151,47),(115,124)],.52)
        d.profile([(133,73),(286,79),(303,58),(144,38)],.45)
        d.profile([(226,66),(244,197),(382,219),(476,184),(358,129),(300,76)],.5)
        d.box(385,522,197,313,.59)
        d.box(115,180,230,268,.48)
        d.box(147,164,247,261,.97,paint=d.dark)
        d.profile([(11,109),(51,148),(98,138),(116,112),(53,129)],.28)
        d.rod((0,63,62),(0,118,165),.026,n=3)
        d.rod((0,402,62),(0,279,80),.045,n=3)
        for sign in (-1,1):
            d.rod((sign*.28,253,65),(sign*.34,314,36),.011,n=3)
            d.rod((sign*.52,154,253),(sign*.9,169,332),.014,n=3)


    elif d.kind=='tractor':
        d.box(0,157,51,155,.37)
        d.box(173,304,65,155,.44)
        d.box(375,689,96,166,.85)
        d.rod((-.28,92,146),(-.28,92,242),.05,n=3)
        d.rod((0,39,38),(0,568,112),.092,n=3)


def wheel_names():
    # Blender names must be globally unique. glTF and Godot scope siblings
    # per parent. Leave the mesh IDs unique and shorten only the node names.
    path = ROOT/'assets/traffic/Traffic.glb'
    data = path.read_bytes()
    size, = struct.unpack_from('<I',data,12)
    doc = json.loads(data[20:20+size])
    for node in doc['nodes']:
        name = node.get('name','')
        if '__' in name:
            node['name'] = name.split('__',1)[1]
        elif '_Wheel_' in name:
            node['name'] = 'Wheel_'+name.split('_Wheel_')[1]
    chunk = json.dumps(doc,separators=(',',':')).encode()
    chunk += b' '*(-len(chunk)%4)
    tail = data[20+size:]
    path.write_bytes(data[:8]+struct.pack('<II',20+len(chunk)+len(tail),len(chunk))+b'JSON'+chunk+tail)


def build():
    start()
    a = atlas()
    mat = material('Traffic',a,metal=.28)
    root = pivot('Traffic',(0,0,0))
    for spec,draw in zip(FLEET,(bus,commercial,car,car,tempo,commercial,scooter,tractor),strict=True):
        d = Vehicle(a,spec)
        parent = pivot(d.name,(0,0,0),root)
        draw(d)
        ob = d.m.build(d.name+'_Shell',mat,parent)
        d.unfold_edges(ob)
        total = d.m.tris+d.wheels(parent,mat)
        seat = {
            'bus': ((-.58,-4.16,1.55),(1.62,2.79,-3.75)),
            'truck': ((-.49,-2.50,1.55),(1.78,2.83,-2.04)),
            'tanker': ((-.48,-2.29,1.39),(1.65,2.60,-1.82)),
            'van': ((-.32,-.65,.79),(1.04,1.74,-.23)),
            'taxi': ((-.32,-.15,.715),(1.07,1.55,.23)),
            'tempo': ((0,-.60,.775),(1.05,1.63,-.30),'auto_rickshaw/AutoRickshaw'),
            'tractor': ((0,-1.07,163*d.kz),),
            'scooter': ((0,.136,218*d.kz),None,'motorcycle/Motorcycle'),
        }
        # Allow for antlers above a seated driver. Both distances use the
        # same roofline and retain the drawing UVs at each panel corner.
        lift = {'van':.28,'taxi':.46,'tempo':.43,'tanker':.13,'truck':.085}.get(d.kind,0)
        def headroom(mesh):
            if not lift:
                return
            low,high,_ = seat[d.kind][1]
            for v in mesh.vertices:
                k = min(1,max(0,(v.co.z-low)/(high-low)))
                if d.kind in ('truck','tanker') and v.co.y > -1.65:
                    continue
                v.co.z += lift*k
                if d.kind=='tempo' and v.co.y<-.76:
                    v.co.y -= .19*k
            mesh.update()
        headroom(ob.data)
        cab(d,parent,mat,*seat[d.kind],lift=lift)
        far(d)
        ob = d.m.build(d.name+'_Far',mat,root)
        d.unfold_edges(ob)
        headroom(ob.data)
        print('TOTAL',d.name,total,d.m.tris)
        assert total<=d.limit and d.m.tris<=220
    bpy.data.images['Traffic_RMA'].scale(512,512)
    save('Traffic','traffic')
    wheel_names()
    for suffix,limit in (('',2048),('_RMA',512)):
        path = ROOT/'assets/traffic'/f'Traffic{suffix}.webp.import'
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as f:
                print('process/size_limit='+str(limit),file=f)


if __name__=='__main__':
    build()
