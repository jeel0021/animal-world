"""Choose market frontages and pull-ins on the existing sampled roads."""
import json,math,struct
from pathlib import Path
import numpy as np

SHOP_NAMES = ('pan_shop cafe pizza_shop burger_shop juice_stall dhaba salon kirana '
              'mart medical_store mobile_shop petrol_pump tyre_shop').split()
SHOPS = {}


def read_shop(path):
    """Shop exports have one untransformed root, mesh children and named sockets."""
    with path.open('rb') as f:
        _,_,_,length,_ = struct.unpack('<4sIII4s',f.read(20))
        doc = json.loads(f.read(length))
    bounds,solids,markers = [],[],{}
    for node in doc['nodes']:
        name = node.get('name','').lower()
        assert not {'matrix','scale','rotation'}.intersection(node), (path,name)
        offset = np.array(node.get('translation',[0.,0.,0.]))
        for role in ('keeper','customer'):
            if role in name: markers[role] = offset
        if 'mesh' not in node: continue
        for part in doc['meshes'][node['mesh']]['primitives']:
            attr = doc['accessors'][part['attributes']['POSITION']]
            box = np.array([attr['min'],attr['max']])+offset
            if name.endswith('colonly'): solids.append(box)
            else: bounds.extend(box)
    lo,hi = np.min(bounds,axis=0),np.max(bounds,axis=0)
    # The island stores a symmetric width around the model's origin.
    return (2*float(max(-lo[0],hi[0])),float(hi[2]-lo[2]),float(hi[1])),float(hi[2]),markers,solids


FRONTS,SOCKETS,SOLIDS = {},{},{}
for name in [*SHOP_NAMES,'mall']:
    path = Path(__file__).resolve().parents[2]/'assets'/name/(name.title().replace('_','')+'.glb')
    dims,FRONTS[name],SOCKETS[name],SOLIDS[name] = read_shop(path)
    if name=='mall': MALL = dims
    else: SHOPS[name] = dims

COST = {name:1600 if size[0]>=8 else 900 for name,size in SHOPS.items()}
STOPS = ['dhaba pan_shop tyre_shop','petrol_pump cafe','kirana dhaba juice_stall',
         'cafe tyre_shop','pan_shop petrol_pump tyre_shop','burger_shop juice_stall']
GAP = .65


def plan(roads, nodes, houses, kinds, sizes, grid, h, water, places):
    gx,gz = grid
    lines = {r['name']:r for r in roads}
    # Protect existing pads, including shared support vertices on the 5 m grid.
    polygons = []
    for k,x,_,z,yaw in houses:
        name = kinds[int(k)]
        w,d,_ = sizes[name]
        t = np.array([math.cos(yaw),-math.sin(yaw)])
        n = np.array([-t[1],t[0]])
        pivot = dict(cricket_ground=87.,round_dome=11,red_temple=12.765).get(name,FRONTS.get(name,0))
        polygons.append([*([x,z]+n*(pivot-d/2)),*t,w/2,d/2])
    boxes = np.array(polygons)
    points = np.vstack([np.column_stack([r['p'],np.full(len(r['p']),r['wide']/2)]) for r in roads])
    keep = np.array([[*q['pos'],max(9,q['radius'])] for q in nodes]+[[*q[-2:],5] for q in places])
    selected = []

    def candidates(road,groups,highway=False):
        p,y = road['p'],road['y']
        width = road['wide']/2
        t = np.gradient(p,axis=0)
        t /= np.linalg.norm(t,axis=1)[:,None]
        for i in range(6,len(p)-6):
            if road['bridge'][i-6:i+7].any() or np.max(np.abs(p[i]))<190: continue
            if np.min(np.linalg.norm(keep[:,:2]-p[i],axis=1)-keep[:,2]) < (32 if highway else 13): continue
            direction = t[i]
            normal = direction[::-1]*[-1,1]
            part = p[i-5:i+6]-p[i]
            bend = np.max(abs(part@normal))
            grade = np.ptp(y[i-4:i+5])
            if bend>3.5 or grade>1.75: continue
            for side in (-1,1):
                out = side*normal
                front = width+(7.45 if highway else 6.75)
                centre = p[i]+out*front
                delta = boxes[:,:2]-centre
                u = abs(boxes[:,2:4]@direction)
                v = abs(boxes[:,2:4]@out)
                along = abs(delta@direction)-u*boxes[:,4]-v*boxes[:,5]
                away = delta@out
                radius = v*boxes[:,4]+u*boxes[:,5]
                nearby = (away+radius>-9)&(away-radius<15)
                available = along[nearby].min(initial=80)-5
                if available<4: continue
                a,b = np.rint((centre-[gx[0,0],gz[0,0]])/5).astype(int)
                cut = np.s_[b-7:b+8,a-7:a+8]
                dx,dz = gx[cut]-centre[0],gz[cut]-centre[1]
                longitudinal = abs(dx*direction[0]+dz*direction[1])
                cross = dx*out[0]+dz*out[1]
                for shops in groups:
                    names = shops.split()
                    span = sum(SHOPS[n][0] for n in names)+GAP*(len(names)-1)
                    depth = max(SHOPS[n][1] for n in names)
                    if available<span/2 or (highway and available<13): continue
                    if np.max(abs((p[i-4:i+5]-p[i])@normal))>2: continue
                    pad = (longitudinal<span/2+7.1)&(cross>=-7.1)&(cross<=depth+7.1)
                    if np.min(h[cut][pad]-water[cut][pad])<.15: continue
                    if np.max(abs(h[cut][pad]-y[i]))>4: continue
                    # Reject the back of a plot near another road or an arm.
                    close = points[np.all(abs(points[:,:2]-centre)<42,axis=1)]
                    offset = close[:,:2]-centre
                    if np.any((abs(offset@direction)<span/2+9)&(offset@out>-width-4.4)&(offset@out<depth+10)): continue
                    score = bend*.4+grade*2+np.mean(abs(h[cut][pad]-y[i]))
                    yield (float(score),road['name'],i,side,names)

    ring = lines['ring']
    distance = np.r_[0,np.linalg.norm(np.diff(ring['p'],axis=0),axis=1).cumsum()]
    pool = {}
    for item in candidates(ring,STOPS,True):
        pool.setdefault(item[2],[]).append(item)
    # Close the loop, including the last interval across the origin.
    route = {}
    for i in sorted(pool):
        here = min(pool[i])[0]
        choices = [(cost+here+((distance[i]-distance[j]-330)/65)**2,path+[i])
                   for j,(cost,path) in route.items() if 251<=distance[i]-distance[j]<=399]
        if i==max(q for q in pool if distance[q]<130): choices.append((here,[i]))
        if choices: route[i]=min(choices)
    ends = [(cost,path) for j,(cost,path) in route.items()
            if 251<=distance[-1]-distance[j]+distance[path[0]]<=399]
    if not ends:
        raise ValueError('no closed stop route')
    for j,i in enumerate(min(ends)[1]):
        selected.append(min(pool[i],key=lambda q:q[0]+.8*((STOPS.index(' '.join(q[4]))-j)%len(STOPS))))
    # Retain a fuel stop on each part of the ring when a larger canopy
    # displaces the preferred group. Move to a nearby clear site if needed.
    for j in (1,4,10,13):
        if 'petrol_pump' in selected[j][4]: continue
        prev,nxt = (distance[selected[k][2]] for k in (j-1,j+1))
        options = [q for i,items in pool.items() for q in items if 'petrol_pump' in q[4]
                   and 251<=distance[i]-prev<=399 and 251<=nxt-distance[i]<=399]
        if options:
            selected[j] = min(options,key=lambda q:abs(q[2]-selected[j][2])+.5*q[0]-len(q[4]))
    # Fit a third counter at the least costly suitable stop if the larger
    # models displace one along a built-up stretch of the ring.
    while sum(len(q[4]) for q in selected)<47:
        choices = [(q[0]-old[0],j,q) for j,old in enumerate(selected)
                   if len(old[4])==2 and 'petrol_pump' not in old[4]
                   for q in pool[old[2]] if len(q[4])==3 and 'petrol_pump' not in q[4]]
        _,j,item = min(choices)
        selected[j] = item
    # Target streets, in order of preference by proximity to a crossing.
    rows = [
        ('old_city_north north_south west_east',-185,-85,'kirana pan_shop'),
        ('old_city_south north_south west_east',-198,90,'salon juice_stall'),
        ('north_south old_city_north',30,-217,'pan_shop kirana'),
        ('farm_north farm_south',-440,-70,'kirana tyre_shop pan_shop'),
        ('fort_road north_south',-20,-850,'tyre_shop pan_shop kirana'),
        ('beach_road',980,-125,'juice_stall burger_shop'),
        ('beach_road',980,90,'cafe juice_stall'),
        ('city_5 city_4 city_2',548,200,'burger_shop juice_stall cafe')]
    occupied = [ring['p'][q[2]] for q in selected]
    for streets,x,z,names in rows:
        choices = []
        for street in streets.split():
            for item in candidates(lines[street],[names]):
                pt = lines[street]['p'][item[2]]
                if np.min(np.linalg.norm(occupied-pt,axis=1))<48: continue
                choices.append((np.linalg.norm(pt-[x,z])+item[0]*10,item))
        if not choices:
            raise ValueError(names)
        _,item=min(choices)
        selected.append(item)
        occupied.append(lines[item[1]]['p'][item[2]])
        print(item[1],occupied[-1].round(),names)
    return selected


def place(roads,nodes,houses,kinds,sizes,grid,h,water,places):
    sizes.update(SHOPS)
    kinds.extend(SHOPS)
    rows = plan(roads,nodes,houses,kinds,sizes,grid,h,water,places)
    lines = {r['name']:r for r in roads}
    def row(centre,yaw,names,road=None):
        along = np.array([math.cos(yaw),-math.sin(yaw)])
        start = -(sum(SHOPS[n][0]+GAP for n in names)-GAP)/2
        for n in names:
            w = SHOPS[n][0]
            pos = centre+along*(start+w/2)
            if road is not None:
                # Keep the doors beside the curved edge while preserving the
                # width of the passage between adjoining shop side walls.
                edge = np.linalg.norm(road['p']-pos,axis=1).min()-road['wide']/2
                pos += np.array([math.sin(yaw),math.cos(yaw)])*max(0,edge-7.85)
            x,z = pos
            houses.append((kinds.index(n),x,0,z,yaw))
            start += w+GAP
    # Use existing level high street plots opposite the mall entrance.
    for x,z,names in [(553,-55,'pizza_shop cafe'),(578,-57,'mart'),
                      (602,-59,'burger_shop mobile_shop'),(579,-36,'medical_store salon')]:
        i = min((i for i,q in enumerate(houses) if kinds[q[0]]=='city_shops'),
                key=lambda i:math.dist((x,z),houses[i][1:4:2]))
        _,a,_,b,yaw = houses[i]
        assert math.dist((x,z),(a,b))<2
        houses[i] = (kinds.index(names.split()[0]),a,0,b,yaw)
        if ' ' in names:
            row(np.array([a,b]),yaw,names.split())
            houses[i] = houses.pop()
    for _,name,i,side,shops in rows:
        road = lines[name]
        p = road['p']
        t = p[i+1]-p[i-1]
        out = t[::-1]*[-side,side]/np.linalg.norm(t)
        centre = p[i]+out*(road['wide']/2+(7.45 if name=='ring' else 6.75))
        row(centre,math.atan2(*-out),shops,road)
        road.setdefault('markets',[]).append([i,side,shops])
        print('Market',name,i,centre.round(),shops)


def clear(roads,things,houses,kinds):
    # Remove verge furniture from the two driveway transitions and forecourt.
    ring = next(r for r in roads if r['name']=='ring')
    p = ring['p']
    records = np.array(things)
    xy = records[:,[1,3]]
    clearance = .39 + records[:,5]*1.2
    keep = np.ones(len(xy),bool)
    for i,side,_ in ring['markets']:
        t = p[i+1]-p[i-1]
        t /= np.linalg.norm(t)
        d = xy-p[i]
        off = d@(t[::-1]*[-side,side])
        keep &= ~((abs(d@t)<21)&(off>5.9)&(off<15.5))
    for k,x,_,z,yaw in houses:
        name = kinds[k]
        if name not in SHOPS: continue
        w,d,_ = SHOPS[name]
        delta = xy-[x,z]
        c,t = math.cos(yaw),math.sin(yaw)
        u,v = abs(delta@[c,-t]),delta@[t,c]
        keep &= ~((u<w/2+.5)&(v>-d-.5)&(v<2.8))
        for a,_,b in SOCKETS.get(name,{}).values():
            point = [x+c*a+t*b,z-t*a+c*b]
            keep &= np.linalg.norm(xy-point,axis=1)>=clearance
    things[:] = [q for ok,q in zip(keep,things) if ok]


def plazas(roads,grid,h,s):
    """Level one toll crossing and truck aprons opposite the shop side."""
    gx,gz = grid
    ring = next(r for r in roads if r['name']=='ring')
    p,y = ring['p'],ring['y']
    ring['toll'] = 825
    ring['trucks'] = []
    sites = []
    for i,side in [(ring['toll'],0)]+[(i,-side) for i,side,_ in ring['markets'] if any(abs(i-j)<=8 for j in (105,718,1031,1108))]:
        t = p[i+1]-p[i-1]
        t /= np.linalg.norm(t)
        n = t[::-1]*[-1,1]
        x,z = p[i]
        u = (gx-x)*t[0]+(gz-z)*t[1]
        v = (gx-x)*n[0]+(gz-z)*n[1]
        if not side:
            y[i-3:i+4] = y[i]
            pad = (abs(u)<18)&(abs(v)<17)
            h[pad] = y[i]-.16
            sites.append(('toll_plaza',p[i],y[i]+.02,math.atan2(*t)))
        else:
            ring['trucks'].append([i,side])
            pad = (abs(u)<15)&(v*side>=5)&(v*side<31)
            h[pad] = min(y[i-4:i+5])-.1
            s[pad] = 8
            sites.append(('truck_bay',p[i]+side*n*12.5,h[pad][0],math.atan2(*(-side*n))))
    return sites


def furnish(sites,roads,houses,kinds,sizes,things,sorts,ground):
    from dressing import FITTINGS,TOLL_ROWS,TOLL_SPAN
    from roadside import RANGES
    labels,boards = {},[]
    def axes(yaw):
        c,t = math.cos(yaw),math.sin(yaw)
        return np.array([[c,t],[-t,c]])
    def group(key,origin,floor,yaw):
        turn = axes(yaw)
        for name,x,y,z,angle,scale in FITTINGS.get(key,[]):
            a,b = origin+turn@[x,z]
            if name=='HighwayGantry':
                boards.append([name,float(a),float(floor),float(b),yaw,TOLL_ROWS,TOLL_SPAN])
                continue
            if name not in sorts: sorts.append(name)
            if name in ('LaneDash','StopLine','ArrowAhead','TyreMarks','OilStain','TactilePath'): y+=.012
            RANGES.setdefault(name,48)
            obj = (sorts.index(name),a,floor+y,b,yaw+angle,scale)
            labels[obj] = key
            things.append(obj)
    plots = []
    for k,x,y,z,yaw in houses:
        name = kinds[k]
        w,d,_ = sizes[name]
        plots.append((x,z,math.cos(yaw),math.sin(yaw),w/2,d))
    plots = np.array(plots)
    xy = np.array(things)[:,[1,3]]
    keep = np.ones(len(xy),bool)
    for key,origin,floor,yaw in sites:
        u,v = ((xy-origin)@axes(yaw)).T
        if key=='toll_plaza': keep &= ~((abs(u)<14)&(abs(v)<32))
        else: keep &= ~((abs(u)<16)&(v>-15)&(v<6.6))
    # A short level verge facing a straight stretch of road. Keep the
    # existing pavement and reject all plots near a door or junction.
    for key,name,target in [('bus_stop','farm_north',(-420,-265)),('bus_stop','farm_south',(-398,105)),
                            ('bus_stop','city_1',(425,-190)),('bus_stop','industry_north',(612,270)),
                            ('hoarding','ring',(-570,710)),('hoarding','ring',(505,807)),
                            ('hoarding','west_east',(-500,-30))]:
        r = next(r for r in roads if r['name']==name)
        p = r['p']
        done = False
        for i in np.argsort(np.linalg.norm(p-target,axis=1)):
            if i<4 or i+4>=len(p) or r['bridge'][i] or any(abs(i-j)<6 for j in r['cuts']): continue
            if np.linalg.norm(p[i]-target)>140: break
            if any(abs(i-j)<10 for j,*_ in r.get('markets',[])): continue
            t = p[i+1]-p[i-1]
            t /= np.linalg.norm(t)
            if np.max(abs((p[i-3:i+4]-p[i])@(t[::-1]*[-1,1])))>.45: continue
            for side in (-1,1):
                n = t[::-1]*[-side,side]
                front = p[i]+n*(r['wide']/2+3.25)
                mid = front+n*1.35
                a,b,c,l,w,d = plots.T
                dx,dz = mid[0]-a,mid[1]-b
                if ((abs(dx*c-dz*l)<w+6)&(abs(dx*l+dz*c+d/2)<d/2+6)).any(): continue
                if np.ptp(ground(*(mid+t*np.arange(-4,5)[:,None]).T))>.12: continue
                remove = np.linalg.norm(xy-mid,axis=1)<5.3
                if any(sorts[things[j][0]] in ('TrafficLight','SeaRailing','MeshFence') for j in np.flatnonzero(remove)): continue
                keep &= ~remove
                sites.append((key,front,float(ground(*mid)),math.atan2(*-n)))
                done = True
                break
            if done: break
    things[:] = [q for ok,q in zip(keep,things) if ok]
    for key,origin,floor,yaw in sites: group(key,origin,floor,yaw)
    for k,x,y,z,yaw in houses:
        if kinds[k] in SHOPS or kinds[k]=='mall': group(kinds[k],np.array([x,z]),y,yaw)
    print('Fittings',len(labels),[site[0] for site in sites])
    return labels,boards
