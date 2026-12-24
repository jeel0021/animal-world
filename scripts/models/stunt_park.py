"""blender -b --factory-startup -P scripts/models/stunt_park.py
Orthographic sheets in concept/stunt_park at 470 pixels per longest dimension.
Reuse the original profiles and painted details from the Old City asset sets.
"""
import sys
from pathlib import Path
from math import pi, sin, cos, atan2
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, V, bpy, material, pivot, save, shrink, start
import numpy as np

start()
crops = {}
def sample(key, sheet, *rects):
    for i, rect in enumerate(rects):
        crops[key+str(i)] = (f'stunt_park/source{sheet}.webp', *rect, 1)

def painted_asset(path, region=None):
    image = bpy.data.images.load(str(Path.cwd()/'assets'/path), check_existing=True)
    w,h = image.size
    rgba = np.empty(w*h*4, dtype=np.float32)
    image.pixels.foreach_get(rgba)
    rgb = rgba.reshape(h,w,4)[::-1,:,:3]
    if region:
        l,t,r,b = region
        rgb = rgb[t:b,l:r]
    return rgb.copy()

def tile(name, rgb, detail=1):
    h,w = rgb.shape[:2]
    crops[name] = (rgb,0,0,w,h,detail)

def tint(rgb, colour, amount):
    gray = rgb @ np.array([.22,.70,.08])
    return rgb*(1-amount) + gray[:,:,None]*np.array(colour)*amount

brick = shrink(painted_asset('surfaces/Brick.webp'), .23)
plaster = painted_asset('tile_house_a/TileHouseA.webp',(20,121,289,380))
plaster = shrink(plaster,.88)
# Irregular plaster remnants reveal the existing brick in a band near the foot.
size = min(plaster.shape[0],brick.shape[0])
brick = brick[:size,:size]
plaster = plaster[:size,:size]
v,u = np.mgrid[0:size,0:size]/size
edge = .68 + .10*np.sin(12*u) + .08*np.sin(23*u+1.5) + .045*np.cos(67*u)
mask = np.clip((v-edge)*28+.5,0,1)[:,:,None]
tile('wall0',plaster*(1-mask) + brick*mask)
tile('brick0',brick)
roof_sheet = 'stunt_park/RoofBlock_terrace_views.webp'
for i, (left,right) in enumerate([(108,421),(479,774),(835,1147),(1209,1496)]):
    crops['roof'+str(i)] = (roof_sheet,left,192,right,434,.79)
crops['tile0'] = (roof_sheet,479,198,773,223,1.0)
crops['deck0'] = (roof_sheet,618,600,824,883,.76)
tile('carved0',painted_asset('wall_old/WallOld.webp',(458,553,568,604)))
tile('garland0',painted_asset('props/Props.webp',(407,361,529,541)))
tile('pier0',painted_asset('island_props/IslandWild.webp',(361,647,626,766)))
sample('wood',0,(1336,51,1477,196))
sample('stone',0,(1272,671,1390,851))
sample('steel',0,(1617,74,1709,175))
sample('tank',0,(261,668,307,699))
sample('cane',1,(1241,656,1258,735))
sample('beam',1,(1091,305,1385,342))
sample('tyre',2,(680,516,841,560))
earth = shrink(painted_asset('surfaces/Dirt.webp'),.15)
tile('sand0',painted_asset('props/Props.webp',(681,1095,797,1253)))
sacks = shrink(painted_asset('props/Props.webp',(1060,852,1288,1056)),.68)
tile('sack0',sacks)
straw = painted_asset('island_props/IslandVillage.webp',(76,952,248,1080))
straw = np.concatenate([straw[:,::-1],straw,straw[:,::-1]],axis=1)
for i in (straw.shape[1]//3,2*straw.shape[1]//3):
    straw[:,i-3:i+3] *= .59
    straw[:,i-7:i-3] = straw[:,i-7:i-3]*.6 + np.array([.19,.125,.048])
tile('straw0',straw,.7)
stone = shrink(painted_asset('surfaces/Paving.webp'),.29)
stone = tint(stone,(1.39,1.12,.78),.83)
# Patina comes from a crop of the existing mossy wall, against the sandstone.
moss = painted_asset('island_props/IslandWild.webp',(365,720,607,762))
moss = shrink(moss,.6)
moss_strip = moss[np.arange(stone.shape[0]) % moss.shape[0]]
width = min(7,stone.shape[1]//16)
falloff = np.linspace(.63,0,width)[None,:,None]
stone[:,:width] = moss_strip[:,:width]*falloff + stone[:,:width]*(1-falloff)
stone[:,-width:] = stone[:,:width][:,::-1]
h,w = stone.shape[:2]
# Paint the kerb and its faded guide into the atlas. The running surface
# remains one uninterrupted mesh and the edge adds no wheel obstacle.
across = np.minimum(np.arange(w),np.arange(w)[::-1])/w
kerb = across < .037
guide = (across >= .037) & (across < .049)
road = stone.copy()
road[:,kerb] = tint(stone[:,kerb],(1.42,1.34,1.17),.91)
road[:,guide] = tint(stone[:,guide],(1.29,1.07,.68),.68)
tile('road0',road)
tile('ochre0',tint(stone[28:65,28:66],(1.61,1.1,.48),.94))
masks = {name: np.ones(rgb.shape[:2],bool) for name,(rgb,*_) in crops.items() if isinstance(rgb,np.ndarray)}
atlas = Atlas(crops,1024,keep=crops,masks=masks)
print("Arrow UV",atlas.at["ochre0"],atlas.uv("ochre0",19,19))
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
    trim = 'wood' if key == 'wood' else 'stone'
    box(x,0,h-.1,w,d,.1,trim,trim,.012)

for name,w,d,h,key in [('VaultBox',1.12,.56,1,'wood'),('LowWall',3,.35,1,'wall'),
                       ('HighWall',3,.5,2.2,'wall')]:
    begin()
    block(0,w,d,h,key)
    finish(name)

begin()
# RoofBlock_terrace_views shows tile aprons along the two side walls.
# Their upper edge is recessed into the plaster. The 2.2 m climbing
# face and its straight landing edge are still at the original outline.
def terrace_paint(points,n):
    bottom = min(p.z for p in points)
    if bottom == 0 and abs(n.z) > .95:
        return paint('stone','stone',(0,0,0,3,3,2.2))(points,n)
    if bottom > 2.19:
        return paint('deck','deck',(0,0,2.2,3,3,.1))(points,n)
    if abs(n.x) > .65 and 1.92 < bottom < 1.98:
        return paint('tile','tile',(0,0,2.02,3,3,.16))(points,n)
    if bottom > 2.08:
        return paint('stone','stone')(points,n)
    return paint('roof','stone',(0,0,0,3,3,2.2))(points,n)
mesh.loft([[(-x,-1.5,z),(x,-1.5,z),(x,1.5,z),(-x,1.5,z)] for x,z in
    [(1.5,0),(1.5,1.94),(1.43,2.10),(1.5,2.11),(1.5,2.2)]], terrace_paint, flat=True)
for x in (-1.45,1.45):
    mesh.tube([(x,-1.43,2.194),(x,1.43,2.194)],.034,6,paint('tile','tile'))
mesh.lathe((.9,.9,2.2),(0,0,1),[(0,.395),(.055,.4),(.072,.39),(.72,.39),(.74,.4),(.8,.39)],16,paint('tank'),True)
finish('RoofBlock')
begin()
for x in [-2.5,2.5]:
    block(x,2,2,2.2,'wood')
finish('GapBridge')
begin()
for j,h in enumerate([.6,1,1.4]):
    block(2.8*(j-1),.8,.8,h,'carved')
finish('StepPillars')
begin()
for j,h in enumerate([1,2,2.9,3.8]):
    x = j-1.5
    for dx in [-.4,.4]:
        for y in [-.85,.85]:
            mesh.tube([(x+dx,y,0),(x+dx,y,h-.24)],.05,5,paint('cane'))
    if j:
        box(x-.35,0,h-.69,.12,1.6,.14,'cane','wood')
    box(x,0,h-.24,1,2,.24,'wood','wood')
finish('Scaffold')
begin()
for x in [-1.1,1.1]:
    box(x,0,0,.3,.3,.05,'steel')
    mesh.tube([(x,0,.05),(x,0,.88)],.06,10)
mesh.tube([(-1.25,0,.94),(1.25,0,.94)],.06,12,paint('steel','steel'))
finish('RailBar')
begin()
for x in [-1.8,1.8]:
    for y in [-.32,.32]:
        box(x,y,0,.12,.12,.75,'brick')
    box(x,0,.75,.16,.8,.08,'wood')
box(0,0,.83,5,.4,.17,'beam','wood')
finish('BeamPlank')
begin()
for z,h in [(0,.02),(.02,.28),(.3,.02)]:
    box(0,0,z,2.4,1.4,h,'sack','straw',.018)
finish('CrashMat')
begin()
for x in [-.76,0,.76]:
    mesh.lathe((x,0,0),(0,0,1),[(0,.34),(.03,.33),(.92,.33),(.95,.34)],14,paint('sand','sack',(x,0,0,.68,.68,.95)),True)
finish('BarrelRow')
begin()
for j in range(3):
    mesh.lathe((0,0,j*.26),(0,0,1),[(0,.45),(.26,.45),(.26,.233),(0,.233),(0,.45)],16,paint('tyre'))
finish('TyreStack')
begin()
def arch_paint(points,n):
    mid = sum(points,V())/len(points)
    segment = round(atan2(mid.x,mid.z-3.2)*18/pi)
    if abs(n.y) > .5 and mid.z > 3.5 and segment % 7 in (0,1,2,3):
        return paint('garland','garland')(points,n)
    return paint('carved','stone')(points,n)
mesh.lathe((0,0,3.2),(0,1,0),[(-.15,2.5),(.15,2.5),(.15,2.25),(-.15,2.25),(-.15,2.5)],36,arch_paint)
for x in [-1.7,1.7]:
    box(x,0,0,.6,.8,1.65,'pier','stone')
finish('HoopFire')
begin()
for x in [-.67,.4]:
    box(x,0,0,.34,.4,.1,'stone','stone')
    mesh.tube([(x,0,.1),(x,0,.9)],.05,8,paint('cane'))
box(-.32,0,.9,1.36,.14,.6,'wood')
mesh.loft([[(.36,y,.7),(1,y,1.2),(.36,y,1.7)] for y in [-.07,.07]],paint('ochre'))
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
                    return uv('road0',p.x/w+.5,fold(atan2(p.y+1.5,3-p.z)*4/pi))
                return uv('road0',p.x/w+.5,fold((p.y/d+.5)*(4 if d>5 else 2)))
            return [road(p) for p in ps]
        if abs(n.x)>.99:
            start=min(p.y for p in ps)
            length=max(p.y for p in ps)-start
            reverse=round((start+d/2)/length)%2
            return [uv('wall0',abs(reverse-(p.y-start)/length),1-p.z/h) for p in ps]
        return paint('wall','stone',(0,0,0,w,d,h))(ps,n)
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
    if n.z>0:
        return [uv('road0',((p.x+6.5)**2+(p.y+6.5)**2)**.5/6-7/6,fold(atan2(p.y+6.5,p.x+6.5)*20/pi)) for p in ps]
    return paint('wall','stone')(ps,n)
rings = []
for j in range(41):
    a = j*pi/80
    rings.append([(r*cos(a)-6.5,r*sin(a)-6.5,z) for r,z in
                  [(7,0),(13,0),(13,.01+1.39*sin(2*a)**2),(7,.01)]])
mesh.loft(rings,bank)
finish('BankTurn')
save('StuntPark','stunt_park')
