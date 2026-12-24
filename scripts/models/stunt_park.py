"""blender -b --factory-startup -P scripts/models/stunt_park.py
Orthographic sheets in concept/stunt_park at 470 pixels per longest dimension.
Use the corresponding full-resolution painted details for the shared atlas.
"""
import sys
from pathlib import Path
from math import pi, sin, cos, atan2
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, V, bpy, material, pivot, save, start

start()
crops = {}
def sample(key, sheet, *rects):
    for i, rect in enumerate(rects):
        crops[key+str(i)] = (f'stunt_park/source{sheet}.webp', *rect, 1)

sample('vault',0,(139,63,307,199),(482,66,598,196),(767,65,929,198),(1096,65,1214,198))
sample('low',0,(53,290,396,372),(506,292,558,371),(669,292,1015,372),(1124,293,1176,371))
sample('high',0,(92,441,359,611),(515,441,554,610),(708,442,976,611),(1136,443,1166,612))
sample('roof',0,(85,739,321,862),(400,740,611,858),(691,740,915,862),(995,739,1205,860))
sample('gap',2,(17,109,136,236),(436,103,533,244),(578,109,693,237),(1003,102,1092,242))
sample('step',1,(254,454,327,584),(438,455,502,581),(611,453,680,581),(949,454,1017,581))
sample('mat',2,(30,399,373,450),(426,393,544,447),(592,396,937,448),(985,394,1107,447),(1160,315,1432,454),(1490,316,1753,453))
sample('cap',0,(1254,301,1486,334))
sample('wood',0,(1336,51,1477,196))
sample('stone',0,(1272,671,1390,851))
sample('steel',0,(1617,74,1709,175))
sample('tank',0,(261,668,307,699))
sample('cane',1,(1241,656,1258,735))
sample('beam',1,(26,282,364,298),(1091,305,1385,342))
sample('stripe',1,(76,69,305,79))
sample('tyre',2,(120,517,282,563),(688,516,845,563))
sample('drum',2,(54,726,143,869),(440,725,523,871),(627,726,718,869),(1012,725,1092,870),(1163,763,1224,828))
sample('road',3,(1178,328,1443,416),(1176,51,1443,212),(1148,757,1424,854))
sample('ring',4,(455,326,481,492),(1019,327,1045,492))
sample('arrow',4,(60,671,240,756),(708,671,889,753))
atlas = Atlas(crops,1024,keep=crops)
print("Arrow UV",atlas.uv("cap0",1410,318))
mat = material('StuntPark',atlas,metal=.28)
bpy.data.images['StuntPark_RMA'].scale(512,512)
root = pivot('StuntPark',(0,0,0))

def uv(k,u,v):
    *_,l,t,r,b = atlas.at[k]
    return atlas.uv(k,l+1+u*(r-l-2),t+1+v*(b-t-2))

def paint(key,cap='steel',bounds=None):
    def project(points,n):
        axis = max(range(3),key=lambda i:abs(n[i]))
        side = [(1 if n.x>0 else 3),(0 if n.y<0 else 2),(4 if n.z>0 else 5)][axis]
        k = key+str(side)
        if k not in crops:
            k = (cap if axis==2 else key)+'0'
        if bounds:
            x,y,z,w,d,h = bounds
            if key=='drum' and axis!=2:
                k = 'drum0'
            if key=='beam' and side==4:
                k = 'beam1'
            if key=='arrow' and side==2:
                k = 'arrow1'
            # Trim the crop for a narrow edge instead of squeezing the entire view into it.
            *_,l,t,r,b = atlas.at[k]
            ratio = ((w if axis else d)/(d if axis==2 else h))*(b-t)/(r-l)
            if ratio>3 or ratio<1/3:
                def trim(a,b):
                    return uv(k,.5+(a-.5)*min(1,ratio),.5+(b-.5)*min(1,1/ratio))
            else:
                def trim(a,b):
                    return uv(k,a,b)
            coords = [((p.x-x)/w+.5,(p.y-y)/d+.5,(p.z-z)/h) for p in points]
            return [trim(*[(a,1-c),(b,1-c),(1-a,1-c),(1-b,1-c),(a,1-b),(a,b)][side]) for a,b,c in coords]
        # Unroll each narrow curved strip in its own plane.
        e = (points[1]-points[0]).normalized()
        if abs(n.z)<.99:
            e = V((-n.y,n.x,0)).normalized()
        f = n.cross(e)
        u,v = zip(*[(p.dot(e),-p.dot(f)) for p in points])
        w,h = max(u)-min(u),max(v)-min(v)
        *_,l,t,r,b = atlas.at[k]
        ratio = w*(b-t)/(h*(r-l))
        return [uv(k,(a-min(u))/w*min(1,ratio*2),(b_-min(v))/h*min(1,2/ratio)) for a,b_ in zip(u,v)]
    return project

def begin():
    global mesh
    mesh = Mesh(paint('steel'))
    mesh.edge = 0

def finish(name):
    obj = mesh.build(name,mat,root,angle=32)
    bpy.context.view_layer.update()
    print('PARK',name,mesh.tris,tuple(round(q,3) for q in obj.dimensions))
    assert 40 <= mesh.tris <= 350
    assert abs(min(p.co.z for p in obj.data.vertices))<.001

def box(x,y,z,w,d,h,key,cap='steel',bevel=0):
    mesh.box((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h),paint(key,cap,(x,y,z,w,d,h)),bevel)

def block(x,w,d,h,key):
    box(x,0,0,w,d,h-.1,key,'stone',.012)
    box(x,0,h-.1,w,d,.1,'cap','wood' if key=='vault' else 'stone',.012)

for name,w,d,h,key in [('VaultBox',1.12,.56,1,'vault'),('LowWall',3,.35,1,'low'),
                       ('HighWall',3,.5,2.2,'high'),('RoofBlock',3,3,2.2,'roof')]:
    begin()
    block(0,w,d,h,key)
    if key=='roof':
        mesh.lathe((.9,.9,2.2),(0,0,1),[(0,.395),(.055,.4),(.072,.39),(.72,.39),(.74,.4),(.8,.39)],16,paint('tank'),True)
    finish(name)
begin()
for x in [-2.5,2.5]:
    block(x,2,2,2.2,'gap')
finish('GapBridge')
begin()
for j,h in enumerate([.6,1,1.4]):
    block(2.8*(j-1),.8,.8,h,'step')
finish('StepPillars')
begin()
for j,h in enumerate([1,2,2.9,3.8]):
    x = j-1.5
    for dx in [-.4,.4]:
        for y in [-.85,.85]:
            mesh.tube([(x+dx,y,0),(x+dx,y,h-.24)],.05,5,paint('wood'))
    if j:
        box(x-.35,0,h-.69,.12,1.6,.14,'cane','wood')
    box(x,0,h-.24,1,2,.24,'cap','wood')
finish('Scaffold')
begin()
for x in [-1.1,1.1]:
    box(x,0,0,.3,.3,.05,'steel')
    mesh.tube([(x,0,.05),(x,0,.88)],.06,10)
mesh.tube([(-1.25,0,.94),(1.25,0,.94)],.06,12,paint('stripe','stripe'))
finish('RailBar')
begin()
for x in [-1.8,1.8]:
    for y in [-.32,.32]:
        box(x,y,0,.12,.12,.75,'steel')
    box(x,0,.75,.16,.8,.08,'steel')
box(0,0,.83,5,.4,.17,'beam','wood')
finish('BeamPlank')
begin()
for z,h in [(0,.02),(.02,.28),(.3,.02)]:
    box(0,0,z,2.4,1.4,h,'mat','mat',.018)
finish('CrashMat')
begin()
for x in [-.76,0,.76]:
    mesh.lathe((x,0,0),(0,0,1),[(0,.34),(.03,.33),(.92,.33),(.95,.34)],14,paint('drum','steel',(x,0,0,.68,.68,.95)),True)
finish('BarrelRow')
begin()
for j in range(3):
    mesh.lathe((0,0,j*.26),(0,0,1),[(0,.45),(.26,.45),(.26,.233),(0,.233),(0,.45)],16,paint('tyre'))
finish('TyreStack')
begin()
mesh.lathe((0,0,3.2),(0,1,0),[(-.15,2.5),(.15,2.5),(.15,2.25),(-.15,2.25),(-.15,2.5)],36,paint('ring','ring'))
for x in [-1.7,1.7]:
    box(x,0,0,.6,.8,1.65,'gap','steel')
finish('HoopFire')
begin()
for x in [-.67,.4]:
    box(x,0,0,.34,.4,.1,'stone','stone')
    mesh.tube([(x,0,.1),(x,0,.9)],.05,8,paint('cane'))
box(-.32,0,.9,1.36,.14,.6,'arrow')
mesh.loft([[(.36,y,.7),(1,y,1.2),(.36,y,1.7)] for y in [-.07,.07]],paint('cap'))
finish('RampSign')

def fold(t):
    return 1-abs(t%2-1)

# The turn and slopes use the same sections as their collision shapes.
for name,w,d,h in [('KickRamp',3,5,1.2),('LongRamp',4,12,2.5),('LandingRamp',4,12,2.5),('QuarterPipe',6,3,3)]:
    begin()
    def surface(ps,n):
        # Fold the painted road at section boundaries. Each repeat meets its
        # mirror at the same texture edge, without changing the wheel surface.
        if n.z>0:
            def road(p):
                if h==3:
                    return uv('road1',p.x/w+.5,fold(atan2(p.y+1.5,3-p.z)*4/pi))
                return uv('road1',fold((p.y/d+.5)*(2 if d>5 else 1)),p.x/w+.5)
            return [road(p) for p in ps]
        if abs(n.x)>.99:
            start=min(p.y for p in ps)
            length=max(p.y for p in ps)-start
            reverse=round((start+d/2)/length)%2
            return [uv('high2',abs(reverse-(p.y-start)/length),1-p.z/h) for p in ps]
        return paint('high','stone',(0,0,0,w,d,h))(ps,n)
    profile = []
    for j in range(33):
        t = j/32
        a,b = (sin(pi*t/2),1-cos(pi*t/2)) if h==3 else (t,t*t if h==1.2 else t*(1+t)/2)
        profile.append(((a-.5)*d,h*b))
    if name=='LandingRamp':
        profile = [(-y,z) for y,z in reversed(profile)]
    # Keep the original 32 top strips. Split the two brick elevations into
    # bays no longer than 3 m instead of stretching one end crop over 12 m.
    sections = 4 if d>5 else (2 if d>3 else 1)
    step = 32//sections
    for j in range(sections):
        arc = profile[j*step:(j+1)*step+1]
        left,right = arc[0][0],arc[-1][0]
        face = [(left,0),*arc,(right,0)]
        mesh.face([(-w/2,y,z) for y,z in face],surface,True)
        mesh.face([(w/2,y,z) for y,z in reversed(face)],surface,True)
        mesh.face([(-w/2,left,0),(-w/2,right,0),(w/2,right,0),(w/2,left,0)],surface,True)
    for (a,b),(c,e) in zip(profile,profile[1:]):
        mesh.face([(-w/2,a,b),(w/2,a,b),(w/2,c,e),(-w/2,c,e)],surface,True)
    x = -w/2 if name=='LandingRamp' else w/2
    y = -d/2 if name=='LandingRamp' else d/2
    mesh.face([(x,y,0),(-x,y,0),(-x,y,h),(x,y,h)],surface,True)
    finish(name)
begin()
def bank(ps,n):
    if n.z>.5:
        return [uv('road0',((p.x+6.5)**2+(p.y+6.5)**2)**.5/6-7/6,fold(atan2(p.y+6.5,p.x+6.5)*20/pi)) for p in ps]
    return paint('gap','stone')(ps,n)
rings = []
for j in range(41):
    a = j*pi/80
    rings.append([(r*cos(a)-6.5,r*sin(a)-6.5,z) for r,z in
                  [(7,0),(13,0),(13,.01+1.39*sin(2*a)**2),(7,.01)]])
mesh.loft(rings,bank)
finish('BankTurn')
save('StuntPark','stunt_park')
