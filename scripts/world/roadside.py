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
    'Airport': 'BusStop WaitSeats LuggageTrolley QueuePost',
    'Beach': 'CoconutStall StrawUmbrella DeckChair FishCrates',
    'Farms': 'Haystack StickFence StoneWell BullockCart',
    'Jungle': 'MossyLog Fern Bracken Banana',
    'Hills': 'StoneWall Milestone ViewBench RuinedPillar',
    'Coast': 'FishRack Milestone CrashBarrier CoconutStall',
}
DETAIL = {
    'Old City': 'PostBox PaanStall VegMat Bicycle CycleRickshaw Scooter BarberCorner ShoeRepair NoticeWall BrickPile',
    'City': 'FootRail Bollard TreeGuard TwinBins HelpBooth CableBox Hydrant',
    'Industry': 'SandHeap PipeStack CementMixer CableBox Hydrant',
    'Port': 'PipeStack Bicycle BrickPile SandHeap',
    'Farms': 'BambooStack FirewoodPile Scarecrow CattleTrough DungCakes MudWall',
    'Jungle': 'TermiteMound ForestSign StoneCairn TreeStump',
    'Hills': 'StoneCairn MudWall TreeStump ForestSign',
    'Beach': 'Bicycle FirewoodPile Scooter',
    'Airport': 'TwinBins Bollard FootRail',
}
# Small companions share the same patch of pavement as the main activity.
GROUPS = {
    'Old City': ['PaanStall Bench Bicycle','BarberCorner Stool PostBox','VegMat Bucket Scooter','MudWall ShoeRepair','FruitStand BushPot'],
    'City': ['BusStop Bench TwinBins','HelpBooth Bicycle','NewsStand Planter','FootRail Scooter','TreeGuard Hydrant CableBox'],
    'Port': ['FishCrates LobsterBasket','MeshFence PipeStack','Bicycle WoodCrate','NoticeWall Bench','BrickPile SandHeap'],
    'Industry': ['BrickPile SandHeap CementMixer','MeshFence PipeStack','GasCage CableBox','TransformerBox Hydrant','Bicycle WoodCrate'],
    'Airport': ['QueuePost LuggageTrolley','WaitSeats TwinBins','FootRail Bicycle','BusStop Bench','Planter RoadSign'],
    'Hills': ['StoneCairn Milestone','RuinedPillar StoneWall','ForestSign TreeStump','MudWall Bicycle'],
    'Jungle': ['ForestSign TreeStump','StoneCairn MossyLog','TermiteMound Banana'],
    'Farms': ['StickFence WoodenPlough','Scarecrow Haystack','BambooStack FirewoodPile','MudWall CattleTrough'],
    'Beach': ['StrawUmbrella DeckChair','Surfboard Bicycle','FishCrates LobsterBasket','CoconutStall Stool'],
    'Coast': ['Bench Milestone','FishRack LobsterBasket','Bicycle MudWall','Bench StoneCairn'],
}
TOWNS = ('City','Old City','Port','Industry','Airport')
RANGES = dict(HighwayLamp=90,StreetLamp=90,PowerPole=90,TrafficLight=90,Billboard=150,
              Grass=35,Fern=35,Bracken=40,DryLeaves=30,WaterPot=40,WoodCrate=45)
RADII = dict(HelpBooth=1.6,CycleRickshaw=1.5,VegMat=1.5,PaanStall=1.3,CementMixer=1.4,
             Hydrant=.4,Bollard=.24,PostBox=.45,TreeStump=.55,StoneCairn=.5,Billboard=3.6,BusStop=2.25,Container=3.4,FoodTruck=3,Forklift=1.9,
             RoadSign=2.5,MeshFence=1.6,CrashBarrier=1.6,MossyLog=1.6,BullockCart=1.9,
             HighwayLamp=.35,StreetLamp=.4,Grass=.32,Fern=.42,Milestone=.35,
             Bracken=.5,Hibiscus=.7,TrafficLight=.5,WaterPot=.4,Bin=.4)

RANGES.update({k:42 for row in GROUPS.values() for group in row for k in group.split() if k not in RANGES})
RADII.update(Bicycle=1,Stool=.43,Bucket=.36,TreeGuard=.65,TwinBins=.65,CableBox=.6,
             BushPot=.45,Planter=.85,FirewoodPile=.8,WoodCrate=.55,Milestone=.35,
             BrickPile=.85,LobsterBasket=.65,TreeStump=.54,FishCrates=.8,QueuePost=.38)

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
    repeated = defaultdict(list)
    repeatable = set('HighwayLamp StreetLamp PowerPole Bollard CrashBarrier FootRail Neem Coconut Palm Banana Hibiscus Grass Fern Bracken'.split())
    def place(region,name,x,z,yaw):
        r = RADII.get(name,1.2)
        # Fort furniture is deliberately grouped; the ordinary roadside spacing
        # would leave its large court almost empty.
        gap = 150 if name=='StoneWell' else 3.2 if region=='Hills' and math.hypot(x-fort[0],z-fort[1])<82 else 25
        if name not in repeatable and any((x-u)**2+(z-v)**2<gap**2 for u,v in repeated[name]): return False
        bin_ = key(x,z)
        if max(abs(x),abs(z))<151: return False
        if any((x-u)**2+(z-v)**2<(r+d+.12)**2 for u,v,d in occupied[bin_]): return False
        if any((x-u)**2+(z-v)**2<(r+d+2.65)**2+4.2 for u,v,d,_ in lanes[bin_]): return False
        for u,v,c,t,w,d in blocks[bin_]:
            a,b = x-u,z-v
            if abs(a*c-b*t)<w+r+.5 and -d-r-.5<a*t+b*c<d+r+.85: return False
        j,i = cell(x,z)
        y = float(height(x,z))
        if y<=water[j,i]+.08: return False
        if name in ('FoodTruck','BusStop','Container','Forklift','Billboard','HandCart','NewsStand'):
            if max(abs(height(x+a*r,z+b*r)-y) for a,b in ((1,0),(-1,0),(0,1),(0,-1)))>.28: return False
        if name not in sorts: sorts.append(name)
        things.append((sorts.index(name),x,y,z,yaw,1.))
        index(occupied,x,z,r+4,(x,z,r))
        if name not in repeatable: repeated[name].append((x,z))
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
                if not junction and (i+side)%(3 if town else 5)==0:
                    groups = GROUPS[region]
                    group = groups[(i//(3 if town else 5)+side+len(name))%len(groups)]
                    for j,item in enumerate(group.split()):
                        along = (0,2.9,-2.9)[j]
                        r = RADII.get(item,1.2)
                        for offset in (3.05+r,6.5+r,9+r):
                            if put(item,offset,along): break
                if phase in (0,8) and region=='Hills': put('Milestone',3.8)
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
    # Small, irregular sightseeing stops: gate refreshments, inner ruins and
    # the lookout. The existing prop scatter shares each mesh and material.
    clusters = [
        ((-47, -30), [('PaanStall',0,0),('HandCart',5,3),('TeaBasket',3,-2),('ViewBench',-5,4)]),
        ((-28, 7), [('ViewBench',0,0),('RuinedPillar',-5,-4),('StoneCairn',3,5)]),
        ((8, -28), [('ViewBench',0,0),('StoneWall',-4,3),('RuinedPillar',-5,-4)]),
        ((31, 14), [('ViewBench',0,0),('HandCart',-6,4),('TeaBasket',-3,5)]),
        ((29, -14), [('ViewBench',-3,5),('StoneWall',4,3),('StoneCairn',-5,-3)])]
    for (u,v), group in clusters:
        for j,(item,dx,dz) in enumerate(group):
            place('Hills',item,fort[0]+u+dx,fort[1]+v+dz,(j*1.37+u*.03)%math.tau)
    # Shade the court and edge the paths between the ruined walls.
    for u,v in [(-19,6),(-23,-9),(-6,23),(16,-8),(1,-30),(33,8),(-24,31),(20,24)]:
        for j,item in enumerate(('Neem','StoneCairn','RuinedPillar','Hibiscus')):
            place('Hills',item,fort[0]+u+(-3,0,2,4)[j],fort[1]+v+j%2,0)
    for i in range(48):
        a = i*math.tau/48
        r = 39 if i%2 else 61
        place('Hills',('RuinedPillar','Hibiscus','StoneWall','Fern')[i%4],
              fort[0]+math.sin(a)*r,fort[1]+math.cos(a)*r,a+math.pi)
    print('Roadside',sum(stats.values()),stats)


def markings(roads, nodes, arrivals, things, sorts):
    """Put cutouts on the exported deck. Local -Z points along the lane."""
    pitched = {}
    used = defaultdict(list)
    counts = Counter()
    for road in roads:
        if not road['edges']: continue
        p,y = road['p'],road['y']
        half = road['wide']/2
        edges = road['edges']
        delta = np.diff(p,axis=0)
        lengths = np.linalg.norm(delta,axis=1)
        tangent = delta/lengths[:,None]
        slopes = np.diff(y)/lengths
        closed = set(road['cuts']) | {i+min(0,s) for i,s in road['marks']}
        painted = set()
        def lay(name,i,side,distance,kerb=False):
            if not kerb and i in painted: return
            if not 2<=i<len(p)-3 or i in road['cuts'] or (not kerb and i in closed): return
            if road['block'][i-1:i+3].any() or road['bridge'][i-1:i+3].any(): return
            if kerb and not all(v&32 for v in edges[i:i+2]): return
            if name=='TyreMarks' and (i-1 in closed or i+1 in closed): return
            # Limit the vertical error on the outer edge of the ribbon.
            bend = np.linalg.norm(tangent[i-1:i+2]-tangent[i],axis=1).max()
            if abs(slopes[i])*bend*(distance+2)>.005: return
            if name=='TyreMarks' and np.ptp(slopes[i-1:i+2])>.003: return
            dx,dz = tangent[i]
            x,z = (p[i]+p[i+1])/2+side*distance*np.array([-dz,dx])
            if any(math.hypot(x-u,z-v)<25 for u,v in used[name]): return
            if any(math.hypot(x-u,z-v)<5 for u,v in arrivals): return
            if name not in sorts: sorts.append(name)
            item = (sorts.index(name),x,(y[i]+y[i+1])/2+.02+(.12 if name=='DrainGrate' else 0),
                    z,math.atan2(side*dx,side*dz),1.)
            if not kerb: painted.add(i)
            things.append(item)
            pitched[item] = round(math.atan(-side*slopes[i]),6)
            used[name].append((x,z))
            counts[name]+=1
        for node in nodes:
            for name,i,side in node['arms']:
                if road['name']!=name or not node['town'] or len(node['arms'])<2: continue
                j = i+min(0,side)
                lay('TactilePath',j,side,half+1.2,True)
                lay('DrainGrate',j+2*side,side,half+.9,True)
                if node['radius']>=12: continue
                turn = not any(n==name and s!=side for n,_,s in node['arms'])
                if half>=3.5:
                    lay('ArrowTurn' if turn else 'ArrowAhead',j+3*side,side,half*.5)
                if half>=3.5: lay('TyreMarks',j+6*side,side,half*.5)
        for i in range(5,len(p)-3,9):
            region = district(road['name'],*pixels(*p[i]))
            side = 1 if i%2 else -1
            if region in ('Port','Beach') and i%2:
                lay('SandDrift',i,side,half-1.6)
            elif region=='Industry' and i%2:
                lay('OilStain',i,side,half*.54)
            elif i%4<2:
                lay('RoadPatch',i,side,half*.55)
            elif half>=4:
                lay('CrackLong',i,side,half-2.2)
    print('Road marks',counts)
    return pitched
