"""Roadside food stops. Run blender -b --factory-startup -P scripts/models/food.py -- pan_shop
Coordinates on the six original elevations before registration to common scale.
Metres from the front edge, increasing towards the back. One atlas per pair."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from house import House
from kit import Atlas, Mesh, V, ROOT, TRES, bpy, material, picture, pivot, save, start
import numpy as np
# bounding rectangles front, right, rear, left, roof, underside
spec={
'pan_shop':(2.4,1.75,2.95,[(27,25,480,582),(522,26,851,580),(20,652,474,1201),(529,652,862,1200),(41,1301,423,1709),(482,1292,850,1706)]),
'juice_stall':(3,2.2,2.9,[(26,114,508,585),(526,114,858,565),(27,678,507,1136),(550,678,875,1139),(31,1299,421,1697),(464,1296,857,1646)]),
'cafe':(9,6,4,[(111,4,799,300),(974,4,1417,300),(118,327,768,623),(968,330,1413,624),(189,636,687,1019),(867,640,1360,1013)]),
'pizza_shop':(8,4.5,3.95,[(146,16,783,329),(990,16,1339,329),(152,355,753,666),(1009,378,1340,666),(151,720,701,1007),(848,698,1410,1010)]),
'burger_shop':(11,7.3,5.55,[(103,11,770,349),(946,17,1392,349),(102,368,764,662),(951,367,1379,662),(152,693,698,1010),(836,693,1392,988)]),
'dhaba':(14,8,5,[(34,25,866,324),(978,20,1459,322),(32,362,866,638),(978,357,1459,639),(65,685,699,999),(832,685,1459,999)])}

PAIRS = [('pan_shop','juice_stall'), ('dhaba','cafe'), ('pizza_shop','burger_shop')]
VIEWS = 'frbltu'
DHABA_BRICK = ('b',70,610,142,619)

def crops(names):
    result = {}
    for name in names:
        w,d,h,rects = spec[name]
        k = int(min(730/w,970/h,970/d))
        for i,v in enumerate(VIEWS):
            a = round((w if i%2==0 or i>=4 else d)*k)
            b = round((d if i>=4 else h)*k)
            x,y = 768*(i%2)+(768-a)//2,(1024-b)//2
            path = 'buildings/'+name+('','_back','_top')[i//2]+'.webp'
            result[name+v] = (path,x,y,x+a,y+b,(1.12,1,1,1,1.08,.9)[i])
    return result


class Shop(House):
    def __init__(self,name,atlas,mat=None):
        self.folder, self.A, self.M = name,atlas,mat
        self.name = name.title().replace('_','')
        self.w,self.d,self.h,self.rects = spec[name]
        self.s,self.g,self.cx,self.cols = 1,0,0,0
        self.m = Mesh(None)
        if atlas is None: self.m.edge = 0
        self.tiles = {}
        self.k = int(min(730/self.w,970/self.h,970/self.d))
        self.far = mat is None
        if self.A and not self.far:
            self.root = pivot(self.name,(0,0,0))

    def solid(self,*args):
        if self.A and not self.far:
            super().solid(*args)

    def uv(self,v,x,y):
        if not self.A: return (0,0)
        if v=='oven':
            return self.A.uv('dhaba_oven',x,y)
        l,t,r,b = self.rects[VIEWS.index(v)]
        key = self.folder+v
        a,c,e,f = self.A.at[key][4:]
        return self.A.uv(key,a+(x-l)*(e-a)/(r-l),c+(y-t)*(f-c)/(b-t))

    def paint(self,sample,**faces):
        """Orient each elevation outwards. Fit return faces to a material patch at uniform scale."""
        def apply(q,n):
            i = max(range(3),key=lambda a:abs(n[a]))
            side = ('lr','fb','ut')[i][n[i]>0]
            v,l,t,r,b = faces.get(side,sample)
            xy = np.array([((p.y if i==0 else p.x)*(-1 if side in 'lb' else 1),
                            -p.z if i!=2 else p.y*(-1 if side=='t' else 1)) for p in q])
            xy -= xy.min(0)
            scale = np.array([r-l,b-t])/np.maximum(.00001,xy.max(0))
            if not self.far and (side not in faces or (v,l,t,r,b) == sample):
                key = (self.folder,v,l,t,r,b)
                u = max((p-q[j-1] for j,p in enumerate(q)),key=lambda e:e.length).normalized()
                vaxis = n.cross(u)
                coords = np.array([(p.dot(u),p.dot(vaxis)) for p in q])
                coords -= coords.min(0)
                coords *= self.k*.95
                width,height = np.ceil(coords.max(0)+5).astype(int)
                old = self.tiles.get(key,(0,0))
                self.tiles[key] = max(old[0],width),max(old[1],height)
                if not self.A: return [(0,0)]*len(q)
                return [self.A.uv(key,x+2,y+2) for x,y in coords]
            xy *= scale if side in faces else min(scale)
            return [self.uv(v,l+x,t+y) for x,y in xy]
        return apply

    def block(self,x,y,z,w,d,h,p,collide=False,**faces):
        self.m.box((x-w/2,y,z),(x+w/2,y+d,z+h),self.paint(p,**faces))
        if collide and self.A and not self.far:
            self.solid(x-w/2,x+w/2,-z-h,y,y+d,-z)

    def rod(self,a,b,r,p,count=4):
        self.m.tube([a,b],r,count,self.paint(p))

    def pot(self,x,y,z,profile,p,count=8,axis=(0,0,1)):
        """Turn a picture around its own centre line."""
        height = profile[-1][0]
        radius = max(r for _,r in profile)
        v,l,t,r,b = p
        def wrap(q,n):
            if axis[1]:
                if n.y<-.9:
                    return [self.uv(v,(l+r)/2+(a.x-x)*(r-l)/(2*radius),(t+b)/2-(a.z-z)*(b-t)/(2*radius)) for a in q]
                if n.y>.9:
                    return [self.uv('b',683-(a.x-x)*36/radius,406-(a.z-z)*36/radius) for a in q]
                return self.paint(('b',665,391,695,426))(q,n)
            if axis[0] and abs(n.x)>.95:
                return [self.uv(v,(l+r)/2+(a.y-y)*(r-l)/(2*radius),(t+b)/2-(a.z-z)*(b-t)/(2*radius)) for a in q]
            if v=='oven':
                if n.y<-.46:
                    return [self.uv(v,(l+r)/2+(a.x-x)*(r-l)/(2*radius),
                                    b-(a.z-z)*(b-t)/height) for a in q]
                return self.paint(('f',154,240,273,249))(q,n)
            if abs(n.dot(V(axis)))>.57 or self.folder=='cafe' or axis[0] or (self.folder=='pizza_shop' and count==7):
                return self.paint(p)(q,n)
            return [self.uv(v,(l+r)/2+(a.x-x if axis[2] and abs(n.y)>.7 else a.y-y)*(r-l)/(2*radius),
                            b-(a-V((x,y,z))).dot(V(axis))*(b-t)/height) for a in q]
        self.m.lathe((x,y,z),axis,profile,count,wrap,True)

    def pitch(self,x,w,y,end,z,high,thick,p,top,under):
        self.m.loft([[(a,y,z-thick),(a,end,high-thick),(a,end,high),(a,y,z)]
                     for a in (x-w/2,x+w/2)],self.paint(p,t=top,u=under),flat=True)

    def places(self,keeper,customer):
        if self.A and not self.far:
            pivot('Socket_Keeper',keeper,self.root)
            pivot('Socket_Customer',customer,self.root)

    def seat(self,x,y,z,w,d,h,p,legs,back=False):
        self.block(x,y,z+h-.07,w,d,.07,p,True)
        for s in (-1,1):
            for a in (y+.045,y+d-.045):
                cx = x+s*(w/2-.055)
                if d>2:
                    self.m.lathe((cx,a,z),(0,0,1),[(0,.055),(.48,.044),(.68,.076)],5,self.paint(legs),False)
                else:
                    self.m.loft([[(cx+i,a+j,b) for i,j in ((-.035,-.035),(.035,-.035),(.035,.035),(-.035,.035))]
                                 for b in (z,z+h-.04)],self.paint(legs),caps=False,flat=True)
                    if self.folder=='juice_stall':
                        self.m.face([(cx+i,a+j,z) for i,j in ((-.035,-.035),(-.035,.035),(.035,.035),(.035,-.035))],
                                    self.paint(legs))
        if back:
            self.block(x,y+d-.06,z+h-.02,w,.06,.35,back,f=back)

    def pan_shop(self):
        B = self.block
        wood = ('r',624,101,800,375)
        trim = ('f',85,539,177,553)
        plank = ('u',534,1407,794,1454)
        self.places((0,1.01,.23),(0,-.44,0))
        if not self.far:
            for x in (-1,.5):
                self.solid(x,x+.5,-2.78,1.53,1.625,-.22)
        self.pitch(0,2.4,0,1.75,2.73,2.95,.065,('f',49,32,454,62),
                   ('t',45,1307,418,1671),('u',504,1313,829,1648))
        B(0,.11,2.18,2.18,.33,.55,wood,f=('f',52,73,458,169))
        B(0,.38,.11,2.14,1.25,.12,plank,True,f=('f',79,538,431,557),u=('u',498,1381,831,1667))
        B(0,.04,0,.78,.37,.21,trim,True,f=('f',186,544,326,579))
        for s in (-1,1):
            B(s*1.01,.39,.22,.12,1.23,2.49,wood,True,
              r=('r',597,88,828,536),l=('l',552,714,781,1152),f=('f',56,224,73,532))
        B(0,1.53,.22,2.02,.095,2.65,wood,b=('b',49,704,447,1155))
        if not self.far:
            for i,(a,b) in enumerate(((136,215),(224,310),(317,380))):
                x = -.96+i*.64
                for j,(t,u) in enumerate(((343,375),(294,331),(251,283),(232,241))):
                    if j==3: t,u = 247,285
                    z = 1+j*.32
                    self.m.face([(x,1.515,z),(x+.64,1.515,z),(x+.64,1.515,z+.32),(x,1.515,z+.32)],
                                self.paint(wood,f=('f',a,t,b,u)))
        B(0,.37 if self.far else .19,.22,1.96,.34,.69,wood,True,f=('f',79,416,436,536))
        B(0,.34 if self.far else .16,.89,2.01,.4,.057,plank,f=('f',72,404,443,413))
        if self.far:
            B(0,.39,.94,1.89,.02,1.25,wood,f=('f',79,173,434,402))
            return
        for s in (-1,1):
            for y in (.37,1.46):
                B(s*.982,y,0,.18,.17,.135,trim)
            self.pitch(s*1.02,.096,.385,1.626,2.734,2.897,.20,wood,wood,wood)
            profile = [(0,0),(.32,0),(.27,.065),(.14,.11),(.073,.23),(0,.26)]
            self.m.loft([[(s*(.989-a),y,2.20-z) for a,z in profile] for y in (.36,.43)],
                        self.paint(trim,f=('f',70,174,131,218) if s<0 else ('f',381,174,443,218)))
        for z in (1,1.32,1.64,1.96):
            B(0,1.38,z,1.93,.165,.026,plank)
        for x in (-.6,.6):
            B(x,1.39,1,.026,.15,.99,plank)
        for x,end,left in [(-.83,1.32,90),(-.7,1.42,115),(.72,1.36,383),(.84,1.32,407)]:
            packet = ('f',left,218,left+16,308 if end>1.4 else 320)
            B(x,.4,end,.1,.022,.64 if end<1.36 else 1.96-end,packet,f=packet,b=packet)
            self.m.tube([(x,.41,1.95),(x,.41,2.2)],.005,3,self.paint(plank),False)
        for i in range(3):
            x=90+42*i
            self.pot(-.77+.222*i,.325,.947,[(0,.097),(.259,.097),(.326,.076)],('f',x,342,x+34,400),7)
        for x,h,l in [(.61,.266,351),(.823,.21,396)]:
            self.pot(x,.32,.947,[(0,.066),(h*.54,.101),(h*.82,.065),(h,.085)],('f',l,355,l+28,399),7)
        self.pot(.297,.32,.947,[(0,.15),(.035,.18),(.105,.057)],('f',277,379,349,401),5)
        self.rod((0,.32,1.99),(0,.32,2.2),.012,plank)
        self.pot(0,.32,1.86,[(0,.032),(.055,.047),(.063,.156),(.145,.052)],('f',235,202,282,228),7)

    def dhaba(self):
        B = self.block
        clay = ('b',265,482,341,596)
        stone = ('r',1338,270,1405,304)
        metal = ('f',58,171,68,284)
        wood = ('u',1069,748,1221,757)
        steel = ('f',178,189,198,214)
        self.places((-1.78,6.43,.2),(-1.78,4.76,.2))
        B(0,.45,0,13.56,7.08,.2,stone,True,f=('f',51,312,848,321),b=('b',54,625,837,635))
        B(0,7.22,.18,13.26,.3,3.62,clay,True,b=('b',57,465,837,623))
        if not self.far:
            B(-1.22,7.16,1.5,.83,.08,1,wood,f=('f',351,172,400,223))
            B(1,7.16,1.24,1.36,.08,1.33,clay,f=('f',467,172,543,245))
        for y,end,z,high,t,b in [(0,4,3.73,5,845,990),(4,8,5,3.73,693,840)]:
            self.pitch(0,14,y,end,z,high,.13,('f',93,44,357,80),('t',76,t,686,b),('u',858,t,1420,b))
        B(0,.325,2.68,13.37,.24,.84,wood,f=('f',54,103,844,148))
        for x in (-6.5,-2,2.38,6.5):
            B(x,.53,.18,.218,.22,3.55,metal,True)
        if self.far:
            B(0,5.8,.2,10.1,1.46,1.96,clay,f=('f',145,169,743,290))
            return
        for s in (-1,1):
            x = s*6.51
            B(x,3.21,.19,.22,.21,3.56,metal,True)
            B(x,5.85,.18,.22,1.6,3.6,clay,True,l=('l',1023,461,1117,622),r=clay)
            self.m.loft([[(a,.44,3.53),(a,7.56,3.53),(a,4,4.89)] for a in (x-.09,x+.09)],
                        self.paint(wood,r=('r',1016,30,1418,119),l=('l',1017,368,1422,456)))
            B(x,.42,.19,.47,.46,.29,stone,True)
            B(x,3.1,.19,.46,.46,.29,stone,True)
        for x in (-2,2.38):
            B(x,.42,.19,.47,.46,.29,stone,True)
        for x in (-6.5,-2,2.38,6.5):
            for y,z in ((.52,3.7),(7.48,3.7)):
                self.m.tube([(x,y,z),(x,4,4.82)],.105,4,self.paint(metal),False)
        for a,b in [(-6.5,-2),(-2,2.38),(2.38,6.5)]:
            for x,v in ((a,b),(b,a)):
                self.m.tube([(x,.53,2.7),((a+b)/2,.53,2.48)],.021,3,self.paint(wood),False)
                for k in (.24,.54,.86):
                    cx,z = x+(v-x)*k/2,2.7-.22*k
                    self.m.lathe((cx,.53,z),(0,0,1),[(-.13,0),(-.074,.059),(0,0)],4,
                                 self.paint(('f',182,162,189,169)),True)
        for x in (-4.5,-2.92,3.55,2.14):
            panel = ('f',167,176,254,229) if x in (-4.5,2.14) else ('f',618,175,697,225)
            B(x,6.91,1.22,1.51,.33,1.46,wood,f=panel)
        # The rear elevation has clean courses of brick clear of the tableware.
        for x,w in ((-3.02,4.29),(3.28,3.4)):
            B(x,5.24,.2,w,.73,1.07,DHABA_BRICK,True)
            B(x,5.2,1.23,w+.08,.81,.08,wood)
        B(-.18,5.28,.2,1.38,1.38,1.08,DHABA_BRICK,True)
        self.pot(-.18,5.94,1.27,[(0,.66),(.42,.52),(.65,.31),(.66,.23)],('oven',338,531,405,561),10)
        B(5.74,5.92,.2,1,1.05,.62,stone,True)
        self.pot(5.74,6.44,.82,[(0,.33),(.14,.39),(.78,.39),(.91,.25),(.96,.29)],('r',1360,203,1400,265),9)
        for x in (-5.19,-2.99):
            self.seat(x,1.06,.2,1.7,2.05,.65,('f',107,270,168,280),('f',84,274,91,306))
            for s in (-1,1):
                B(x+s*.807,1.04,.79,.1,2.11,.09,wood)
        for x in (.25,3.87):
            self.seat(x,1.92,.2,2.76,1,.86,('f',390,257,541,264),metal)
            for y in (1.23,3.27):
                self.seat(x,y,.2,2.07,.41,.45,('f',410,283,529,291),wood)
            for dx,h,r in ((0,.29,.119),(-.32,.15,.061)):
                self.pot(x+dx,2.32,1.06,[(0,r*.85),(h,r)],steel,6)


    def juice_stall(self):
        B = self.block
        post = ('f',50,268,62,503)
        teal = ('b',91,1023,413,1111)
        wood = ('f',77,429,455,434)
        red = ('f',128,514,184,529)
        steel = ('f',307,392,326,420)
        yellow = ('t',137,1348,164,1387)
        self.places((0,1.45,0),(0,-.06,0))
        # A pitched tent with its own lining and valance.
        rim = [(-1.5,.32),(1.5,.32),(1.5,2.2),(-1.5,2.2)]
        def fabric(q,n):
            return [self.uv('t',226+p.x*123,1470-(p.y-1.26)*168) if n.z>0 else
                    self.uv('u',660+p.x*121,1472+(p.y-1.26)*161) for p in q]
        for i,(x,y) in enumerate(rim):
            a,b = rim[i-1]
            for z in (2.26,2.22):
                q = [(a,b,z),(x,y,z),(0,1.26,z+.64)]
                self.m.face(q if z>2.23 else q[::-1],fabric,True)
            self.m.face([(a,b,2.22),(x,y,2.22),(x,y,2.26),(a,b,2.26)],self.paint(yellow))
            if not self.far:
                if x==a:
                    B(x*(1.48/1.5),.32,2.01,.04,1.88,.251,yellow,r=('r',580,226,839,256),l=('l',567,796,826,822))
                else:
                    B(0,min(y,2.16),2.01,3,.04,.251,yellow,f=('f',44,224,486,254),b=('b',44,794,487,822))
            B(x*.886,.48 if y<1 else 2.04,0,.11,.11,2.28,post,True,f=post,b=('b',51,840,63,1091))
        B(0,.49,0,2.56,.47,.86,teal,True,f=('f',68,436,463,511))
        B(0,2.065,0,2.58,.09,.86,teal,True,b=('b',70,1013,464,1121))
        if self.far:
            B(0,.34,1.99,2.98,1.84,.27,yellow,f=('f',44,224,486,254),b=('b',44,794,487,822))
            B(.76,.61,.86,.65,.33,.55,teal,f=('f',342,343,419,423))
            return
        for s in (-1,1):
            B(s*1.33,.53,0,.103,1.56,.85,teal,True,r=('r',599,445,815,558),l=('l',591,1019,799,1129))
            self.seat(.68*s,0,0,.42,.325,.425,red,('f',131,534,138,564))
        B(0,.45,.83,2.59,.53,.05,wood)
        B(-.12,.51,.88,.62,.41,.405,steel,f=('f',198,359,300,420),b=('b',224,947,326,999))
        for x,h,l,r in [(-.95,.31,82,147),(-.53,.271,151,201)]:
            B(x,.52,.88,.43,.38,.063,steel)
            fruit = ('f',100,395,133,414) if x<-.7 else ('f',164,397,190,414)
            self.m.lathe((x,.71,.943),(0,0,1),[(0,.205),(.068,.203),(h,.042)],6,self.paint(fruit),True)
        green = ('f',353,355,402,399)
        for x in (.52,.895):
            B(x,.58,.88,.073,.32,.44,teal)
        for z in (1.07,1.204):
            self.pot(.535,.725,z,[(0,.067),(.356,.067)],green,7,(1,0,0))
        self.rod((.87,.72,1.29),(1.02,.72,1.29),.033,steel,5)
        import math
        rim = ('f',424,312,435,321)
        def spoke(a):
            return (.98,.72+.265*math.cos(a),1.29+.265*math.sin(a))
        self.m.tube([spoke(i*math.pi/7) for i in range(15)],.026,4,self.paint(rim),False)
        for i in range(3):
            self.rod(spoke(i*math.pi/3),spoke(i*math.pi/3+math.pi),.018,rim)
        B(.71,.6,.88,.52,.26,.055,green)
        B(.71,.59,1.27,.46,.27,.046,green)
        self.pot(.3,.645,.88,[(0,.067),(.233,.085)],steel,6)
        for i in (-1,0,1):
            self.rod((.3+i*.04,.645,1.09),(.3+i*.077,.645,1.54),.026,('f',311,329,316,379),4)


    def parapets(self,w,y,d,z,p):
        for a in (y,y+d-.15):
            self.block(0,a,z,w,.15,.22,p)
        for s in (-1,1):
            self.block(s*(w-.15)/2,y+.12,z,.15,d-.24,.22,p)

    def cafe(self):
        B = self.block
        stucco = ('b',374,376,511,553)
        stone = ('t',269,690,529,856)
        iron = ('f',401,145,410,257)
        stripe = ('t',209,896,664,935)
        wood = ('f',237,224,242,236)
        self.places((0,2.13,.26),(0,1.05,.26))
        if self.far:
            B(0,1.54,.24,8.06,4.35,3.25,stucco,r=('r',1093,93,1399,281),l=('l',989,419,1288,607),b=('b',137,360,749,608))
        else:
            B(0,2.75,.24,8.06,3.14,3.25,stucco,
          b=('b',137,360,749,608),t=('t',216,678,562,873))
            for x in (-4.01,4.01):
                B(x,1.54,.24,.074,4.35,3.25,stucco,r=('r',1093,93,1399,281),l=('l',989,419,1288,607))
            B(0,1.54,3.39,8.06,1.24,.101,stone)
        B(0,.12,0,8.53,5.77,.26,('t',383,946,478,981),True,f=('f',132,281,776,297))
        B(0,1.46,2.8,8.11,.16,.82,stucco,f=('f',145,34,749,90))
        self.pitch(0,8.32,0,1.56,2.33,2.86,.055,stripe,stripe,stripe)
        if self.far:
            B(0,1.47,.25,7.25,.11,2.57,iron,f=('f',175,140,718,270))
            self.pot(2.91,5.04,3.49,[(0,.44),(1.24,.44)],('t',591,708,623,731),8)
            B(0,1.53,3.46,8.08,4.36,.25,stucco,t=('t',216,678,562,873))
            return
        for x in (-2.32,2.32):
            self.solid(x-1.68,x+1.68,-3.49,1.54,1.69,-.25)
            B(x,1.49,.81,3.27,.09,2.02,iron,f=('f',183,141,389,222) if x<0 else ('f',551,141,706,223))
            B(x,1.46,.24,3.29,.13,.59,('f',407,235,432,258))
        B(0,1.51,.25,1.38,.07,2.47,iron,f=('f',398,141,493,270))
        self.solid(-4,4,-3.4,2.76,5.86,-.24)
        for s in (-1,1):
            self.solid(3.91*s-.06,3.91*s+.06,-3.4,1.55,2.77,-.24)
        self.parapets(8.08,1.51,4.39,3.48,stucco)
        B(0,.002,2.18,8.32,.049,.167,stripe,f=('f',138,126,756,137))
        B(0,0,0,1.98,.26,.13,stone,True)
        for s in (-1,1):
            B(2.72*s,5.39,3.47,.62,.59,.52,stucco)
            B(2.72*s,5.36,3.96,.7,.64,.059,stone)
            B(1.85*s,5.84,2.47,1.52,.16,.13,iron)
            self.rod((3.78*s,1.55,1.63),(3.78*s,.05,2.29),.037,iron)
            for z in (.36,.79):
                B(2.5*s,.23,z,2.91,.055,.044,iron)
            for j in range(10):
                B(s*(1.12+.292*j),.23,.26,.034,.05,.56,iron)
            self.solid(2.5*s-1.49,2.5*s+1.49,-.82,.21,.31,-.26)
            B(1.076*s,.19,.24,.16,.17,.64,stucco)
            B(s*3.97,.17,.26,.54,.54,.5,stucco,True,f=('f',132,248,165,278))
            leaf = ('t',206,951,243,982) if s<0 else ('t',632,946,670,980)
            for j in (-1,0,1):
                self.m.tube([(s*3.97,.43,.72),(s*3.97+j*.29,.46,1.19),(s*3.97+j*.516,.48,1.6-abs(j)*.29)],
                            [.086,.221,.026],5,self.paint(leaf))
            x = s*2.2
            self.pot(x,.89,.26,[(0,.225),(.08,.074),(.71,.074),(.73,.43),(.8,.43)],wood,10)
            self.solid(x-.32,x+.32,-1.06,.57,1.21,-.26)
            for a in (-.76,.76):
                self.seat(x+a,.66,.26,.42,.45,.46,wood,iron,('f',234,219,241,239))
        B(.86,.96,.26,.61,.09,1.04,wood,True,f=('f',507,200,545,271))
        B(2.92,4.51,3.48,1.1,1.05,.25,stone)
        self.pot(2.92,5,3.73,[(0,.45),(.93,.45),(1,.34)],('t',587,705,627,729),12)
        self.rod((4.08,5.48,0),(4.08,5.48,3.77),.059,('r',1369,83,1375,171),8)
        self.rod((3.3,5.03,3.74),(4.08,5.48,3.74),.05,iron,7)


    def pizza_shop(self):
        B = self.block
        red = ('r',1084,165,1178,230) if self.far else ('r',1085,167,1165,214)
        blue = ('b',369,429,554,453)
        stone = ('t',293,761,618,904)
        brick = ('b',647,571,716,658)
        yellow = ('f',649,279,672,285)
        self.places((-1.74,1.455,0),(-1.74,-.22,0))
        if self.far:
            B(-.25,.78,0,7.24,3.31,2.5,red,f=('f',160,135,727,324),r=('r',1081,135,1326,324),
              l=('l',1015,472,1256,658),b=('b',167,474,630,659))
        else:
            B(-.25,1.88,0,7.24,2.21,2.52,red,b=('b',167,474,630,659),t=('t',270,752,666,935))
            for x in (-3.84,3.34):
                B(x,.78,0,.08,3.32,2.52,red,r=('r',1081,135,1326,324),l=('l',1015,472,1256,658))
        B(-.25,.61,2.47,7.5,3.62,.13,blue,f=('f',151,124,738,132),t=('t',267,748,660,934))
        # Three setbacks on the hand-painted crest.
        outline = [(-2.23,2.58),(1.68,2.58),(1.68,3.28),(1.22,3.28),(1.22,3.55),(.73,3.55),
                   (.73,3.81),(-1.27,3.81),(-1.27,3.55),(-1.75,3.55),(-1.75,3.28),(-2.23,3.28)]
        self.m.loft([[(x,y,z) for x,z in outline] for y in (.702,.902)],
                    self.paint(blue,f=('f',289,28,594,122),b=('b',319,382,590,456)),flat=True)
        B(-3.17,3.94,.01,.53,.56,3.69,brick,b=('b',669,388,704,654))
        self.pitch(-1.78,2.93,0,.8,1.99,2.35,.073,blue,('t',194,967,401,1001),blue)
        if self.far:
            B(-3.17,3.89,3.68,.6,.61,.27,brick)
            return
        self.parapets(7.21,.78,3.32,2.59,blue)
        for x in (-3.65,3.15):
            B(x,.679,0,.24,.17,2.53,blue,f=('f',165,137,184,322))
        # Real recess behind the serving sill, protected by a wall on either side.
        for x,w,l,r in [(-3.49,.7,162,215),(.23,1.28,435,536),(2.73,1.25,638,727)]:
            B(x,.72,0,w,.11,2.5,red,True,**({'f':('f',l,141,r,273)} if x!=.23 else {}))
        B(1.52,.699,0,1.26,.14,2.50,blue,f=('f',540,162,632,324))
        B(-1.78,.69,0,2.82,.36,.83,red,True)
        B(-1.78,.72,2.14,2.82,.14,.36,red)
        for x in (-3.16,-.42):
            B(x,.76,.84,.1,1.13,1.59,brick)
        B(-1.78,.33,.789,2.98,.72,.109,stone,True,f=('f',212,259,438,266))
        B(-1.78,1.85,.89,2.76,.045,1.27,brick,f=('f',267,200,383,257))
        B(.19,.638,.39,.94,.125,1.8,blue,f=('f',459,158,525,292))
        self.solid(-3.83,3.32,-2.5,1.86,4.06)
        for x in (-3.76,3.25):
            self.solid(x-.09,x+.09,-2.48,.76,1.9)
        self.solid(-3.67,-2.65,-1.67,4,4.5)
        self.m.loft([[(x,y,z) for x,y in ((-3.17-a,3.89),(-3.17+a,3.89),(-3.17+a,4.498),(-3.17-a,4.498))]
                     for a,z in ((.59,0),(.59,1.29),(.267,1.74))],self.paint(brick,b=('b',639,569,721,657)))
        for x in (-3.36,-2.98):
            B(x,3.97,3.68,.119,.47,.22,brick)
        B(-3.17,3.9,3.89,.6,.6,.06,brick)
        for x in (-2.53,-1.44,-.95):
            self.rod((x,.5,1.74),(x,.5,2.19),.011,brick)
            self.pot(x,.5,1.65,[(0,.041),(.072,.066),(.14,.031)],('f',260,191,267,197),7)
        for x in (-3.07,-1.74,-.48):
            B(x,.44,.52,.071,.32,.28,brick)
        for i in range(4):
            B(-.66,.46,.896+.073*i,.39,.3,.073,('f',380,236,423,245))
        self.pot(-2.81,.56,.895,[(0,.112),(.2,.145)],('f',230,240,253,255))
        for s in (-1,0,1):
            self.rod((-2.81,.56,1.07),(-2.81+s*.117,.56,1.36-.07*abs(s)),.04,('f',236,222,246,236),5)
        for x in (2.46,3.065,3.67):
            self.m.tube([(x+a,.406,z) for a,z in ((-.273,0),(-.273,.484),(-.24,.552),(-.165,.589),(.165,.589),(.24,.552),(.273,.484),(.273,0))],.041,7,self.paint(yellow))
            self.solid(x-.29,x+.29,-.64,.36,.46)

    def burger_shop(self):
        B = self.block
        tile = ('r',1042,166,1196,211)
        orange = ('f',197,125,727,145)
        concrete = ('t',291,741,389,886)
        steel = ('f',550,70,568,99)
        violet = ('b',662,386,703,425)
        wood = ('f',226,309,289,322)
        self.places((3.97,3.1,0),(5.33,3.1,0))
        if self.far:
            B(.39,1.35,0,8.53,5.19,3.18,tile,l=('l',1002,489,1285,657),b=('b',158,490,687,658),r=('r',1034,161,1343,344))
        else:
            B(.39,4.1,0,8.51,2.44,3.18,tile,b=('b',158,490,687,658))
            B(-3.82,1.35,0,.126,5.18,3.18,tile,l=('l',1002,489,1285,657))
            B(4.6,1.35,0,.125,5.18,3.18,tile,r=('r',1034,161,1343,344))
        B(0,0,3.08,11,7.3,.48,orange,f=orange,b=('b',109,460,744,478),
          u=('u',843,699,1384,978))
        B(.24,.95,3.55,8.06,5.68,.25,concrete)
        B(-4.28,.69,0,.29,.26,4.13,('f',172,112,182,315),f=('f',171,109,183,320))
        self.pot(-4.28,.65,4.78,[(0,.77),(.314,.77)],('f',132,13,224,104),8 if self.far else 20,(0,1,0))
        if self.far:
            B(.39,1.32,0,8.53,.05,3.11,tile,f=('f',202,162,715,342))
            B(1.69,4.21,3.8,1.22,1.24,.72,steel)
            return
        self.solid(-3.87,4.65,-3.09,4.09,6.54)
        self.solid(-3.87,-3.67,-3.09,1.35,4.09)
        self.solid(4.45,4.65,-3.09,1.35,4.09)
        B(-4.28,.5,0,.78,.7,.39,concrete,True,f=('f',155,326,198,346))
        B(.39,1.28,1.93,8.54,.13,1.18,tile,f=('f',203,162,715,227))
        for x in (-2.86,-.18,2.43):
            B(x,.55,3.045,.39,.24,.048,steel,u=('u',969,715,988,726))
        B(-.32,1.23,0,2.35,.16,1.98,tile,f=('f',347,231,485,343))
        for x,w,l,r in [(-2.67,2.35,204,340),(1.87,2.04,491,608),(4.22,.84,688,714)]:
            B(x,1.26,0,w,.15,1.96,tile,True)
            if w>1:
                B(x,1.2,.86,w*.54,.085,1.12,tile,f=('f',232,232,307,292) if x<0 else ('f',514,232,558,291))
        for i,x in enumerate((-2.92,2.12)):
            self.seat(x,.58,0,1.42,.54,.42,wood,tile,('f',224,306,297,322))
            shade = ('f',315,313,335,341) if not i else ('f',498,314,517,342)
            B(x+(.995 if not i else -.995),.61,0,.44,.49,.73,shade,True,f=('f',311,308,339,344) if not i else ('f',493,310,520,345))
            B(x+(.995 if not i else -.995),.59,.688,.5,.55,.092,shade)
        B(3.46,1.22,0,1.41,.16,1.92,tile,True,f=('f',614,245,690,345))
        B(3.46,.88,.75,1.51,.51,.12,concrete)
        B(4.61,2.13,.75,.51,1.95,.12,concrete)
        B(4.62,2.09,1.78,.51,2.04,.3,orange)
        self.pitch(3.46,1.59,.78,1.34,1.89,2.13,.117,orange,orange,orange)
        for x in (-.19,.05):
            self.rod((x,6.61,0),(x,6.61,3.12),.08,steel,6)
        self.rod((4.707,6.12,0),(4.707,6.12,3.17),.069,steel,6)
        B(1.69,4.21,3.79,1.22,1.24,.73,steel,f=('f',509,67,573,103),t=('t',465,778,538,823))
        B(2.79,4.41,3.83,1.05,.64,.51,steel)
        B(3.09,4.54,3.79,.54,1.57,.53,steel)
        B(-2.65,5.08,3.79,.67,.69,.29,steel,t=('t',248,759,281,794))
        for y in (1.44,6.79):
            B(.24,y,3.57,8.15,.14,.47,concrete)
        for x in (-3.77,4.25):
            B(x,1.46,3.59,.15,5.42,.45,concrete)


# Lettering has its own UV region. Replacement paint never changes the shell.
SIGN_PAINT = {
    'pan_shop': (85,83,436,153),
    'juice_stall': (132,445,418,506),
    'dhaba': (194,107,745,143),
    'cafe': (271,39,615,85),
    'pizza_shop': (375,38,507,118),
    'burger_shop': (259,166,600,224),
}


def sign_panel(atlas,name):
    """Writable RGB view of the lettering only, in the packed colour atlas."""
    shop = Shop(name,atlas)
    l,t,r,b = SIGN_PAINT[name]
    u,v = shop.uv('f',l,t)
    a,c = shop.uv('f',r,b)
    return atlas.rgb[round((1-v)*atlas.size):round((1-c)*atlas.size),
                     round(u*atlas.size):round(a*atlas.size)]


def painted_atlas(pair,signs=None):
    """Measure the returns before packing. Tile material samples at source density,
    keeping the faces of signs and the complete elevations intact."""
    data = crops(pair)
    masks = {}
    sources = {}
    for name in pair:
        shop = Shop(name,None,True)
        getattr(shop,name)()
        for key,(width,height) in shop.tiles.items():
            _,v,l,t,r,b = key
            path,x,y,a,c,_ = data[name+v]
            L,T,R,D = shop.rects[VIEWS.index(v)]
            ix = lambda u: x+round((u-L)*(a-x)/(R-L))
            iy = lambda u: y+round((u-T)*(c-y)/(D-T))
            if path not in sources: sources[path] = picture(path)
            patch = sources[path][iy(t):iy(b),ix(l):ix(r)]
            brick = key==('dhaba',*DHABA_BRICK)
            if brick:
                # Stagger the joints on alternating courses.
                patch = np.concatenate([np.roll(row,shift,axis=1) for row,shift in
                                        ((patch,0),(patch[:,::-1],9),(patch,24),(patch[:,::-1],32))])
            if key[0]=='cafe' and v=='t' and l==209:
                # Continue each stripe across the awning without repeating the hem.
                patch = np.concatenate((patch[5:-5],patch[-6:4:-1]))
            if patch.shape[0]>patch.shape[1]:
                patch = patch.transpose(1,0,2)
            rows,cols = patch.shape[:2]
            rgb = np.tile(patch,(1+height//rows,1+width//cols,1))[:height,:width]
            weight = 2.4 if brick else 1
            data[key] = (rgb,0,0,width,height,weight)
            masks[key] = np.abs(rgb-.5).max(2)>.055
    if 'dhaba' in pair:
        # Reserve the original resolution of the soot-blackened oven mouth.
        data['dhaba_oven'] = ('buildings/dhaba.webp',335,527,409,564,2.4)
    atlas = Atlas(data,masks=masks)
    for name,paint in (signs or {}).items():
        panel = sign_panel(atlas,name)
        if paint.shape != panel.shape:
            raise ValueError(f'{name} needs a sign of shape {panel.shape}')
        panel[:] = paint
    return atlas


def density(shop,ob):
    """Singular values of the texture map in the plane of each triangle."""
    me = ob.data
    uv = me.uv_layers.active.data
    values = []
    for f in me.polygons:
        a,b,c = [me.vertices[i].co for i in f.vertices]
        u,v,w = [uv[i].uv for i in f.loop_indices]
        x = (b-a).normalized()
        y = f.normal.cross(x)
        frame = np.array([[(b-a).length,(c-a).dot(x)],[0,(c-a).dot(y)]])
        if abs(np.linalg.det(frame))<1e-8:
            continue
        scales = np.linalg.svd(np.array([v-u,w-u]).T @ np.linalg.inv(frame)*1024,compute_uv=False)
        values.append((scales[1],scales[0],tuple(round(v,2) for v in f.center)))
    ref = shop.A.at[shop.folder+'f'][2]*shop.k
    print('DENSITY',shop.folder,'front',round(ref,1),'range',round(min(values)[0],1),round(max(v[1] for v in values),1))
    for low,high,at in sorted(values):
        print('TEXELS',at,round(low,1),round(high,1),'LOW' if low<ref*.5 else '')


def build(name,signs=None):
    pair = next(p for p in PAIRS if name in p)
    start()
    atlas = painted_atlas(pair,signs)
    title = name.title().replace('_','')
    owner = pair[0].title().replace('_','')
    mat = material(title,atlas,metal=.25)
    shop = Shop(name,atlas,mat)
    getattr(shop,name)()
    ob = shop.m.build('Body',mat,shop.root)
    bpy.context.view_layer.update()
    density(shop,ob)
    print('SHOP',name,shop.m.tris,tuple(ob.dimensions))
    if title == owner:
        save(title,name)
    else:
        out = ROOT/'assets'/name
        src = ROOT/'blender'/name
        for path in (out,src):
            path.mkdir(exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(src/(title+'.blend')),compress=True)
        (out/(title+'.tres')).write_text(TRES.format(pair[0],owner).replace('resource_name = "'+owner+'"','resource_name = "'+title+'"'))
        bpy.ops.export_scene.gltf(filepath=str(out/(title+'.glb')), export_format='GLB',export_yup=True,
                                  export_image_format='NONE',export_animations=False)


if __name__=='__main__':
    build(sys.argv[-1])
