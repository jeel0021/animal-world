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
            result[name+v] = (path,x,y,x+a,y+b,(1.35,.78,.9,.78,1,.55)[i])
    return result


class Shop(House):
    def __init__(self,name,atlas,mat=None):
        self.folder, self.A, self.M = name,atlas,mat
        self.name = name.title().replace('_','')
        self.w,self.d,self.h,self.rects = spec[name]
        self.s,self.g,self.cx,self.cols = 1,0,0,0
        self.m = Mesh(None)
        self.far = mat is None
        if not self.far:
            self.root = pivot(self.name,(0,0,0))

    def uv(self,v,x,y):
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
            xy *= scale if side in faces else min(scale)
            return [self.uv(v,l+x,t+y) for x,y in xy]
        return apply

    def block(self,x,y,z,w,d,h,p,collide=False,**faces):
        self.m.box((x-w/2,y,z),(x+w/2,y+d,z+h),self.paint(p,**faces))
        if collide and not self.far:
            self.solid(x-w/2,x+w/2,-z-h,y,y+d,-z)

    def rod(self,a,b,r,p,count=4):
        self.m.tube([a,b],r,count,self.paint(p))

    def pot(self,x,y,z,profile,p,count=8,axis=(0,0,1)):
        """Turn a picture around its own centre line."""
        height = profile[-1][0]
        radius = max(r for _,r in profile)
        v,l,t,r,b = p
        def wrap(q,n):
            if abs(n.dot(V(axis)))>.95:
                return self.paint(p)(q,n)
            return [self.uv(v,(l+r)/2+(a.x-x if axis[2] and abs(n.y)>.7 else a.y-y)*(r-l)/(2*radius),
                            b-(a-V((x,y,z))).dot(V(axis))*(b-t)/height) for a in q]
        self.m.lathe((x,y,z),axis,profile,count,wrap,True)

    def pitch(self,x,w,y,end,z,high,thick,p,top,under):
        self.m.loft([[(a,y,z-thick),(a,end,high-thick),(a,end,high),(a,y,z)]
                     for a in (x-w/2,x+w/2)],self.paint(p,t=top,u=under),flat=True)

    def places(self,keeper,customer):
        if not self.far:
            pivot('Socket_Keeper',keeper,self.root)
            pivot('Socket_Customer',customer,self.root)

    def seat(self,x,y,z,w,d,h,p,legs,back=False):
        self.block(x,y,z+h-.07,w,d,.07,p,True)
        for s in (-1,1):
            for a in (y+.045,y+d-.045):
                cx = x+s*(w/2-.055)
                self.m.loft([[(cx+i,a+j,b) for i,j in ((-.035,-.035),(.035,-.035),(.035,.035),(-.035,.035))]
                             for b in (z,z+h-.04)],self.paint(legs),caps=False,flat=True)
        if back:
            self.block(x,y+d-.06,z+h-.02,w,.06,.35,back,f=back)

    def pan_shop(self):
        B = self.block
        wood = ('r',624,101,800,375)
        trim = ('f',85,539,177,553)
        plank = ('u',534,1407,794,1454)
        self.places((0,1.05,.23),(0,.2,.21))
        if not self.far:
            for x in (-1,.5):
                self.solid(x,x+.5,-2.78,1.53,1.625,-.22)
        self.pitch(0,2.4,0,1.75,2.73,2.95,.065,('f',49,32,454,62),
                   ('t',45,1307,418,1671),('u',523,1316,797,1368))
        B(0,.11,2.18,2.18,.33,.55,wood,f=('f',52,73,458,169))
        B(0,.38,.11,2.14,1.25,.12,plank,True,f=trim,u=('u',498,1381,831,1667))
        B(0,.04,0,.78,.37,.21,trim,True,f=('f',186,544,326,579))
        for s in (-1,1):
            B(s*1.01,.39,.22,.12,1.23,2.49,wood,True,
              r=('r',597,88,828,536),l=('l',552,714,781,1152),f=('f',56,225,69,396))
        B(0,1.53,.22,2.02,.095,2.65,wood,b=('b',49,704,447,1155),f=('f',136,196,214,375))
        B(0,.37,.22,1.96,.34,.69,wood,True,f=('f',79,416,436,536))
        B(0,.34,.89,2.01,.4,.057,plank,f=('f',72,404,443,413))
        if self.far:
            B(0,.39,.94,1.89,.02,1.25,wood,f=('f',79,173,434,402))
            return
        for s in (-1,1):
            for y in (.37,1.46):
                B(s*.982,y,0,.18,.17,.135,trim)
            self.pitch(s*1.02,.096,.385,1.626,2.734,2.897,.20,wood,wood,wood)
            self.rod((s*.97,.44,1.88),(s*.97,.16,2.22),.052,trim)
        for z in (1,1.32,1.64,1.96):
            B(0,1.38,z,1.93,.165,.026,plank)
        for x in (-.6,.6):
            B(x,1.39,1,.026,.15,.99,plank)
        for x,end,left in [(-.83,1.32,90),(-.7,1.42,115),(.72,1.36,383),(.84,1.32,407)]:
            packet = ('f',left,218,left+16,308 if end>1.4 else 320)
            B(x,.4,end,.1,.022,.64 if end<1.36 else 1.96-end,packet,f=packet,b=packet)
            self.rod((x,.41,1.95),(x,.41,2.2),.005,plank)
        for i in range(3):
            x=90+42*i
            self.pot(-.77+.222*i,.505,.947,[(0,.097),(.259,.097),(.326,.076)],('f',x,342,x+34,400),7)
        for x,h,l in [(.61,.266,351),(.823,.21,396)]:
            self.pot(x,.5,.947,[(0,.066),(h*.54,.101),(h*.82,.065),(h,.085)],('f',l,355,l+28,399),7)
        self.pot(.297,.5,.947,[(0,.15),(.035,.18),(.105,.057)],('f',286,381,343,400),6)
        self.rod((0,.32,1.99),(0,.32,2.2),.012,plank)
        self.pot(0,.32,1.86,[(0,.032),(.055,.047),(.063,.156),(.145,.052)],('f',235,202,282,228),7)

    def dhaba(self):
        B = self.block
        clay = ('b',265,482,341,596)
        stone = ('r',1338,270,1405,304)
        metal = ('f',58,171,68,284)
        wood = ('u',1069,748,1221,757)
        steel = ('f',178,189,198,214)
        self.places((-2,6.77,.2),(-2,5.22,.2))
        B(0,.45,0,13.56,7.08,.2,stone,True,f=('f',51,312,848,321),b=('b',54,625,837,635))
        B(0,7.22,.18,13.26,.3,3.62,clay,True,b=('b',57,465,837,623),f=('f',449,172,542,228))
        for y,end,z,high,t,b in [(0,4,3.73,5,845,990),(4,8,5,3.73,693,840)]:
            self.pitch(0,14,y,end,z,high,.13,wood,('t',76,t,686,b),('u',858,t,1420,b))
        B(0,.39,2.92,13.37,.18,.87,wood,f=('f',54,103,844,148))
        for x in (-6.5,-2,2.38,6.5):
            B(x,.53,.18,.218,.22,3.55,metal,True,f=metal)
        if self.far:
            B(0,5.8,.2,10.1,1.46,1.96,clay,f=('f',145,169,743,290))
            return
        for s in (-1,1):
            x = s*6.51
            B(x,3.21,.19,.22,.21,3.56,metal,True)
            B(x,5.85,.18,.22,1.6,3.6,clay,True,l=('l',1023,461,1117,622),r=('r',1368,128,1408,193))
            self.m.loft([[(a,.44,3.53),(a,7.56,3.53),(a,4,4.89)] for a in (x-.09,x+.09)],
                        self.paint(wood,r=('r',1016,30,1418,119),l=('l',1017,368,1422,456)))
            B(x,.42,.19,.47,.46,.29,stone,True)
            B(x,3.1,.19,.46,.46,.29,stone,True)
        for x in (-2,2.38):
            B(x,.42,.19,.47,.46,.29,stone,True)
        for x in (-6.5,-2,2.38,6.5):
            for y,z in ((.52,3.7),(7.48,3.7)):
                self.rod((x,y,z),(x,4,4.82),.105,metal)
        for a,b in [(-6.5,-2),(-2,2.38),(2.38,6.5)]:
            for x,v in ((a,b),(b,a)):
                self.rod((x,.53,2.95),((a+b)/2,.53,2.62),.021,wood)
                for k in (.24,.54,.86):
                    cx,z = x+(v-x)*k/2,2.95-.33*k
                    self.m.lathe((cx,.53,z),(0,0,1),[(-.13,0),(-.074,.059),(0,0)],4,
                                 self.paint(('f',182,162,189,169)),True)
        for x in (-4.5,-2.92,3.55):
            B(x,6.91,1.22,1.51,.33,1.46,wood,f=('f',167,176,254,229))
        for x,w in ((-3.02,4.29),(3.28,3.4)):
            B(x,5.82,.2,w,.73,1.07,('f',157,239,302,253),True,f=('f',157,234,310,253))
            B(x,5.78,1.23,w+.08,.81,.08,wood)
        B(-.18,5.86,.2,1.38,1.38,1.08,('f',401,235,467,281),True)
        self.pot(-.18,6.52,1.27,[(0,.66),(.34,.52),(.53,.31),(.54,.23)],('f',404,203,468,230),12)
        B(5.74,5.92,.2,1,1.05,.62,stone,True)
        self.pot(5.74,6.44,.82,[(0,.33),(.12,.39),(.78,.39),(.91,.25),(.96,.29)],('r',1360,203,1400,265),10)
        for x in (-5.19,-2.99):
            self.seat(x,1.06,.2,1.7,2.05,.65,('f',105,266,173,279),('f',84,274,91,306))
            for s in (-1,1):
                B(x+s*.807,1.04,.79,.1,2.11,.09,wood)
        for x in (.25,3.87):
            self.seat(x,1.92,.2,2.76,1,.86,('f',390,257,541,264),metal)
            for y in (1.23,3.27):
                self.seat(x,y,.2,2.07,.41,.45,('f',410,283,529,291),wood)
            for dx,h,r in ((0,.29,.119),(-.32,.15,.061)):
                self.pot(x+dx,2.32,1.06,[(0,r*.85),(h,r)],steel,7)


def build(name):
    pair = next(p for p in PAIRS if name in p)
    start()
    atlas = Atlas(crops(pair))
    title = name.title().replace('_','')
    owner = pair[0].title().replace('_','')
    mat = material(title,atlas,metal=.25)
    shop = Shop(name,atlas,mat)
    getattr(shop,name)()
    ob = shop.m.build('Body',mat,shop.root)
    bpy.context.view_layer.update()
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
