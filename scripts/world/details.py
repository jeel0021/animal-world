"""Facade anchors in local metres and terrain-supported field and shore details."""
from collections import Counter, defaultdict
import math
import numpy as np
from layout import pixels
from roadside import district

# (fixture, lateral offset, mount height, face depth). The shop canopy
# has a fascia 89.5 cm in front of the shutter. The tiled porch has a
# separate beam. Use the masonry strips beside the recessed windows.
FACADES = {
    'city_shops': [
        ('GlassCanopy',0,2.8,-.068), ('ShopSignLong',4,3.2,-.068),
        ('IntercomPanel',-1.91,1.4,.068), ('WallSpot',2.02,3,.068),
        ('SecurityCam',-5.97,3.2,.068)],
    'office': [
        ('GlassCanopy',0,2.8,0), ('SecurityCam',10.42,3.2,0),
        ('IntercomPanel',2.2,1.4,0), ('WallSpot',-10.45,3,0)],
    'mall': [('SecurityCam',-4.6,3.2,.57), ('IntercomPanel',3.7,1.4,.57)],
    'warehouse': [
        ('RollShutter',4.4,0,-.303), ('FireHose',-.55,1,0),
        ('PipeRun',-8.45,0,0), ('LoadingLight',.08,3,-.03),
        ('VentGrille',8.25,2.4,-.121)],
    'factory': [
        ('RollShutter',3,0,-.453), ('LoadingLight',5.87,3,-.06),
        ('PipeRun',-11.21,0,-.06), ('VentGrille',-5.04,2.4,-.181)],

    'shop_house': [
        ('WallLamp',-2.38,2.8,.097), ('ShopAwning',-.48,2.6,.895),
        ('DrainPipe',-2.38,0,.097),
        ('FlowerBasket',2.35,2.2,.097), ('HangingSign',2.31,3,.15)],
    'tile_house_a': [
        ('WireBundle',-2.53,3,0), ('WallLamp',.85,2.8,0),
        ('WallTap',2.43,0,.068), ('AirUnit',0,3.2,.06),
        ('DrainPipe',-2.59,0,0), ('FlowerBasket',-2.55,2.2,0)],
    'tile_house_low': [
        ('ToranFlags',0,3.4,1.763), ('WallLamp',-.84,2.8,0),
        ('BalconyWash',0,3.4,1.763), ('FlowerBasket',.84,2.2,0)]
}
CROPS = ('RiceTuft','SunflowerClump','SugarCane')
FIELD = dict(SugarCane=(1.8,1.5),RiceTuft=(.6,.36),SunflowerClump=(1,.75),
    LantanaBush=(1.1,.92),LotusPads=(1.1,.93),RootTangle=(1.5,1.22),
    PebblePatch=(1,.74),PathStones=(1.5,.53),FallenMangoes=(.58,.44),
    VegBed=(1.5,1),FieldGate=(2,.19),FishTrap=(.94,.55))
COAST = dict(RopeCoil=(.9,.9),AnchorOld=(.87,.72),NetFloats=(1,.92),
    IceBox=(.8,.57),LifeRing=(.88,.53),BeachShower=(.86,.98),
    ShellCart=(1.65,1.79),Driftwood=(1.5,.56),SeaRailing=(2,.292),BaggageCone=(.83,.39))
PLANTS = {*CROPS,'LantanaBush','LotusPads','RootTangle','VegBed'}

def decorate(roads,things,sorts,houses,kinds,sizes,height,grid,field,marsh,pools,water,road_gap,ranges):
    gx,gz = grid
    counts = Counter()
    slopes = {}
    occupied = defaultdict(list)
    used = defaultdict(list)
    rng = np.random.default_rng(421)
    def bin_at(x,z): return math.floor(x/5),math.floor(z/5)
    def cell(x,z): return round((z-gz[0,0])/5),round((x-gx[0,0])/5)
    def reserve(x,z,r):
        i,j = bin_at(x,z)
        n = math.ceil((r+1.5)/5)
        for a in range(i-n,i+n+1):
            for b in range(j-n,j+n+1): occupied[a,b].append((x,z,r))
    def emit(name,x,y,z,yaw,reach):
        if name not in sorts: sorts.append(name)
        ranges[name]=reach
        counts[name]+=1
        item=(sorts.index(name),x,y,z,yaw,1.)
        things.append(item)
        return item
    for k,x,y,z,yaw,size in things:
        reserve(x,z,(1 if k<8 else .5 if k<19 else 1.45)*size)
    last = {}
    for k,x,y,z,yaw in houses:
        kind = kinds[k]
        w,d,_ = sizes[kind]
        c,t = math.cos(yaw),math.sin(yaw)
        reserve(x-t*d/2,z-c*d/2,math.hypot(w,d)/2+1)
        reserve(x+2*t,z+2*c,2)
        if kind not in FACADES: continue
        choices = FACADES[kind]
        start = last.get(kind,0)
        for j in range(len(choices)):
            name,u,h,v = choices[(start+j)%len(choices)]
            a,b = x+c*u+t*v,z-t*u+c*v
            if any(math.hypot(a-i,b-l)<25 for i,l in used[name]): continue
            if road_gap[cell(a,b)]<4: continue
            base = y+h if h else float(height(a,b))
            if not h and abs(base-y)>.04: continue
            emit(name,a,base,b,yaw,27)
            last[kind]=(start+j+1)%len(choices)
            used[name].append((a,b))
            break

    def place(name,x,z,yaw=0):
        w,d = (FIELD if name in FIELD else COAST)[name]
        r = math.hypot(w,d)/2
        j,i = cell(x,z)
        if road_gap[j,i]<6.5+r or max(abs(x),abs(z))<155: return False
        if any((a-x)**2+(b-z)**2<(r+q+.05)**2 for a,b,q in occupied[bin_at(x,z)]): return False
        if name not in PLANTS and any((a-x)**2+(b-z)**2<625 for a,b in used[name]): return False
        c,t = math.cos(yaw),math.sin(yaw)
        u,v = np.array([-1,1,-1,1,0])*w/2,np.array([-1,-1,1,1,0])*d/2
        h = height(x+u*c+v*t,z-u*t+v*c)
        level = water[j,i]
        if name=='LotusPads':
            if h.max()>level-.06: return False
            h[:] = level
        elif name=='FishTrap':
            if not level-.65<h.min()<level+.08: return False
        elif h.min()<level+.1: return False
        dx,dz = h@u/(w*w),h@v/(d*d)
        y = h.mean()
        if max(abs(h-y-u*dx-v*dz))>.003 or math.hypot(dx,dz)>.13: return False
        item=emit(name,x,y,z,yaw,38 if name in FIELD else 48)
        if name!='LotusPads':
            slopes[item]=[round(float(dx),5),round(float(dz),5)]
        reserve(x,z,r)
        used[name].append((x,z))
        return True

    # Each crop follows its own furrows. Keep a headland for the carts.
    for j,i in rng.permutation(np.argwhere(field & (road_gap>16) & (road_gap<55))):
        name = CROPS[(i//9+j//7)%3]
        if counts[name]>=240: continue
        x,z = gx[j,i],gz[j,i]
        if any(math.hypot(x-a,z-b)<26 for a,b in used['plots']): continue
        before = counts[name]
        step = {'RiceTuft':.8,'SugarCane':2.45,'SunflowerClump':1.35}[name]
        for a in range(-3,4):
            for b in range(-2,3):
                u,v=x+a*step,z+b*step
                if field[cell(u,v)]: place(name,u,v)
        if counts[name]>before: used['plots'].append((x,z))
    for k,x,y,z,yaw in houses:
        if kinds[k] not in ('village_house','farm_barn','village_hut'): continue
        for side,name in enumerate(('VegBed','FieldGate','FallenMangoes')):
            u,v = (-6,6,4)[side],(3,5,4)[side]
            place(name,x+math.cos(yaw)*u+math.sin(yaw)*v,z-math.sin(yaw)*u+math.cos(yaw)*v,yaw)
    banks = rng.permutation(np.argwhere(marsh & (road_gap>9)))
    for j,i in banks:
        x,z = gx[j,i],gz[j,i]
        if not water[j,i]-.75<height(x,z)<water[j,i]+.1: continue
        if counts['FishTrap']<35: place('FishTrap',x,z)
        if counts['FishTrap']>=35: break
    # Small mats gather where the channels open into quiet pools.
    # Leave deep runs and the mouths of the side channels open.
    for cells,limit in ((banks[pools[tuple(banks.T)]],200),(banks,264)):
        for j,i in cells:
            if counts['LotusPads']>=limit: break
            x,z = gx[j,i],gz[j,i]
            if not water[j,i]-1.15<height(x,z)<water[j,i]-.08: continue
            if not place('LotusPads',x,z): continue
            for a,b in ((1.6,.2),(-.6,1.6),(1.2,1.9),(-1.7,-.3),(-2.7,1.0),(.7,3.4)):
                if counts['LotusPads']<limit: place('LotusPads',x+a,z+b,a)
    kits = {'Beach':'BeachShower Driftwood ShellCart LifeRing','Port':'AnchorOld RopeCoil NetFloats IceBox',
            'Airport':'BaggageCone','Hills':'PathStones PebblePatch','Jungle':'RootTangle LantanaBush PathStones','Farms':'PebblePatch PathStones'}
    for road in roads:
        if not road['edges']: continue
        p = road['p']
        tangent = np.gradient(p,axis=0)
        tangent /= np.linalg.norm(tangent,axis=1)[:,None]
        for i,(x,z) in enumerate(p):
            zone = district(road['name'],*pixels(x,z))
            if zone not in kits or road['bridge'][i] or i in road['cuts']: continue
            kit=kits[zone].split()
            name=kit[i%len(kit)]
            dx,dz = tangent[i]
            for side in (-1,1):
                off = (road['wide']/2+rng.uniform(7,12))*side
                if place(name,x-dz*off,z+dx*off,math.atan2(side*dz,-side*dx)): break
    print('Details',counts)
    return slopes

def walks(roads,things,sorts,slopes,ranges):
    """Sample the same cross sections used by the road mesh."""
    paths = []
    sorts.append('SeaRailing')
    ranges['SeaRailing']=90
    for road in roads:
        if not road['edges']: continue
        p = road['p']
        t = np.gradient(p,axis=0)
        normal = t[:,::-1]*[-1,1]/np.linalg.norm(t,axis=1)[:,None]
        raised = np.array(road['edges'])&32!=0
        usable = raised & ~road['bridge'] & ~road['block']
        usable[road['cuts']] = False
        for i,side in road['marks']:
            usable[i] = usable[i+side] = False
        for side in (-1,1):
            points = p+normal*side*(road['wide']/2+1.2)
            walk = usable.copy()
            if road['name']=='ring':
                for i,bank,*_ in road['markets']+road['trucks']:
                    if bank==side: walk[i-5:i+6]=False
                walk[road['toll']-8:road['toll']+9]=False
            for run in np.split(np.arange(len(p)),np.flatnonzero(np.diff(walk))+1):
                if not walk[run[0]] or len(run)<3: continue
                ids=run[::2]
                paths.append(np.column_stack((points[ids,0],road['y'][ids]+.14,points[ids,1])).round(3).ravel().tolist())
        if road['name']!='ring': continue
        # Keep openings at crossings, bridge heads and promenade steps.
        coast = p-normal*(road['wide']/2+2.03)
        px,pz = pixels(*p.T)
        valid = (px>780)&(pz>520)&(pz<800)&raised
        valid[road['cuts']]=False
        for i,side in road['marks']: valid[i-1:i+2]=False
        for i,bank,_ in road['markets']:
            if bank==-1: valid[i-6:i+7]=False
        road['steps'] = []
        for z in (-280,40,145):
            i = np.argmin(np.where(valid,abs(p[:,1]-z),np.inf))
            road['steps'].extend([int(i)-1,int(i)])
            valid[i]=False
        for run in np.split(np.arange(len(p)),np.flatnonzero(np.diff(valid))+1):
            if not valid[run[0]] or len(run)<2: continue
            xyz = np.column_stack((coast[run,0],road['y'][run]+.14,coast[run,1]))
            dist = np.r_[0,np.linalg.norm(np.diff(xyz,axis=0),axis=1).cumsum()]
            q = np.stack([np.interp(np.arange(0,dist[-1],1.995),dist,col) for col in xyz.T],1)
            for a,b in zip(q,q[1:]):
                dx,dy,dz=b-a
                item=(sorts.index('SeaRailing'),*((a+b)/2),math.atan2(-dz,dx),1.)
                slopes[item]=[round(float(dy/math.hypot(dx,dz)),6),0]
                things.append(item)
    for x in (32.9,47.1):
        paths.append([v for z in range(32,149,8) for v in (x,.12,z)])
    print('Footpaths',len(paths),'railings',sum(t[0]==sorts.index('SeaRailing') for t in things))
    return paths
