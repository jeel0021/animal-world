"""Street furniture in metres. The road samples also carry the kerb and bank materials."""
from collections import Counter, defaultdict
import math
import numpy as np
from layout import pixels

STALLS = {
    'Old City': 'FruitStand HandCart CoconutStall WaterPot HandPump',
    'City': 'BusStop NewsStand Billboard FoodTruck Planter',
    'Port': 'PalletStack MeshFence FishCrates Drum Container',
    'Industry': 'TransformerBox Drum FuelPump GasCage MeshFence',
    'Airport': 'BusStop WaitSeats LuggageTrolley RoadSign',
    'Beach': 'CoconutStall StrawUmbrella DeckChair FishCrates',
    'Farms': 'Haystack StickFence StoneWell BullockCart',
    'Jungle': 'MossyLog Fern Bracken Banana',
    'Hills': 'StoneWall Milestone ViewBench RuinedPillar',
    'Coast': 'RoadSign Milestone CrashBarrier CoconutStall',
}
DETAIL = {
    'Old City': 'PostBox PaanStall VegMat Bicycle CycleRickshaw Scooter BarberCorner ShoeRepair NoticeWall BrickPile',
    'City': 'FootRail Bollard TreeGuard TwinBins CashBooth CableBox Hydrant',
    'Industry': 'SandHeap PipeStack CementMixer CableBox Hydrant',
    'Port': 'PipeStack Bicycle BrickPile SandHeap',
    'Farms': 'BambooStack FirewoodPile Scarecrow CattleTrough DungCakes MudWall',
    'Jungle': 'TermiteMound ForestSign StoneCairn TreeStump',
    'Hills': 'StoneCairn MudWall TreeStump ForestSign',
    'Beach': 'Bicycle FirewoodPile Scooter',
    'Airport': 'TwinBins Bollard FootRail',
}
TOWNS = ('City','Old City','Port','Industry','Airport')
RANGES = dict(HighwayLamp=90,StreetLamp=90,PowerPole=90,TrafficLight=90,Billboard=150,
              Grass=35,Fern=35,Bracken=40,DryLeaves=30,WaterPot=40,WoodCrate=45)
RADII = dict(CashBooth=1.6,CycleRickshaw=1.5,VegMat=1.5,PaanStall=1.3,CementMixer=1.4,
             Hydrant=.4,Bollard=.24,PostBox=.45,TreeStump=.55,StoneCairn=.5,Billboard=3.6,BusStop=2.25,Container=3.4,FoodTruck=3,Forklift=1.9,
             RoadSign=2.5,MeshFence=1.6,CrashBarrier=1.6,MossyLog=1.6,BullockCart=1.9,
             HighwayLamp=.35,StreetLamp=.4,Grass=.32,Fern=.42,Milestone=.35,
             Bracken=.5,Hibiscus=.7,TrafficLight=.5,WaterPot=.4,Bin=.4)

def district(name,x,z):
    if name.startswith('city_') or (610<x<850 and 505<z<846): return 'City'
    if name.startswith('old_city') or math.hypot(x-487,z-683)<149: return 'Old City'
    if name=='port_road' or (x<178 and 440<z<725): return 'Port'
    if name.startswith('industry') or (x>650 and 840<z<1060): return 'Industry'
    if name=='terminal_access' or (445<x<520 and 884<z<961): return 'Airport'
    if x>910 or z>1225: return 'Beach'
    if z<280 or name=='fort_road': return 'Hills'
    if z<516 and x<500: return 'Jungle'
    if z<820 and x<370: return 'Farms'
    return 'Coast'

def dress(roads, rounds, arrivals, houses, kinds, sizes, front, things, sorts,
          height, gx, gz, surface, water, fort):
    rng = np.random.default_rng(205)
    stats = Counter()
    # Spatial bins include every neighbouring query point in the object radius.
    blocks, lanes, occupied = defaultdict(list),defaultdict(list),defaultdict(list)
    def key(x,z): return math.floor(x/12),math.floor(z/12)
    def index(grid,x,z,r,value):
        i,j = key(x-r,z-r)
        a,b = key(x+r,z+r)
        for u in range(i,a+1):
            for v in range(j,b+1): grid[u,v].append(value)
    for k,x,_,z,yaw in houses:
        name = kinds[k]
        w,d,_ = sizes[name]
        c,t = math.cos(yaw),math.sin(yaw)
        offset = front.get(name,0)-d/2
        if name=='cricket_ground': offset = 0
        x,z = x+t*offset,z+c*offset
        index(blocks,x,z,math.hypot(w,d)/2+7,(x,z,c,t,w/2,d/2))
    for q in roads:
        for x,z in q['p']:
            index(lanes,x,z,q['wide']/2+15,(x,z,q['wide']/2,q['name']))
    for x,z,r in rounds: index(lanes,x,z,r+15,(x,z,r,'round'))
    for x,z in arrivals: index(occupied,x,z,10,(x,z,5))
    for k,x,_,z,_,scale in things:
        radius = (1.1 if k<8 else 4 if 9<=k<=11 else .5)*scale
        index(occupied,x,z,radius+4,(x,z,radius))
    def cell(x,z):
        return round((z-gz[0,0])/5),round((x-gx[0,0])/5)
    def place(region,name,x,z,yaw):
        r = RADII.get(name,1.2)
        bin_ = key(x,z)
        if max(abs(x),abs(z))<151: return False
        if any((x-u)**2+(z-v)**2<(r+d+.12)**2 for u,v,d in occupied[bin_]): return False
        if any((x-u)**2+(z-v)**2<(r+d+2.65)**2+4.2 for u,v,d,_ in lanes[bin_]): return False
        for u,v,c,t,w,d in blocks[bin_]:
            a,b = x-u,z-v
            if abs(a*c-b*t)<w+r+.5 and -d-r-.5<a*t+b*c<d+r+1.6: return False
        j,i = cell(x,z)
        y = float(height(x,z))
        if y<=water[j,i]+.08: return False
        if name in ('FoodTruck','BusStop','Container','Forklift','Billboard','HandCart','NewsStand'):
            if max(abs(height(x+a*r,z+b*r)-y) for a,b in ((1,0),(-1,0),(0,1),(0,-1)))>.28: return False
        if name not in sorts: sorts.append(name)
        # Model origins are centred on the arm. Keep the actual post at
        # the tested ground point and aim the projecting arm over the walk.
        offset = 1.165 if name=='HighwayLamp' else .79 if name=='StreetLamp' else 0
        px,pz = x+math.sin(yaw)*offset,z+math.cos(yaw)*offset
        if name=='HighwayLamp': yaw -= math.pi/2
        things.append((sorts.index(name),px,y,pz,yaw,1.))
        index(occupied,x,z,r+4,(x,z,r))
        stats[region]+=1
        return True

    for q in roads:
        p,name,half = q['p'],q['name'],q['wide']/2
        q['edges'] = []
        if name.startswith(('runway','taxiway')): continue
        tangent = np.gradient(p,axis=0)
        tangent /= np.linalg.norm(tangent,axis=1)[:,None]
        for i,((x,z),(dx,dz)) in enumerate(zip(p,tangent)):
            region = district(name,*pixels(x,z))
            town = region in TOWNS
            junction = any(other!=name and (x-a)**2+(z-b)**2<(r+half+6)**2
                           for a,b,r,other in lanes[key(x,z)])
            code = 32 if town and not junction and not q['bridge'][i] else 0
            for side in (-1,1):
                nx,nz = -dz*side,dx*side
                j,k = cell(x+nx*(half+10),z+nz*(half+10))
                mat = int(surface[j,k])
                code |= mat << (6 if side==1 else 0)
                if q['bridge'][i] or q['block'][i]: continue
                yaw = math.atan2(-nx,-nz)
                def put(item,offset,along=0):
                    return place(region,item,x+nx*(half+offset)+dx*along,
                                 z+nz*(half+offset)+dz*along,yaw)
                phase = (i+(0 if side==1 else 5))%16
                if phase in (0,8):
                    if junction and town: put('TrafficLight',4)
                    elif town or name=='ring': put('StreetLamp' if region=='Old City' else 'HighwayLamp',4.1)
                    elif region=='Hills': put('Milestone',3.8)
                if phase in (1,9) and region in DETAIL and not junction:
                    choices = DETAIL[region].split()
                    item = choices[(i//8 + side + len(name))%len(choices)]
                    if not put(item,4.9): put(item,8.6,1.5)
                if phase==4:
                    choices = STALLS[region].split()
                    item = choices[(i//16+side)%len(choices)]
                    if put(item,7) or put(item,9.7,2):
                        put('Bench' if town else 'Fern',5,4.8)
                        put('Bin' if region=='City' else 'WaterPot' if region=='Old City' else 'Grass',5,-4.8)
                if phase in (2,10) and not junction:
                    put('Coconut' if region=='Beach' else 'Neem',6)
                if region=='Hills' and height(x+nx*14,z+nz*14)<q['y'][i]-3:
                    put('CrashBarrier',4.6)
                # Low planting fills gaps between entrances, without obscuring junctions.
                if i%2==0 or junction:
                    for dist in (4.25,6.8,9.5,11.3):
                        if put('Grass' if i%4 else 'Fern',dist): break
                if phase==13 and not junction:
                    back = {'Old City':'HandCart','Port':'FishCrates','Industry':'MeshFence',
                            'Hills':'StoneWall','Farms':'StickFence','Beach':'DeckChair',
                            'City':'Planter','Airport':'WaitSeats','Jungle':'MossyLog'}
                    put(back.get(region,'Hibiscus'),17)
                if i%3==0:
                    dist = rng.uniform(12,24)
                    if put(rng.choice(['Hibiscus','Grass','Fern','Bracken']),dist):
                        j,k = cell(x+nx*(half+dist),z+nz*(half+dist))
                        if surface[j,k] in (9,10): surface[j,k]=0
            q['edges'].append(code)
    for item,region,x,z in [('Forklift','Port',-710,-380),('MooringPost','Port',-740,-260),
                            ('Telescope','Hills',fort[0]+27,fort[1]-13)]:
        for u in range(25):
            if place(region,item,x+u%5*3,z+u//5*3,0): break
    for i in range(48):
        a = i*math.tau/48
        r = 39 if i%2 else 61
        place('Hills',('RuinedPillar','Hibiscus','StoneWall','Fern')[i%4],
              fort[0]+math.sin(a)*r,fort[1]+math.cos(a)*r,a+math.pi)
    print('Roadside',sum(stats.values()),stats)
