"""Run with blender -b --factory-startup -P scripts/models/road_shops.py -- salon
A view rectangle uses the coordinates of the original sheet at 540 units wide.
The six views now occupy matching pairs of 768 px cells at one scale.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import *

GROUPS = [('salon','mobile_shop','medical_store'), ('petrol_pump','mart'), ('kirana','tyre_shop')]
VIEWS = \
{'salon': ((6, 4.3, 3.3), [(40, 3, 272, 115), (331, 3, 493, 115), (47, 121, 265, 229), (329, 121, 487, 230), (53, 238, 243, 356), (310, 237, 494, 354)]),
 'kirana': ((6, 5, 3.4), [(36, 1, 266, 111), (300, 4, 493, 111), (42, 119, 257, 225), (306, 119, 494, 225), (53, 237, 245, 354), (300, 235, 491, 354)]),
 'mart': ((18, 12, 5.5), [(9, 15, 314, 105), (329, 15, 533, 105), (7, 122, 314, 211), (339, 122, 533, 211), (9, 232, 263, 354), (283, 224, 534, 348)]),
 'medical_store': ((5, 4, 3.65), [(50, 2, 252, 132), (322, 3, 490, 132), (51, 137, 252, 268), (319, 137, 490, 268), (54, 276, 248, 400), (303, 276, 496, 400)]),
 'mobile_shop': ((5, 3.7, 3.2), [(40, 3, 258, 120), (332, 2, 487, 120), (41, 128, 256, 240), (327, 128, 492, 240), (44, 256, 248, 373), (306, 253, 494, 371)]),
 'petrol_pump': ((21.8, 9, 7.55), [(6, 20, 304, 154), (327, 20, 536, 154), (6, 181, 304, 315), (321, 181, 536, 315), (7, 346, 261, 471), (281, 346, 534, 471)]),
 'tyre_shop': ((5, 4.3, 3.45), [(41, 3, 258, 114), (306, 3, 495, 114), (41, 123, 256, 228), (305, 120, 498, 228), (55, 238, 241, 355), (309, 238, 494, 355)])}

def title(key):
    return ''.join(w.title() for w in key.split('_'))

def crops(key):
    (w,d,h), views = VIEWS[key]
    scale = int(720/w)
    for i, v in enumerate(views):
        a = round(scale*(d if i in (1,3) else w))
        b = round(scale*(d if i>=4 else h))
        x,y = (768-a)//2+768*(i%2), (1024-b)//2
        yield key+str(i), ('buildings/'+key+('','_back','_top')[i//2]+'.webp',x,y,x+a,y+b,(1,.84,.78,.84,.75,.52)[i])

def atlas(group):
    data = dict(pair for k in group for pair in crops(k))
    masks = {}
    letters = picture('buildings/road_letters.webp')
    for k in group:
        for i in [list(VIEWS).index(k)]+([7,8,9] if k=='petrol_pump' else []):
            row = letters[i*128:i*128+128,:,:1]
            x = np.where(row[:,:,0]>.4)[1]
            glyph = row[:,x.min()-6:x.max()+7]
            # Lift the sign ground from beside the lettering, including its wear.
            patches = [(69,23,98,31),(104,13,115,15),(77,28,100,39),(84,29,110,36),
                       (164,14,168,24),(46,48,59,55),(88,23,98,32),(12,49,24,55),(12,49,24,55),(12,49,24,55)]
            x,y,X,Y=patches[i]
            a,c,u,v=VIEWS[k][1][0]
            f,l,t,r,b,_=data[k+'0']
            base=picture(f)[t:b,l:r]
            bg=base[np.linspace((y-c)*(b-t)/(v-c),(Y-c)*(b-t)/(v-c),128).astype(int)[:,None],
                    np.linspace((x-a)*(r-l)/(u-a),(X-a)*(r-l)/(u-a),glyph.shape[1]).astype(int)]
            ink=[(1,.82,.46),(1,.9,.7),(1,.93,.8),(.02,.25,.12),(.04,.09,.24),(.24,.07,.31),(.04,.13,.24),(1,.91,.67),(1,.91,.67),(1,.91,.67)][i]
            if i==1: bg=base[round((24-c)*(b-t)/(v-c)),round((101-a)*(r-l)/(u-a))]
            if i==6: bg=base[round((27-c)*(b-t)/(v-c)),round((94-a)*(r-l)/(u-a))]
            img=bg*(1-glyph)+ink*glyph
            n = 'letter'+str(i)
            data[n] = (img,0,0,img.shape[1],128,.62)
            masks[n] = np.ones(img.shape[:2],bool)
    # Remove baked silhouettes where the furniture and roof kit stand proud.
    for key,view,box,sample in [
        ('salon',4,(189,247,215,278),(155,247,181,278)),
        ('salon',1,(436,34,459,52),(436,53,459,71)),
        ('petrol_pump',5,(315,376,481,443),(379,374,404,388)),
        ('petrol_pump',0,(220,131,232,151),(235,131,247,151)),
        ('petrol_pump',0,(280,124,294,151),(215,104,221,131))]:
        if key not in group: continue
        n = key+str(view)
        f,l,t,r,b,d = data[n]
        rgb = f if n in masks else picture(f)[t:b,l:r].copy()
        a,c,u,v = VIEWS[key][1][view]
        def region(rect):
            x,y,X,Y = rect
            return np.s_[round((y-c)*(b-t)/(v-c)):round((Y-c)*(b-t)/(v-c)),round((x-a)*(r-l)/(u-a)):round((X-a)*(r-l)/(u-a))]
        if key=='salon' and view==1:
            # Keep the original fan for the projecting unit on the side.
            fan = rgb[region(box)].copy()
            dest = rgb[region((360,5,383,23))]
            dest[:] = fan[np.arange(len(dest))[:,None]*len(fan)//len(dest),np.arange(dest.shape[1])*fan.shape[1]//dest.shape[1]]
        if key=='petrol_pump' and view==0:
            source_box=(35,89,47,109) if box[0]==220 else (48,89,62,116)
            dest=rgb[region(source_box)]
            saved=rgb[region(box)].copy()
            dest[:]=saved[np.arange(len(dest))[:,None]*len(saved)//len(dest),np.arange(dest.shape[1])*saved.shape[1]//dest.shape[1]]
        source = rgb[region(sample)]
        h,w = rgb[region(box)].shape[:2]
        if key=='salon' and view==4:
            # Feather the repair at the edge of the lifted roof tank.
            edge=np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]
            weight=np.clip(np.minimum(edge,np.minimum(np.arange(w),np.arange(w)[::-1]))/8,0,1)[...,None]
            patch=source[np.arange(h)[:,None]*len(source)//h,np.arange(w)*source.shape[1]//w]
            rgb[region(box)]=weight*patch+(1-weight)*rgb[region(box)]
        elif view==5:
            rgb[region(box)] = np.tile(source,(1+h//len(source),1+w//source.shape[1],1))[:h,:w]
        else:
            rgb[region(box)] = source[np.arange(h)[:,None]*len(source)//h,np.arange(w)*source.shape[1]//w]
        masks[n] = np.abs(rgb-.502).max(2)>.055
        data[n] = (spread(rgb,14,masks[n]),l,t,r,b,d)
    # The office fills less than half the side view. Keep its windows at street scale.
    if 'petrol_pump' in group:
        for i,coords in [(1,(462,99,531,152)),(3,(326,258,399,313)),(2,(8,259,100,313))]:
            f,l,t,r,b,_=data['petrol_pump'+str(i)]
            a,c,u,v=VIEWS['petrol_pump'][1][i]
            x,y,X,Y=coords
            data['office'+str(i)]=(f,l+round((x-a)*(r-l)/(u-a)),t+round((y-c)*(b-t)/(v-c)),l+round((X-a)*(r-l)/(u-a)),t+round((Y-c)*(b-t)/(v-c)),1.5)
    return Atlas(data,masks=masks)

class Shop:
    def __init__(self,key):
        start()
        self.key = key
        self.name = title(key)
        self.group = next(g for g in GROUPS if key in g)
        self.A = atlas(self.group)
        self.M = material(self.name,self.A,metal=.25)
        self.root = pivot(self.name,(0,0,0))
        self.m = Mesh(None)
        self.cols = 0

    def paint(self,rect):
        # Project into the face plane, preserving straight edges on narrow returns.
        if callable(rect): return rect
        if isinstance(rect,str):
            name = rect
            l,t,r,b = self.A.at[name][4:]
        else:
            view = rect[4] if len(rect)>4 else 0
            name = self.key+str(view)
            a,c,u,v = VIEWS[self.key][1][view]
            x,y,end,base = self.A.at[name][4:]
            l,r = [x+(q-a)*(end-x)/(u-a) for q in rect[:4:2]]
            t,b = [y+(q-c)*(base-y)/(v-c) for q in rect[1:4:2]]
        def uv(pts,n):
            if abs(n.z)>.95: h,v = V((1,0,0)),V((0,1 if n.z>0 else -1,0))
            else:
                h = V((-n.y,n.x,0)).normalized()
                v = n.cross(h)
            p = [(q.dot(h),q.dot(v)) for q in pts]
            xx,yy = zip(*p)
            w,d = max(xx)-min(xx),max(yy)-min(yy)
            sx,sy = (r-l)/w,(b-t)/d
            if max(sx,sy)>4*min(sx,sy): sx=sy=min(sx,sy)
            return self.A.face(name,[((l+r)/2+(i-(max(xx)+min(xx))/2)*sx,(b+t)/2-(j-(max(yy)+min(yy))/2)*sy) for i,j in p])
        return uv

    def solid(self,x,y,z,w,d,h):
        c=Mesh(lambda q,n:[(0,0)]*len(q))
        c.box((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h))
        self.cols+=1
        c.build(f'Solid{self.cols}-convcolonly',self.M,self.root)

    def box(self,x,y,z,w,d,h,skin,front=None,solid=False,**sides):
        default = self.paint(skin)
        if front: sides['front']=front
        paints = {k:self.paint(v) for k,v in sides.items()}
        def choose(q,n):
            k = ('top' if n.z>0 else 'under') if abs(n.z)>.6 else ('right' if n.x>0 else 'left') if abs(n.x)>.6 else 'back' if n.y>0 else 'front'
            return paints.get(k,default)(q,n)
        self.m.box((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h),choose)
        if solid: self.solid(x,y,z,w,d,h)

    def tube(self,points,r,skin,count=6):
        self.m.tube(points,r,count,self.paint(skin))

    def sign(self,x,y,z,w,h,i=None):
        self.box(x,y,z,w,.035,h,'letter'+str(list(VIEWS).index(self.key) if i is None else i))

    def places(self,keeper,customer):
        for n,p in [('Keeper',keeper),('Customer',customer)]:
            pivot(n,(*p,0),self.root)

    def save(self):
        self.m.build('Body',self.M,self.root)
        ob=bpy.data.objects['Body']
        print('SIZE',tuple(round(q,3) for q in ob.dimensions))
        assert self.m.tris <= (1600 if self.key in GROUPS[1] else 900), self.m.tris
        save(self.name,self.key)
        owner=self.group[0]
        if owner!=self.key:
            folder=ROOT/'assets'/self.key
            for suffix in ('.webp','_RMA.webp'):
                for ext in ('','.import'): (folder/(self.name+suffix+ext)).unlink()
            (folder/(self.name+'.tres')).write_text(TRES.format(owner,title(owner)))

    def room(self,w,d,h,wall,side,left,back,roof,ceiling,floor,inside):
        b=self.box
        for s in (-1,1):
            b(s*(w/2-.09),d/2,0,.18,d,h,wall,solid=True,**({'right':side} if s>0 else {'left':left}))
        b(0,d-.1,0,w-.34,.2,h,wall,inside,True,back=back)
        if self.key=='salon':
            for i in range(3):
                for j in range(3):
                    x0=(w-.34)*(i/3-.5)
                    y0=d*j/3
                    self.m.face([(x0,y0,.065),(x0+(w-.34)/3,y0,.065),(x0+(w-.34)/3,y0+d/3,.065),(x0,y0+d/3,.065)],self.paint(floor),True)
            b(0,d/2,0,w-.34,d,.064,floor)
        else: b(0,d/2,0,w-.34,d,.065,floor)
        b(0,d/2,h-.04,w,d,.14,wall,top=roof,under=ceiling)
        self.solid(0,d/2,h-.04,w,d,.14)

def salon(s):
    b=s.box
    ivory=(344,55,381,94,1)
    gold=(45,32,260,37)
    plum=(70,23,102,32)
    iron=(126,94,143,107)
    s.room(5.9,4,2.73,ivory,(340,31,487,113,1),(334,153,481,228,3),(53,153,258,227,2),
           (60,245,233,335,4),(322,250,484,347,5),(100,266,150,308,4),(102,44,197,70))
    # Split the joinery into mirror bays, poster panels and drawers.
    for x,a in [(-1,107),(.62,166)]:
        b(x,3.74,.84,1.37,.16,1.48,gold,(a,47,a+30,69))
        b(x,3.58,.065,1.48,.48,.8,iron,(134,87,145,107))
        b(x,3.57,.83,1.56,.53,.07,gold)
        b(x,1.44,.54,.68,.62,.17,plum,(111,86,128,94))
        b(x,1.71,.68,.59,.13,.52,plum,(112,72,126,87))
        for dx in (-.34,.34):
            b(x+dx,1.43,.64,.075,.46,.2,iron,(109,78,112,88))
        s.tube([(x,1.44,.065),(x,1.44,.115),(x,1.44,.15),(x,1.44,.56)],[.29,.29,.074,.074],(116,96,121,107),9)
        s.solid(x,1.44,.065,.74,.64,1.1)
    for x,a in [(-1.89,72),(1.27,196)]:
        b(x,3.68,.94,.71,.13,1.32,gold,(a,47,a+25,80))
    b(2.07,.13,.065,1.02,.1,2.25,ivory,(217,42,252,110),True)
    for x in (-2.68,2.68): b(x,.13,0,.4,.34,2.51,ivory,(256,40,266,113),True)
    b(0,.035,2.26,6,.46,.52,gold,(44,18,267,37))
    s.sign(-1.93,-.18,2.37,1.04,.296)
    for x in (-2.68,2.68):
        s.tube([(x,0,2.75),(x,0,2.92),(x,0,3.09)],[.11,.11,.01],gold,6)
    # Continuous helical UV around the pole. Repeat a single diagonal band.
    def spiral(q,n):
        angles=[math.atan2(p.y+.26,p.x+2.68) for p in q]
        if max(angles)-min(angles)>math.pi: angles=[a%(2*math.pi) for a in angles]
        return [s.A.uv('salon0',24+(7+6*((a+math.pi)%(math.pi*2))/(2*math.pi))*720/232,
                       314+(62-17*(p.z-1.32)/.87)*396/112) for a,p in zip(angles,q)]
    s.m.tube([(-2.68,-.26,1.32),(-2.68,-.26,2.19)],.1,14,spiral)
    for side,x in [(-1,72),(1,196)]:
        b(side*2.755,1.9,.98,.075,.81,1.22,gold,**{('left' if side>0 else 'right'):(x,47,x+25,80)})
    crown=[(.53*math.cos(a),2.85+.32*math.sin(a)) for a in np.linspace(0,math.pi,9)]
    s.m.loft([[(x,y,z) for x,z in crown] for y in (-.12,.12)],s.paint((140,7,171,18)),flat=True)
    for x in (-1.72,-.16,1.22):
        b(x,3.6,1.98,.095,.3,.28,(101,51,105,58))
    s.tube([(2.95,2.91,1.95),(2.99,3.45,1.95),(2.99,3.45,2.85)],.03,iron,4)
    for x in (-2.9,2.9): b(x,2,2.82,.1,4,.12,ivory)
    b(0,3.95,2.82,5.8,.1,.12,ivory)
    b(0,.1,2.75,6,.28,.17,gold)
    s.tube([(2.96,3.76,.03),(2.96,3.76,2.89)],.043,iron,6)
    for z in (1.31,2.14): b(-2.68,-.16,z,.24,.41,.105,gold)
    s.tube([(1.79,3.2,2.82),(1.79,3.2,3.3)],.36,(225,7,231,15),16)
    b(3.05,2.86,1.86,.26,.6,.4,iron,right=(361,6,382,22,1))
    b(-.18,3.44,.87,.31,.19,1.28,iron,(144,46,161,85))
    s.places((-.98,2.29),(-.98,.71))

def petrol_pump(s):
    b=s.box
    orange=(43,48,63,56)
    steel=(75,71,78,105)
    plum=(163,60,187,64)
    stripe=(66,149,124,152)
    black=(94,119,104,126)
    wall=(12,263,30,291,2)
    b(0,4.5,5,16,9,1.14,orange,(34,46,247,64),True,back=(71,208,280,226,2),
      left=(365,208,517,226,3),right=(329,46,483,64,1),top=(26,350,210,466,4),under=(301,352,483,465,5))
    s.sign(5.44,-.013,5.48,2.55,.64)
    for x in (-6,-2,2,6):
        for y in (1.1,7.9):
            b(x,y,5,1.03,.46,.05,steel,under=(318,360,328,365,5))
    for sign in (-1,1):
        x=sign*4.65
        b(x,4.5,0,2.65,4.92,.21,stripe,solid=True,top=(48,369,89,427,4))
        for y in (2.42,6.58):
            b(x,y,.18,.42,.42,4.85,(74,79,77,108))
            b(x,y,.19,.51,.51,1.32,(72,108,78,148))
        u=x-sign*.48
        b(u,4.5,.2,.98,.74,2.19,steel,(91,111,109,148),back=(91,111,109,148),right=(392,112,405,148,1),left=(445,272,457,310,3))
        b(u,4.5,2.33,1.12,.84,.12,steel)
        for k in (-1,1):
            e=u+k*.49
            s.tube([(e,4.5,2.02),(e+k*.13,4.5,1.85),(e+k*.24,4.5,.7),(e+k*.18,4.5,.46),(e,4.5,.53),(e,4.5,1.52)],.035,black)
            b(e,4.47,1.44,.11,.16,.31,black)
    # The canopy origin is on its front edge. The office and mast are outboard.
    b(-9.04,.68,0,1.84,.98,.28,wall,solid=True)
    b(-9.04,.68,.26,1.48,.55,7.29,(11,24,16,146),(10,22,29,148),True,back=(283,184,297,309,2))
    for i,z in [(7,5.44),(8,4.84),(9,4.24)]: s.sign(-9.04,.394,z,1.34 if i!=9 else .94,.55,i)
    b(10,5.6,0,4,5,3.12,wall,(213,100,297,151),True,back='office2',right='office1',left='office3')
    b(10,5.6,3.1,4.32,5.32,.31,wall,(211,93,300,99),top=(45,364,136,460,4))
    b(11.29,2.68,0,.61,.53,1.52,(50,90,61,115),solid=True)
    s.tube([(11.58,2.68,1.25),(11.87,2.68,1.21),(11.92,2.68,.34),(11.73,2.68,.21),(11.52,2.68,.45)],.035,black)
    s.tube([(8.59,2.66,0),(8.59,2.66,.39)],[.17,.25],(38,104,45,108),10)
    for j in range(9):
        a=j*math.tau/9
        s.tube([(8.59,2.66,.34),(8.59+.31*math.cos(a),2.66+.31*math.sin(a),.92+.18*math.sin(3*a))],[.085,.02],(38,91,45,101),4)
    s.places((8.2,1.78),(10,2.35))

def kirana(s):
    b=s.box
    ochre=(353,23,413,80,1)
    timber=(174,86,220,103)
    red=(50,97,55,108)
    cloth=(43,34,253,45)
    s.room(5.64,4,2.99,ochre,(343,11,488,109,1),(310,129,449,224,3),(47,129,252,223,2),
           (57,240,240,327,4),(315,266,480,348,5),(81,292,144,323,4),(123,52,169,101))
    for sign in (-1,1):
        b(sign*2.57,.15,0,.46,.36,2.45,ochre,(45,48,54,108),True)
        s.tube([(sign*2.58,.03,1.64),(sign*2.58,-.94,2.24)],.045,timber,4)
    b(0,.06,2.29,5.7,.34,.8,ochre,(46,6,255,32))
    b(0,-.15,2.44,3.06,.12,.59,red,(96,12,210,30))
    b(2.07,-.15,2.44,1.12,.12,.59,red)
    s.sign(2.07,-.198,2.51,1.07,.43)
    b(0,.12,2.19,4.97,.27,.2,timber,(66,47,130,51))
    s.m.loft([[(x,y,z+dz) for x,y,z in [(-3,-1.04,2.2),(3,-1.04,2.2),(3,.02,2.54),(-3,.02,2.54)]] for dz in (0,.08)],s.paint(cloth),flat=True)
    b(0,-1.02,2.11,6,.06,.15,cloth)
    for x in (-1.88,-1.62,-1.36, .83,1.09,1.35):
        a=72+round((x+1.88)*36) if x<0 else 177+round((x-.83)*36)
        b(x,-.02,1.49,.21,.095,.8,(a+1,49,a+6,66))
    b(1.22,.49,.065,1.46,.77,.75,timber,(171,86,223,105),True)
    b(1.22,.49,.8,1.55,.84,.08,timber)
    b(1.48,.4,.87,.39,.28,.16,(204,77,218,83))
    s.tube([(1.48,.4,1),(1.48,.4,1.1),(1.48,.4,1.14)],[.095,.24,.24],(205,73,218,77),10)
    for j in range(3): b(2.22,.33,.065+j*.32,.52,.55,.32,(226,98-j*12,240,106-j*12),solid=True)
    for x,y,h in [(-2.1,.72,1.04),(-1.45,.72,.87),(-1.82,.13,.68),(-1.18,.13,.62),(-.85,.73,.71)]:
        s.tube([(x,y,.065),(x,y,h-.08),(x,y,h)],[.29,.31,.24],(82,91,90,104),9)
        grain=(99,88,109,91) if x>-1.4 else (64,73,79,76)
        s.tube([(x,y,h-.01),(x,y,h+.04)],[.225,.15],grain,8)
        s.solid(x,y,.06,.56,.56,h-.06)
    for x in (-2.76,2.76): b(x,2,3.07,.12,4,.14,ochre)
    b(0,3.94,3.07,5.58,.12,.14,ochre)
    b(0,0,3.07,5.72,.21,.14,red)
    s.places((1.25,1.55),(1.25,-.51))

def medical_store(s):
    b=s.box
    tile=(350,51,386,108,1)
    green=(56,22,91,34)
    wood=(56,106,95,110)
    s.room(4.9,3.78,3,tile,(337,41,483,128,1),(324,179,471,265,3),(58,177,245,264,2),
           (59,281,243,382,4),(312,283,487,390,5),(60,285,127,344,4),(99,189,214,222,2))
    for x in (-2.15,2.15): b(x,.15,.06,.55,.37,2.35,tile,(55,47,77,107),True)
    b(0,.06,2.31,5,.34,.72,tile,(55,27,246,43))
    b(0,.05,2.95,2.72,.31,.32,tile,(99,16,132,24))
    b(0,.07,3.2,1.55,.32,.45,green,(123,5,179,14))
    b(0,-.16,2.93,.77,.19,.64,tile,(137,7,166,28))
    s.sign(1.79,-.122,2.53,1.24,.4)
    b(-.77,-.13,2.27,1.94,.24,.29,tile,(84,47,155,78))
    b(.12,.14,.06,.13,.26,2.29,tile,solid=True)
    b(1.05,.45,.065,1.75,.68,.89,tile,(162,90,228,118),True)
    b(1.05,.45,.92,1.82,.75,.07,green)
    b(1.06,1.57,.065,1.79,.12,2.28,tile,(162,49,229,86),True)
    for x in (-2.33,-1.5): b(x,-.32,0,.09,.36,.42,wood)
    b(-1.92,-.32,.41,1.05,.42,.095,wood,solid=True)
    s.solid(-1.92,-.32,0,1.02,.4,.42)
    b(0,-.19,.001,4.94,.45,.064,green)
    for x in (-2.39,2.39): b(x,1.89,3.08,.12,3.78,.13,tile)
    b(0,3.72,3.08,4.86,.12,.13,tile)
    s.places((1,1.24),(1,-.51))

def mobile_shop(s):
    b=s.box
    blue=(358,46,389,104,1)
    gold=(168,14,176,21)
    steel=(53,46,63,101)
    wire=(97,29,100,36)
    s.room(4.85,3.28,2.71,blue,(355,24,482,116,1),(332,151,472,237,3),(47,151,249,236,2),
           (101,262,238,346,4),(318,262,485,364,5),(102,263,160,329,4),(67,56,154,87))
    for x in (-2.28,.33,2.28): b(x,.13,0,.25,.32,2.4,blue,(49,55,60,114),True)
    b(-.99,.86,.065,2.38,.62,.85,blue,(80,89,155,112),True)
    b(-.99,.86,.89,2.45,.7,.08,steel)
    b(1.27,.21,.065,1.68,.44,2.29,blue,(169,49,235,111),True)
    b(0,.07,2.26,5,.34,.5,blue,(48,43,242,52))
    b(1.09,-.19,2.3,2.06,.4,.79,gold,(162,10,242,35))
    s.sign(-.62,-.287,2.31,1.31,.41)
    b(-.62,-.18,2.29,1.36,.2,.46,gold)
    b(-1.1,.07,2.16,2.54,.32,.12,steel)
    for x in (-1.84,-1.37):
        s.tube([(x+.17*math.cos(a),-.21,2.48+.17*math.sin(a)) for a in np.linspace(0,math.tau,11)],.031,wire,5)
    for z in (2.76,2.81,2.86):
        s.tube([(-2.33,-.09,z),(-1.95,-.18,z-.17),(-1.47,-.21,z-.06),(-.85,-.14,z-.04),(.09,-.15,z)],.019,wire,4)
    for x in (-2.38,2.38): b(x,1.64,2.79,.09,3.28,.13,blue)
    b(0,3.23,2.79,4.82,.09,.13,blue)
    s.tube([(-1.72,2.55,2.8),(-1.72,2.55,3.2)],.34,(73,132,92,145,2),14)
    s.places((-.99,1.7),(-.99,.04))

def mart(s):
    b=s.box
    panel=(366,34,463,88,1)
    orange=(114,48,199,52)
    metal=(115,240,180,289,4)
    dark=(127,69,135,97)
    b(0,5,0,17.8,10,4.62,panel,(18,26,304,102),back=(14,135,304,209,2),
      right=(354,29,527,102,1),left=(343,135,510,209,3),top=(14,235,259,331,4),under=(295,251,523,343,5))
    s.solid(0,5.6,0,17.8,8.8,4.62)
    for sign in (-1,1):
        s.solid(5.55*sign,.6,0,6.7,1.2,4.62)
        b(sign*2.28,-1.41,0,.24,.26,2.93,orange,solid=True)
        b(sign*8.84,5,4.56,.12,10,.19,metal)
        s.tube([(sign*8.93,.23,0),(sign*8.93,.23,4.21),(sign*8.87,.23,4.32)],.07,metal,8)
    b(0,9.92,4.58,17.8,.16,.18,metal)
    b(0,.04,4.58,18,.18,.18,orange)
    b(0,-.79,2.9,5.95,1.68,.42,orange,(111,47,205,54),under=(124,54,191,60))
    b(0,-.14,3.65,11.52,.32,1.02,orange,(72,26,256,41))
    b(7.12,-.14,3.65,2.81,.32,1.02,orange)
    s.sign(7.12,-.3,3.77,2.65,.79)
    for x in (-5.62,-2,2,5.62):
        b(x,-.07,4.63,.065,.15,.46,dark)
        b(x,-.16,5.05,.49,.34,.17,metal,(72,16,78,19))
    # Returns, lintel and loading threshold stand out from the service shutter.
    for y in (6.86,9.36): b(8.94,y,0,.18,.14,2.89,metal)
    b(9,8.11,2.81,.3,2.84,.18,metal)
    b(9.04,8.11,0,.34,2.66,.1,metal)
    for x,y,w in [(-7.51,8.02,1.47),(7.66,7.55,.78)]:
        b(x,y,4.6,w,1,.46,metal,top=(22,246,44,261,4) if x<0 else (237,252,248,263,4))
    # Tightly nested carts. One frame and a pair of rollers per basket.
    for i in range(4):
        x=-7.53+i*.84
        b(x,-.71,.43,.85,.61,.48,metal,(27,90,43,98))
        b(x,-.71,.19,.86,.49,.075,dark)
        for y in (-.98,-.44):
            s.tube([(x-.4,y,.21),(x-.48,y,.93),(x-.58,y,1)],.026,metal,4)
        s.tube([(x-.58,-1,1),(x-.58,-.42,1)],.041,orange,6)
        for offset in (-.29,.29):
            for y in (-.97,-.52): s.tube([(x+offset,y,.1),(x+offset,y+.06,.1)],.1,dark,14)
    s.solid(-6.27,-.71,0,3.55,.73,1)
    s.places((2.8,-.58),(1.22,-.67))

def tyre_shop(s):
    b=s.box
    beam=(50,42,54,104)
    metal=(94,145,197,219,2)
    rust=(65,5,235,15)
    yellow=(209,89,232,97)
    rubber=(66,72,79,87)
    floor=(54,110,239,112)
    b(0,2.03,0,4.66,4.08,.06,floor,top=(81,185,151,215,2))
    b(0,3.98,0,4.64,.12,2.51,metal,(129,53,195,76),True,back=(52,150,245,223,2))
    for sign in (-1,1):
        x=2.26*sign
        b(x,.12,0,.16,.16,3.02,beam,solid=True)
        b(x,3.29,0,.14,1.48,2.49,metal,solid=True,right=(435,36,484,108,1),left=(313,151,374,224,3))
        s.tube([(x,.13,2.25),(x,1,2.93)],.06,beam,4)
        s.tube([(x,0,3.03),(x,4,2.46)],.1,beam,4)
    s.m.loft([[(x,y,z+dz) for x,y,z in [(-2.5,-.24,3.08),(2.5,-.24,3.08),(2.5,4.12,2.46),(-2.5,4.12,2.46)]] for dz in (0,.11)],s.paint((59,244,235,348,4)),flat=True)
    b(.54,.08,2.47,3.52,.19,.65,rust,(92,19,241,35))
    b(-1.76,.08,2.47,1.08,.19,.65,rust,(86,20,99,33))
    s.sign(-1.73,-.027,2.58,1.04,.43)
    # Closed annular sections, including the bore. Stand a loose casing on its edge.
    def tyre(x,y,z,axis):
        s.m.lathe(V((x,y,z)),axis,[(-.12,.18),(-.12,.34),(.12,.34),(.12,.18),(-.12,.18)],14,s.paint(rubber))
    for j in range(3): tyre(-1.77,.84,.18+j*.24,(0,0,1))
    for j in range(2): tyre(-1.05,.89,.18+j*.24,(0,0,1))
    tyre(-1.7,.33,.4,(0,-1,0))
    s.solid(-1.4,.73,.06,1.42,1.11,.73)
    b(.18,3.35,.89,1.8,.81,.1,(133,75,189,81))
    for x in (-.61,.97): b(x,3.35,.06,.12,.7,.86,beam)
    s.solid(.18,3.35,.06,1.8,.81,.93)
    s.tube([(1.24,.8,.43),(2.01,.8,.43)],.26,yellow,10)
    b(1.63,.8,.65,.49,.36,.29,beam,(211,73,229,85))
    b(1.63,.8,.06,.64,.32,.16,beam)
    s.solid(1.63,.8,.06,.9,.58,.89)
    s.places((.06,2.43),(.06,.73))

if __name__=='__main__':
    s=Shop(sys.argv[-1])
    globals()[s.key](s)
    s.save()
