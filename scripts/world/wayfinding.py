"""Approach controls, measured lamp intervals and boards on the road graph."""
from collections import defaultdict, Counter
from heapq import heappush, heappop
import math
import numpy as np
from layout import pixels
from roadside import district,TOWNS,RADII

TRUNK = {'ring','north_south','west_east','beach_bridge','south_bridge'}
LAMPS = {'HighwayLamp','StreetLamp','VillageLamp'}


class Road:
    def __init__(self,q):
        self.name = q['name']
        line = np.array(q['line']).reshape(-1,5)
        self.p,self.y = line[:,[0,2]],line[:,1]
        self.half = q['wide']/2
        self.t = np.gradient(self.p,axis=0)
        self.t /= np.linalg.norm(self.t,axis=1)[:,None]
        self.n = self.t[:,::-1]*[-1,1]
        self.s = np.r_[0,np.linalg.norm(np.diff(self.p,axis=0),axis=1).cumsum()]
        self.bridge = set(q['bridge'])
        self.excluded = set(q['cuts']+q['skip'])
        self.edges = q['edges']
        self.zone = [district(self.name,*pixels(*p)) for p in self.p]
        self.limit = np.array([40 if self.name=='ring' else 30 if z in TOWNS else 55 for z in self.zone])
        self.anchors = set()
        self.bends = []
        # One warning per curve, at the strongest change of direction.
        change = np.zeros(len(line))
        change[4:-4] = (self.t[:-8]*self.n[8:]).sum(1)
        for i in np.argsort(-abs(change)):
            if abs(change[i])<.38: break
            if i in self.excluded or any(abs(i-j)<12 for j,_ in self.bends): continue
            self.bends.append((int(i),change[i]>0))
            self.anchors.add(int(i))
        for i in self.bridge:
            if i-1 not in self.bridge or i+1 not in self.bridge: self.anchors.add(i)

    def runs(self):
        free = np.array([i not in self.excluded for i in range(len(self.p))])
        for q in np.split(np.arange(len(free)),np.flatnonzero(np.diff(free))+1):
            if free[q[0]] and len(q)>1: yield q


def network(data):
    return {q['name']:Road(q) for q in data['roads'] if q['edges']}


def distances(roads,data):
    """Shortest drivable metres from every arrival, via shared junction centres."""
    graph = defaultdict(list)
    def link(a,b,d):
        graph[a].append((b,d))
        graph[b].append((a,d))
    for name,r in roads.items():
        for i,d in enumerate(np.diff(r.s)):
            link((name,i),(name,i+1),d)
    for j,node in enumerate(data['junctions']):
        for name,i,_ in node['arms']:
            link((name,i),('',j),math.dist(roads[name].p[i],node['pos']))
    tables = {}
    for place,_,_,_,x,z in data['places']:
        gaps = {name:np.linalg.norm(r.p-[x,z],axis=1) for name,r in roads.items()}
        name = min(gaps,key=lambda k:gaps[k].min())
        i = int(gaps[name].argmin())
        if gaps[name][i]>6: continue  # runway has no public road
        heap = [(0.,(name,i))]
        cost = tables.setdefault(place,{})
        while heap:
            d,k = heappop(heap)
            if cost.get(k,math.inf)<=d: continue
            cost[k]=d
            for other,length in graph[k]:
                if cost.get(other,math.inf)>d+length: heappush(heap,(d+length,other))
    return tables


def traffic_control(node,r):
    if node['radius']>=12: return 'GiveWay'
    if r.half<4: return 'StopSign'
    return 'SignalArm' if r.half>=6 or r.name.startswith('city_') else 'TrafficLight'


def fixtures(data,things,ground,houses):
    from markets import FRONTS
    footprints = []
    for k,x,_,z,yaw in houses:
        name = data['kinds'][int(k)]
        w,d,_ = data['sizes'][name]
        c,t = math.cos(yaw),math.sin(yaw)
        u = dict(cricket_ground=87,round_dome=11,red_temple=12.765).get(name,FRONTS.get(name,0))-d/2
        footprints.append([x+t*u,z+c*u,c,t,w/2,d/2])
    roads = network(data)
    ring = roads['ring']
    stops = next(r['markets'] for r in data['roads'] if r['name']=='ring')
    for i,side,_ in stops:
        centre = ring.p[i]+side*ring.n[i]*(ring.half+3.2)
        footprints.append([*centre,ring.t[i,0],-ring.t[i,1],20,3.7])
    highway = next(r for r in data['roads'] if r['name']=='ring')
    for i,side in highway['trucks']:
        centre = ring.p[i]+side*ring.n[i]*16
        footprints.append([*centre,ring.t[i,0],-ring.t[i,1],12,9])
    i = highway['toll']
    footprints.append([*ring.p[i],ring.t[i,0],-ring.t[i,1],10,11])
    centres = np.array(footprints)
    def vacant(p,r):
        dx,dz = (p-centres[:,:2]).T
        c,t,w,d = centres[:,2:].T
        return not np.any((abs(dx*c-dz*t)<w+r)&(abs(dx*t+dz*c)<d+r+1.2))
    tables = distances(roads,data)
    boards = []
    sorts = data['sorts']
    objects = defaultdict(list)
    def cell(x,z): return int(x//10),int(z//10)
    def reserve(p,r):
        i,j = cell(*p)
        for a in range(i-1,i+2):
            for b in range(j-1,j+2): objects[a,b].append((*p,r))
    def free(p,r):
        x,z = p
        return max(abs(x),abs(z))>150 and all((x-a)**2+(z-b)**2>(d+r)**2 for a,b,d in objects[cell(x,z)]) and vacant(p,r)
    for *_,x,z in data['places']: reserve((x,z),4.1)
    for k,x,_,z,_,size in things:
        name = sorts[int(k)]
        reserve((x,z),(1 if k<8 else 3 if 8<=k<=11 else RADII.get(name,.45))*size)
        if name=='BusStop':
            road = min(roads.values(),key=lambda r:np.linalg.norm(r.p-[x,z],axis=1).min())
            road.anchors.add(int(np.linalg.norm(road.p-[x,z],axis=1).argmin()))
    def base(r,i,side,offset,along=0):
        p = r.p[i]+r.n[i]*side*(r.half+offset)+r.t[i]*along
        if i in r.bridge: return p,r.y[i]+.97
        if offset<2.25 and r.edges[i]&32: return p,r.y[i]+.14
        return p,ground(*p)
    def emit(kind,p,y,yaw):
        if kind not in sorts: sorts.append(kind)
        things.append((sorts.index(kind),*map(float,(p[0],y,p[1],yaw,1))))
    def sign(kind,r,i,side,rows=(),control=False):
        if not 0<=i<len(r.p) or (i in r.excluded and not control): return False
        if i in r.bridge and kind in ('DistanceBoard','PlaceBoard'): return False
        if max(abs(r.p[i]))<151 and kind not in ("GiveWay","Roundabout"): return
        extra = []
        if kind=='HighwayGantry':
            p = r.p[i]
            for span in np.arange(max(16,2*r.half+6.0),24.1,.5):
                posts = [p+q*r.n[i]*span/2 for q in (-1,1)]
                if not all(free(post,.72) for post in posts): continue
                levels = [ground(*post) for post in posts]
                if abs(levels[0]-levels[1])>.15 or abs(min(levels)-r.y[i])>.55: continue
                y = min(levels)
                for post in posts: reserve(post,.72)
                if span>16: extra=[float(span)]
                break
            else: return False
        else:
            radius = {'PlaceBoard':1.55,'SpeedBoard':1.55,'DistanceBoard':2.15,'SignalArm':.5}.get(kind,.42)
            options = [(.2,0)] if i in r.bridge else [(d,u) for u in (0,.75,1.6,2.5,-.8) for d in (3.15,3.85,4.8,6.2)]
            for d,u in options:
                p,y = base(r,i,side,d,side*u)
                if d<radius+2.35 and i not in r.bridge: continue
                if free(p,radius) and abs(y-r.y[i])<1.8: break
            else:
                if not control: return
                p,y = base(r,i,side,3.1)
            reserve(p,radius)
        yaw = math.atan2(*(r.t[i]*side))
        # SignalArm will replace the ordinary light at the same foot
        # when the shared highway set is available.
        if kind in ('SignalArm','TrafficLight'):
            emit('TrafficLight',p,y,yaw)
            if kind=='TrafficLight': return
        boards.append([kind,round(float(p[0]),2),round(float(y),3),round(float(p[1]),2),round(yaw,4),list(rows),*extra])
        return True
    def lamp(r,i,side):
        choices = [(side,.2,0)] if i in r.bridge else [
            (s,d,u) for s in (side,-side)
            for u in (0,.6,-.6,1.1,-1.1,2.0,-2.0,3.2,-3.2)
            for d in (3.2,4.15,5.3,6.7)]
        for s,d,u in choices:
            p,y = base(r,i,s,d,u)
            if free(p,.32) and abs(y-r.y[i])<2: break
        else: return False
        reserve(p,.32)
        face = -s*r.n[i]
        yaw = math.atan2(*face)
        old = r.zone[i]=='Old City'
        emit('StreetLamp' if old else 'HighwayLamp',p+face*(.79 if old else 1.165),y,yaw if old else yaw-math.pi/2)
        return True
    from markets import SHOPS
    doors = np.array([[x+math.sin(yaw),z+math.cos(yaw)] for k,x,_,z,yaw in houses
                      if data['kinds'][int(k)] in SHOPS])
    for i,side,shops in stops:
        # Reflectors at the back of the parking bays.
        for end in (-1,1):
            for j in (i+end*2,i+end,i+end*3):
                p,_ = base(ring,j,side,5.95)
                if np.min(np.linalg.norm(doors-p,axis=1))<2: continue
                edge,_ = base(ring,j,side,5.8)
                y = ground(*edge)+.035+.08
                emit('Bollard',p,y,math.atan2(*(side*ring.t[j])))
                reserve(p,.25)
                break
        for travel in (-1,1):
            for j in range(16,26):
                if sign('PetrolAhead' if 'petrol_pump' in shops else 'FoodAhead',ring,i+travel*j,travel): break
    junctions = [n for n in data['junctions'] if len(n['arms'])>1]
    for node in junctions:
        for name,i,side in node['arms']:
            r = roads[name]
            sign(traffic_control(node,r),r,i+side,side,control=True)
            r.anchors.add(i+side)
    for r in roads.values():
        side = 1
        for run in r.runs():
            last = run[0]
            placed = False
            for i in run:
                span = min(r.limit[last:i+1])
                target = {30:27,40:37,55:50}[span]
                required = i in r.anchors and (not placed or r.s[i]-r.s[last]>9)
                if not required and r.s[i]-r.s[last]<target-2: continue
                if lamp(r,i,side) or lamp(r,i,-side):
                    last = i
                    placed = True
                    side *= -1

    for node in junctions:
        for name,i,side in node['arms']:
            r = roads[name]
            mouth = math.dist(node['pos'],r.p[i])
            for k in sorted(range(13,31),key=lambda k:abs(100-mouth-k*4)):
                a = i+side*k
                if not 0<=a<len(r.p) or a in r.excluded or a in r.bridge or max(abs(r.p[a]))<151: continue
                if name not in TRUNK: break
                if not 80<=mouth+abs(r.s[a]-r.s[i])<=120: continue
                rows = []
                incoming = -r.t[i]*side
                for out,b,s in node['arms']:
                    if (out,b,s)==(name,i,side): continue
                    nxt = roads[out]
                    via = nxt.t[b]*s
                    turn = incoming[0]*via[1]-incoming[1]*via[0]
                    arrow = 'ahead' if incoming@via>.7 else 'left' if turn<0 else 'right'
                    candidates = [(cost[(name,a)],place) for place,cost in tables.items()
                                  if cost[(out,b+s)]+1<cost[(out,b)] and cost[(out,b)]<cost[(name,i)]]
                    if candidates:
                        metres,place = min(candidates)
                        rows.append([place,arrow,round(metres/100)])
                if rows and sign('HighwayGantry',r,a,side,rows): break
            b = i+side*8
            if 0<=b<len(r.p) and name in TRUNK:
                destinations = sorted((cost[(name,b)],place) for place,cost in tables.items()
                                      if cost[(name,b)]<cost[(name,i)])
                for offset in (8,9,10,11,7,12,13,14,15,16,6,17,18):
                    b = i+side*offset
                    if not 0<=b<len(r.p) or b in r.bridge: continue
                    rows = [[place,'ahead',round(float(cost[(name,b)])/100)] for _,place in destinations[:2] for cost in [tables[place]]]
                    if rows and sign('DistanceBoard',r,b,-side,rows): break
            sign('Roundabout' if node['radius']>=12 else 'Crossroads',r,i+side*12,side)
            if r.zone[i] in TOWNS and node['radius']<12:
                sign('ZebraCrossing',r,i+side*6,side)
    # Advance warnings on each side of the village crossing, a speed
    # reminder leaving town and a clear fire lane at the airport.
    for road,kind in [('farm_south','SchoolZone'),('terminal_access','NoParking'),
                      ('city_5','NoParking'),('ring','SpeedBoard')]:
        r = roads[road]
        for side in (-1,1):
            centre = len(r.p)//2 if road!='ring' else (500 if side==1 else 1150)
            for offset in sorted(range(-15,16),key=abs):
                if sign(kind,r,centre+offset,side): break
    for name in ('farm_south','farm_north'):
        r = roads[name]
        for i in range(8,len(r.p)-5,15):
            if i in r.excluded or i in r.bridge: continue
            for side in (1,-1):
                p,y = base(r,i,side,3.3)
                if not free(p,.42): continue
                if any(sorts[int(k)] in LAMPS and math.dist((x,z),p)<12
                       for k,x,_,z,*_ in things): continue
                boards.append(['VillageLamp',round(float(p[0]),2),round(float(y),3),
                               round(float(p[1]),2),round(math.atan2(*(r.t[i]*side)),4),[]])
                reserve(p,.42)
                break
    for r in roads.values():
        for i,left in r.bends:
            for side in (-1,1): sign('BendLeft' if left==(side<0) else 'BendRight',r,i+side*9,side)
        for i in sorted(r.bridge):
            for side in (-1,1):
                if i+side not in r.bridge: sign('NarrowBridge',r,i+side*8,side)
        for i in range(1,len(r.p)):
            if r.zone[i]==r.zone[i-1]: continue
            for side in (-1,1):
                limit = 30 if r.zone[i-side] in TOWNS else 50 if r.name=='ring' else 40
                sign('SpeedLimit',r,i-side*5,side,[[str(limit),'ahead',0]])
                if r.zone[i-side]=='Jungle': sign('AnimalCrossing',r,i-side*10,side)
    for place,x,z,rad,ax,az in data['places']:
        r = min(roads.values(),key=lambda q:np.linalg.norm(q.p-[ax,az],axis=1).min())
        at = np.linalg.norm(r.p-[ax,az],axis=1).argmin()
        for side in (-1,1):
            ids = np.arange(at,len(r.p) if side>0 else -1,side)
            outside = ids[np.linalg.norm(r.p[ids]-[x,z],axis=1)>=rad]
            i = int(outside[0]) if len(outside) else int(ids[-1])
            if abs(i-at)<4: i=at+side*8
            for delta in sorted(range(-18,19),key=abs):
                j = i+delta
                if not 0<=j<len(r.p) or j in r.bridge or side*(j-at)<=0: continue
                if sign('PlaceBoard',r,j,side,[[place,'ahead',round(float(abs(r.s[j]-r.s[at]))/100)]]):
                    limit = 30 if r.zone[j] in TOWNS else 50 if r.name=='ring' else 40
                    sign('SpeedLimit',r,j-side*4,side,[[str(limit),'ahead',0]])
                    break
    # Reflectors on the bridge parapet, clear of the full deck width.
    for r in roads.values():
        for i in sorted(r.bridge):
            if i%5: continue
            for side in (-1,1):
                p,y = base(r,i,side,.2)
                if free(p,.16):
                    emit('Bollard',p,y,math.atan2(*(side*r.t[i])))
                    reserve(p,.16)
        if r.name in ('fort_road','ring','farm_south','farm_north'):
            for i in range(3,len(r.p),5):
                if i in r.excluded or i in r.bridge or r.zone[i] not in ('Jungle','Hills','Farms'): continue
                for side in (-1,1):
                    p,y = base(r,i,side,3)
                    if free(p,.2):
                        emit('Bollard',p,y,math.atan2(*(side*r.t[i])))
                        reserve(p,.2)
    for _ in range(4):
        failures,_peak = gaps(data,np.asarray(things))
        if not failures: break
        for name,side,index,_length in failures:
            r=roads[name]
            for delta in (0,1,-1,2,-2,3,-3):
                i=index+delta
                if not 0<=i<len(r.p) or i in r.excluded: continue
                if not side:
                    if lamp(r,i,1) or lamp(r,i,-1): break
                else:
                    p,y=base(r,i,side,.2 if i in r.bridge else 3.4)
                    if free(p,.2):
                        emit('Bollard',p,y,math.atan2(*(side*r.t[i])))
                        reserve(p,.2)
                        break
    # Add a second lamp on the boarding side when the closest post is
    # on the other side of the street or behind the shelter.
    lamps = [np.array([x,z]) for k,x,_,z,*_ in things if sorts[int(k)] in LAMPS]
    for k,x,_,z,*_ in list(things):
        if sorts[int(k)]!='BusStop' or min(math.dist(p,(x,z)) for p in lamps)<12: continue
        r = min(roads.values(),key=lambda r:np.linalg.norm(r.p-[x,z],axis=1).min())
        j = int(np.linalg.norm(r.p-[x,z],axis=1).argmin())
        side = 1 if ([x,z]-r.p[j])@r.n[j]>0 else -1
        for delta in (-1,1,-2,2,0):
            i = j+delta
            if 0<=i<len(r.p) and i not in r.excluded and lamp(r,i,side): break
    # Short pairs on the same verge keep a suspended span out of bends,
    # crossings and forecourts. Never join arbitrary neighbouring poles.
    wires = []
    for r in roads.values():
        if r.name not in ('ring','farm_south','farm_north','port_road','west_east'): continue
        for i in range(12,len(r.p)-14,21):
            if r.zone[i] not in ('Farms','Coast','Port','Hills'): continue
            if any(j in r.excluded or j in r.bridge for j in range(i-5,i+12)): continue
            if r.t[i]@r.t[i+6]<.97: continue
            for side in (1,-1):
                posts = [base(r,j,side,8) for j in (i,i+6)]
                if not all(free(p,1) and abs(y-r.y[i])<2.5 for p,y in posts): continue
                ends = []
                for (p,y),j in zip(posts,(i,i+6)):
                    yaw = math.atan2(*r.t[j])
                    reserve(p,1)
                    emit('PowerPole',p,y,yaw)
                    ends.extend(round(float(v),3) for v in (p[0],y,p[1],yaw))
                wires.append(ends)
                break
    data['wires'] = wires
    data['boards'] = boards
    print('Power spans',len(wires),'Boards',Counter(b[0] for b in boards))


def gaps(data,things):
    """Measure distances along the polyline, not straight across hairpins."""
    roads = network(data)
    names = np.array(data['sorts'])[things[:,0].astype(int)]
    use = ~np.isin(names,['RoadPatch','CrackLong','TyreMarks','OilStain','ArrowAhead','ArrowTurn','SandDrift','TactilePath','DrainGrate'])
    names = names[use]
    xy = things[use][:,[1,3]].copy()
    yaw = things[use,4]
    high = names=='HighwayLamp'
    xy[high] -= np.stack((np.cos(yaw[high]),-np.sin(yaw[high])),1)*1.165
    old = names=='StreetLamp'
    xy[old] -= np.stack((np.sin(yaw[old]),np.cos(yaw[old])),1)*.79
    lamps = np.isin(names,list(LAMPS))
    failures = []
    peak = defaultdict(float)
    for r in roads.values():
        # A square lookup keeps each road sample local to its own verge.
        bins = defaultdict(list)
        region = (xy>=r.p.min(0)-21).all(1)&(xy<=r.p.max(0)+21).all(1)
        for idx in np.flatnonzero(region):
            x,z = xy[idx]
            bins[int(x//20),int(z//20)].append(idx)
        projected = {}
        for i,(x,z) in enumerate(r.p):
            u,v=int(x//20),int(z//20)
            near = [k for a in range(u-1,u+2) for b in range(v-1,v+2) for k in bins[a,b]]
            if not near: continue
            delta = xy[near]-r.p[i]
            off,along = delta@r.n[i],delta@r.t[i]
            for j in np.flatnonzero((abs(along)<2.3)&(abs(off)>r.half-.25)&(abs(off)<r.half+12)):
                idx = near[j]
                val = (abs(off[j]),r.s[i]+along[j],np.sign(off[j]),lamps[idx])
                if idx not in projected or val[0]<projected[idx][0]: projected[idx]=val
        for part in r.runs():
            for side in (0,-1,1):
                values = [s for _,s,sgn,lit in projected.values() if (lit if not side else sgn==side)]
                start,end = r.s[part[0]],r.s[part[-1]]
                q = np.sort([start,end]+[s for s in values if start<s<end])
                for a,b in zip(q,q[1:]):
                    if b-a<1: continue
                    i,j = r.s.searchsorted([a,b])
                    limit = 30 if side else min(r.limit[i:j+1])
                    key = 'side' if side else f'lamp{limit}'
                    peak[key]=max(peak[key],round(float(b-a),2))
                    if b-a>limit+.01:
                        failures.append((r.name,side,int((i+j)//2),round(float(b-a),2)))
    return failures,dict(peak)


def audit(data,things):
    roads=network(data)
    kinds=np.array(data['sorts'])[things[:,0].astype(int)]
    lights=things[kinds=='TrafficLight'][:,[1,3,4]]
    missing=[]
    total=0
    for node in data['junctions']:
        if len(node['arms'])<2: continue
        for name,i,side in node['arms']:
            r=roads[name]
            kind=traffic_control(node,r)
            total+=1
            k=i+side
            wanted=r.p[k]+r.n[k]*side*(r.half+4)
            options=lights if kind in ('TrafficLight','SignalArm') else [(x,z,yaw) for b,x,_,z,yaw,*_ in data.get('boards',[]) if b==kind]
            if not any(math.dist((x,z),wanted)<4 and np.array([math.sin(yaw),math.cos(yaw)])@r.t[k]*side>.98 for x,z,yaw in options):
                missing.append((name,i,side))
    failures,peak=gaps(data,things)
    poles=things[np.isin(kinds,list(LAMPS))][:,[1,3]]
    separation = [np.linalg.norm(poles-node['pos'],axis=1).min() for node in data['junctions'] if len(node['arms'])>1]
    print('Furthest junction lamp',max(separation))
    print('Controls',total-len(missing),'of',total,'missing',missing[:5])
    print('Maximum gaps',peak,'violations',Counter('side' if a[1] else 'lamp' for a in failures),failures[:12])
    return missing,failures
