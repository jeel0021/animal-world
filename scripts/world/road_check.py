"""Audit exported road geometry. Also runs the terrain and building checks in relief.py."""
from itertools import combinations
import numpy as np
from network import length, radii, radius, road_half
from streets import data,roads
from details import PLANTS

def check_shore_and_airport():
    import base64
    from streets import root, props, houses
    w,h = data['size']
    samples = np.fromfile(root/'ground.bin','<f4',w*h).reshape(h,w)
    wet = samples < data['sea']
    # The hand-built block is level, independent of the hidden grid.
    rows = base64.b64decode(data['water_rows']).split(b'\0')
    assert len(rows)==h+1 and rows[-1]==b''
    mask = np.zeros_like(wet)
    for j,row in enumerate(rows[:-1]):
        columns = np.cumsum(np.frombuffer(row,'u1'))-1
        assert columns[0]==0 and columns[-1]==w-1
        mask[j,columns] = True
    tiles = np.lib.stride_tricks.sliding_window_view(wet,(2,2))
    shore = tiles.any((2,3)) & ~tiles.all((2,3))
    assert np.lib.stride_tricks.sliding_window_view(mask,(2,2))[shore].all()
    assert np.all(mask[wet & (samples>data['sea']-5.3) & (np.arange(w)%4==0)])
    # The lake mesh uses four flagged vertices per quad. A low vertex at its
    # outer edge makes the water end in the air. The cascade channel and dam
    # are the two intended submerged joins to other water geometry.
    lake_cells = np.lib.stride_tricks.sliding_window_view((np.fromfile(root/'ground.bin','u1',w*h,offset=w*h*4).reshape(h,w) > 127),(2,2)).all((2,3))
    interior = lake_cells.copy()
    interior[1:] &= lake_cells[:-1]; interior[:-1] &= lake_cells[1:]
    interior[:,1:] &= lake_cells[:,:-1]; interior[:,:-1] &= lake_cells[:,1:]
    outer = lake_cells & ~interior
    rim = np.zeros_like(samples,bool)
    rim[:-1,:-1] |= outer; rim[1:,:-1] |= outer
    rim[:-1,1:] |= outer; rim[1:,1:] |= outer
    jj,ii = np.where(rim & (samples < data['lake']-.01))
    river_lines = np.concatenate([np.array(strip['line']).reshape(-1,3)[:,[0,2]] for strip in data['rivers']])
    dam = next(place[4:6] for place in data['places'] if place[0]=='Dam')
    bad = []
    for j,i in zip(jj,ii):
        x,z = data['origin'][0]+i*data['step'],data['origin'][1]+j*data['step']
        if np.hypot(x-dam[0],z-dam[1]) > 20 and np.hypot(river_lines[:,0]-x,river_lines[:,1]-z).min() > 4:
            bad.append((x,z,round(float(samples[j,i]),2)))
    assert not bad, f'lake edge below water: {bad[:12]}'
    names = np.array(data['sorts'])[props[:,0].astype(int)]
    gear = ['WindSock','BaggageTug','StairsTruck','FuelPump','GasCage','PalletStack','LuggageTrolley']
    apron = (props[:,1]>-310)&(props[:,1]<340)&(props[:,3]>=487)&(props[:,3]<=735)
    assert set(gear)<=set(names[apron])
    assert (names[apron]=='WindSock').sum()==2
    assert (houses[:,0]==data['kinds'].index('small_plane')).sum()==10
    panels = props[apron & (names=='MeshFence')]
    assert len(panels)>250
    assert not np.any((panels[:,3]==487)&(abs(panels[:,1])<70))
    active = props[apron & np.isin(names,gear+['MeshFence'])]
    for road in data['roads']:
        if not road['name'].startswith(('runway','taxiway')): continue
        line = np.array(road['line']).reshape(-1,5)[:,[0,2]]
        gap = np.linalg.norm(active[:,None,[1,3]]-line,axis=2).min(1)-road['wide']/2
        assert min(gap)>3
    print('Shoreline cells',shore.sum(),'lake edges sound','airport fence panels',len(panels),'windsocks 2, aircraft service clear')


def check_lanes():
    from budget import ASSETS,visuals
    mesh = dict(visuals(ASSETS/'hatchback/TrafficHatchback.glb'))
    cost = 4*(mesh['Body'][0]+4*mesh['Wheel_FL'][0])
    calls = 4*(mesh['Body'][1]+mesh['Wheel_FL'][1])
    assert cost<=6000 and calls<=8
    lines = [np.array(lane['xyz']).reshape(-1,3)/[10,100,10] for lane in data['lanes']]
    clearance = np.inf
    for lane,p in zip(data['lanes'],lines):
        assert np.array_equal(p[-1],lines[lane['next']][0])
        assert data['lanes'][lane['next']]['start']==lane['end']
        assert np.linalg.norm(np.diff(p,axis=0),axis=1).min()>.1
        road,line = next((r,q) for r,q in roads if r['name']==lane['road'])
        node = data['junctions'][lane['end']]
        j = lane['mouth']
        i = next(i for n,i,s in data['junctions'][lane['start']]['arms']
                 if n==lane['road'] and np.linalg.norm(line[i]-p[0,[0,2]])<5)
        sign = 1 if np.linalg.norm(line[i+j if i+j<len(line) else i]-p[j,[0,2]])<5 else -1
        samples = line[i+sign*np.arange(j+1)]
        dx,dz = np.gradient(samples,axis=0).T
        left = np.stack([dz,-dx],1)/np.hypot(dx,dz)[:,None]
        offset = ((p[:j+1][:,[0,2]]-samples)*left).sum(1)
        approach = np.clip((9-abs(i+sign*np.arange(j+1)-road['toll']))/6,0,1)
        half = road['wide']/2+5*approach
        if road['name']=='north_south': half += 2*np.clip((150-abs(samples[:,1]))/20,0,1)
        assert (offset>1.35).all() and (offset<half-1.25).all(),road['name']
        assert (abs(offset[approach==1]-6.7)<.15).all()
        # Sample each turn against every kerb segment and raised centre.
        turn = p[j:][:,[0,2]]
        q = np.linspace(turn[:-1],turn[1:],9).reshape(-1,2)
        if node['radius']>=12:
            clearance=min(clearance,np.linalg.norm(q-node['pos'],axis=1).min()-node['radius']*.4)
        for arc in node['arcs']:
            a=np.array(arc).reshape(-1,4)[:,:2]
            d=np.diff(a,axis=0)
            gap=q[:,None,:]-a[:-1]
            t=np.clip((gap*d).sum(2)/np.maximum((d*d).sum(1),1e-8),0,1)
            clearance=min(clearance,np.linalg.norm(gap-d*t[:,:,None],axis=2).min())
    main = [p for lane,p in zip(data['lanes'],lines) if lane['road']=='north_south']
    assert len(main)>=6
    for p in main:
        assert np.all(abs(p[abs(p[:,2])<145,1]-.02)<.001)
    assert clearance>1.2,clearance
    print('Traffic lanes',len(lines),'kerb clearance',clearance,'Low triangles',cost,'draws',calls)


def check_block_mesh():
    """Sample the same triangle soup Godot draws and uses for collision."""
    import json, os, subprocess
    result = subprocess.run([os.environ.get('GODOT_BIN','godot'), '--headless', '--path', '.',
                             '--script', 'scripts/world/check_old_roads.gd'],
                            check=True, capture_output=True, text=True, timeout=30)
    assert 'ERROR:' not in result.stderr, result.stderr
    rows = next(row for row in result.stdout.splitlines() if row.startswith('BLOCK '))
    mesh = np.array(json.loads(rows[6:])).reshape(-1,3,7)
    assert len(mesh) <= 900, len(mesh)
    # Each row stores position, road UV in metres, width and shader surface.
    def sample(x,z):
        a,b,c = mesh.transpose(1,0,2)
        v,w = b-a,c-a
        dx,dz = x-a[:,0],z-a[:,2]
        det = v[:,0]*w[:,2]-v[:,2]*w[:,0]
        assert np.all(abs(det)>1e-6), 'degenerate road triangle'
        u = (dx*w[:,2]-dz*w[:,0])/det
        t = (dz*v[:,0]-dx*v[:,2])/det
        hit = (u>=-1e-6)&(t>=-1e-6)&(u+t<=1.000001)
        assert hit.any(), ('missing road or kerb',x,z)
        points = (a+u[:,None]*v+t[:,None]*w)[hit]
        assert np.allclose(points,points[0],atol=.001), ('overlapping surfaces',x,z)
        return points[0]
    # The hand-built ribbons terminate at the new circle mouths.
    for x,z in ((40,-20),(40,-117)):
        xy = mesh[:,:,[0,2]]
        assert not np.any(np.max(np.linalg.norm(xy-[x,z],axis=2),axis=1)<8)
    for x,z in ((0,-20),(40,52),(40,-80),(81,-20)):
        assert sample(x,z)[6] in (42,43)
    for name,line in roads:
        if name['name'] not in ('north_south','west_east'): continue
        for node in data['junctions']:
            if max(map(abs,node['pos']))>=150 or node['radius']<12: continue
            for road,i,side in node['arms']:
                if road!=name['name']: continue
                p = line[i]+(line[i+side]-line[i])*.45
                assert sample(*p)[6]==43,(road,p)
    print('Old City ribbons connect to the circle mouths with six zebras')

def check_main_road():
    """Main road through the hand-built block has nothing standing on it."""
    from pathlib import Path
    import re
    from streets import old_city,props,houses
    check_block_mesh()
    source = Path('world/old_city.gd').read_text()
    assert 'x >= 34.0 and x < 46.0' in source
    def clear(x,z,r):
        return abs(x-40)>5+r or z < -60-r or z > 60+r
    for x,z in re.findall(r'_block\(Vector3\(([-.0-9]+), [-.0-9]+, ([-.0-9]+)\)',source): assert clear(float(x),float(z),4),(x,z)
    for x,z in old_city(): assert clear(x,z,.5),(x,z)
    for _,x,_,z,_,_ in props:
        island = any(np.hypot(x-a,z-b)+1.5<.4*r for a,b,_,r in data['rounds'])
        assert island or clear(x,z,1.5),(x,z)
    for k,x,_,z,yaw in houses:
        w,d,_ = data['sizes'][data['kinds'][int(k)]]
        c,t = np.cos(yaw),np.sin(yaw)
        dx,dz = x-t*d/2-40,z-c*d/2
        # Separate the oriented roof footprint from the open traffic box.
        gap = (abs(dx)>5+(abs(c)*w+abs(t)*d)/2 or
               abs(dz)>60+(abs(t)*w+abs(c)*d)/2 or
               abs(dx*c-dz*t)>w/2+5*abs(c)+60*abs(t) or
               abs(dx*t+dz*c)>d/2+5*abs(t)+60*abs(c))
        assert gap,(x,z)
    loose = source.split('func _loose()')[1].split('func _row')[0]
    for x,z in re.findall(r'\["\w+", ([-.0-9]+), ([-.0-9]+)\]',loose):
        assert clear(float(x),float(z),.7),(x,z)
    start=float(re.search(r'_toss\("WoodCrate", Vector3\(([.0-9]+) \+ i',loose)[1])
    assert all(clear(start+i,-29,.7) for i in range(5))
    # A skipped centreline sample by itself still has a rendered neighbour.
    for road,line in roads:
        for i,(a,b) in enumerate(zip(line,line[1:])):
            if i in road['skip'] and i+1 in road['skip']: continue
            assert clear(*((a+b)/2),road['wide']/2+2.6+np.linalg.norm(b-a)/2),road['name']
    for row in data['footpaths']:
        for x,_,z in np.array(row).reshape(-1,3): assert clear(x,z,.5)
    print('Main road clear x 35..45, z -60..60')

def check_walks():
    gaps=np.concatenate([np.linalg.norm(np.diff(np.array(row).reshape(-1,3),axis=0),axis=1)
                         for row in data['footpaths']])
    assert gaps.min()>=5 and gaps.max()<=10
    spans,change,arms = 0,0,0
    for node in data['junctions']:
        if len(node['arms'])<2: continue
        for name,i,sign in node['arms']:
            road=next(r for r,_ in roads if r['name']==name)
            j=i+min(sign,0)
            assert [i,sign] in road['marks'] and j not in road['cuts']
            assert all(k not in road['bridge'] and road['edges'][k]&32 for k in (j,j+1))
            arms+=1
    for road,p in roads:
        if not road['bridge']: continue
        y=np.array(road['line']).reshape(-1,5)[:,1]
        slope=np.diff(y)/np.linalg.norm(np.diff(p,axis=0),axis=1)
        for span in np.split(road['bridge'],np.where(np.diff(road['bridge'])!=1)[0]+1):
            assert len(span)>1 and not set(span)&set(road['cuts'])
            spans+=1
            for i in (span[0],span[-1]):
                change=max(change,abs(slope[i]-slope[i-1]))
    assert change<.02
    print('Footpaths',len(data['footpaths']),'spacing',gaps.min(),gaps.max(),'arms',arms,'bridges',spans,'max grade change',change)


def check_details():
    """Check the baked lane directions and heights independently of placement."""
    from streets import raw,props
    from collections import Counter
    rows = raw[:6*data['things']].reshape(-1,6)
    pieces = Counter()
    lines = []
    for road,line in roads:
        y = np.array(road['line']).reshape(-1,5)[:,1]
        lines.append((road,line,y,(line[:-1]+line[1:])/2))
    for index,pitch in data['mark_pitch'].items():
        k,x,y,z,yaw,_ = rows[int(index)]
        name = data['sorts'][int(k)]
        pieces[name]+=1
        assert name not in ('Zebra','StopLine','LaneDash')
        ahead = -np.array([np.sin(yaw),np.cos(yaw)])
        for road,line,h,mid in lines:
            if np.min(np.linalg.norm(mid-[x,z],axis=1))>road['wide']/2+2: continue
            i = np.linalg.norm(mid-[x,z],axis=1).argmin()
            travel = line[i+1]-line[i]
            side = np.sign(-travel@ahead)
            offset = np.array([x,z])-mid[i]
            if abs(offset@travel)>.01 or abs(travel@ahead)<.999*np.linalg.norm(travel): continue
            if abs(offset@[-ahead[1],ahead[0]])>road['wide']/2+2: continue
            if i in road['cuts']: continue
            datum = (h[i]+h[i+1])/2+(.14 if name=='DrainGrate' else .02)
            assert abs(y-datum)<.001 and abs(np.tan(pitch)*np.linalg.norm(travel)+side*(h[i+1]-h[i]))<.002,name
            if name.startswith('Arrow'):
                assert offset@np.array([ahead[1],-ahead[0]])>0
                assert any(n==road['name'] and j+min(s,0)+3*s==i and s==side
                           for node in data['junctions'] for n,j,s in node['arms'])
            break
        else: raise AssertionError((name,x,z))
    assert len(pieces)==9
    for i,name in enumerate(data['sorts'][20:],20):
        if name in PLANTS or name in ('TrafficLight','SeaRailing','HighwayLamp','StreetLamp','Bollard','PowerPole','CrashBarrier','FootRail'): continue
        # Fittings repeat within a designed group, e.g. the four pumps.
        loose = np.flatnonzero(rows[:,0]==i)
        loose = [idx for idx in loose if str(idx) not in data['fittings'] and str(idx) not in data['mark_pitch']]
        xy = rows[loose][:,[1,3]]
        for j,pos in enumerate(xy):
            # Consecutive three-metre panels share their end posts.
            spacing = 150 if name=='StoneWell' else 25
            if name=='MeshFence' and -304<=pos[0]<=328 and 487<=pos[1]<=735:
                spacing = 3
            assert np.all(np.linalg.norm(xy[:j]-pos,axis=1)>=spacing-.001),name
    assert len(data['arrival_yaw'])==len(data['places'])==21
    for yaw,(name,x,z,_,a,b) in zip(data['arrival_yaw'],data['places']):
        direction = -np.array([np.sin(yaw),np.cos(yaw)])
        if name in ('Hill fort','Lighthouse'):
            assert direction@[x-a,z-b]>0
            continue
        def aligned(road):
            line = np.array(road['line']).reshape(-1,5)[:,[0,2]]
            gap = np.linalg.norm(line-[a,b],axis=1)
            if gap.min()>.02: return False
            i = gap.argmin()
            t = line[min(i+2,len(line)-1)]-line[max(i-2,0)]
            return abs(direction@t)>.999*np.linalg.norm(t)
        assert any(map(aligned,data['roads'])),name
    print('Checked arrival headings, prop spacing and road marks',pieces)


def walking_space():
    # Conservative envelope around island.gd's banks, including both tapers
    # of a pull-in, truck bays and the three east-facing road steps.
    spans = []
    for road,line in roads:
        extra = np.full(len(line)-1,2.6)
        extra[road['steps']] = 2.25+3*.38
        y = np.array(road['line']).reshape(-1,5)[:,1]
        # The ordinary pavement can stand 12 cm above the road. At the
        # back of the bay the crown follows the ground, 11.5 cm above it.
        top = np.maximum(y[:-1],y[1:])+.14
        if road['name']=='ring':
            from wayfinding import Road
            r = Road(road)
            from relief import ground
            for i,sign,*_ in road['markets']:
                extra[i-5:i+5] = 5.8+.52+.18
                j = np.arange(i-5,i+6)
                edge = line[j]+sign*r.n[j]*(r.half+5.8)
                high = ground(*edge.T)+.115
                top[i-5:i+5] = np.maximum(high[:-1],high[1:])
        spans.append(np.column_stack((line[:-1],np.diff(line,axis=0),road['wide']/2+extra,top)))
    return np.concatenate(spans).T


def check_counters():
    import json,re,math
    from budget import GD
    trunks = json.loads(re.search(r'const TRUNK := (.*)',GD)[1])
    from markets import FRONTS,SOCKETS,SOLIDS,SHOPS
    from streets import houses,raw
    from relief import ground
    props = raw[:6*data['things']].reshape(-1,6)
    rx,rz,vx,vz,bank,top = walking_space()
    fittings = {data['sorts'][int(props[int(j),0])] for j in data['fittings']}
    angle = np.arange(16)*np.pi/8
    feet = np.vstack(([0,0],.39*np.column_stack((np.cos(angle),np.sin(angle)))))
    step = 0
    from budget import ASSETS,SETS,visuals
    looks = {name:look for path in ASSETS.glob('*/*.glb') if path.parent.name in SETS
             for name,look in visuals(path)}
    names = np.array(data['kinds'])[houses[:,0].astype(int)]
    whd = np.array([data['sizes'][name] for name in names])
    c,s = np.cos(houses[:,4]),np.sin(houses[:,4])
    checked = 0
    minimum = np.inf
    for i,name in enumerate(names):
        if name not in SHOPS or name not in SOCKETS: continue
        assert set(SOCKETS[name])=={'keeper','customer'},name
        assert np.allclose(whd[i],SHOPS[name]),name
        for role,p in SOCKETS[name].items():
            # Check a standing character up to head height, excluding floor slabs.
            for lo,hi in SOLIDS[name]:
                if hi[1]<=p[1]+.08 or lo[1]>=p[1]+1.8: continue
                gap = np.maximum(np.maximum(lo-p,p-hi),0)
                clearance = np.hypot(gap[0],gap[2])
                minimum = min(minimum,clearance)
                assert clearance>=.39-1e-6,(name,role,lo,hi,clearance)
            point = houses[i,[1,3]]+np.array([c[i]*p[0]+s[i]*p[2],c[i]*p[2]-s[i]*p[0]])
            if role=='customer':
                rise = np.max(abs(ground(*(point+feet).T)-houses[i,2]))
                step = max(step,rise)
                assert rise<=.15,(name,point,'step',rise)
                u,v = point[0]-rx,point[1]-rz
                f = np.clip((u*vx+v*vz)/np.maximum(vx*vx+vz*vz,1e-9),0,1)
                margin = np.hypot(u-f*vx,v-f*vz)-bank
                rise = np.max(top[margin<.39]-houses[i,2],initial=0)
                step = max(step,rise)
                assert rise<=.15,(name,point,'kerb or steps',rise)
            dx,dz = (point-houses[:,[1,3]]).T
            front = np.array([{'cricket_ground':87,'round_dome':11,'red_temple':12.765}.get(k,FRONTS.get(k,0)) for k in names])
            blocked = (abs(dx*c-dz*s)<whd[:,0]/2+.39)&(abs(dx*s+dz*c-front+whd[:,1]/2)<whd[:,1]/2+.39)
            # The fort court stairs extend 1.5 m beyond its front.
            blocked |= (names=='fort_ruin')&(abs(houses[:,4])<.01)&(abs(dx)<2.89)&(dz>0)&(dz<1.89)
            blocked[i] = False
            assert not blocked.any(),(name,role,names[blocked])
            for k,x,y,z,yaw,size in props[np.linalg.norm(point-props[:,[1,3]],axis=1)<15]:
                prop = data['sorts'][int(k)]
                if prop not in looks:
                    assert prop not in trunks and prop not in fittings,prop
                    continue
                _,_,lo,hi = looks[prop]
                if prop in trunks:
                    hi = np.full(2,trunks[prop]/2)
                    lo = -hi
                a,b = np.cos(yaw),np.sin(yaw)
                local = np.array([[a,-b],[b,a]])@(point-[x,z])
                gap = np.maximum(np.maximum(lo*size-local,local-hi*size),0)
                assert np.linalg.norm(gap)>=.39-1e-6,(name,role,prop,point)
            for kind,bx,_,bz,angle,_,*span in data['boards']:
                if math.hypot(point[0]-bx,point[1]-bz)>15: continue
                half = {'HighwayGantry':span[0]/2 if span else 8,
                        'DistanceBoard':1.7,'SpeedBoard':1.15}.get(kind,0)
                for side in (-half,half):
                    pole = [bx+math.cos(angle)*side,bz-math.sin(angle)*side]
                    assert math.dist(pole,point)>.95,(name,role,kind)
            checked += 1
    assert checked==2*np.isin(names,list(SHOPS)).sum()
    print('Clear shop sockets',checked,'minimum model clearance',round(float(minimum),3),'maximum ground step',round(float(step),3))


def check_fittings():
    from collections import Counter
    from dressing import FITTINGS,TOLL_ROWS,TOLL_SPAN
    from streets import raw,houses
    props = raw[:6*data["things"]].reshape(-1,6)
    from markets import SHOPS
    highway = next(r for r,_ in roads if r['name']=='ring')
    toll = [q for q in data['boards'] if q[0]=='HighwayGantry' and q[5]==TOLL_ROWS]
    assert len(toll)==1 and toll[0][6]==TOLL_SPAN
    assert len(highway['trucks'])>=2
    groups = Counter(data['fittings'].values())
    business = Counter(data['kinds'][int(k)] for k,*_ in houses)
    for name in [*SHOPS,'mall']:
        assert groups[name]==business[name]*len(FITTINGS.get(name,[])),name
    assert groups['truck_bay']==len(highway['trucks'])*len(FITTINGS['truck_bay'])
    assert groups['toll_plaza']==len(FITTINGS['toll_plaza'])-1
    assert groups['bus_stop'] and groups['hoarding']
    # The outer traffic lanes pass the service windows at +/-6.7 m.
    _,x,y,z,angle,*_ = toll[0]
    c,t = np.cos(angle),np.sin(angle)
    for idx,key in data['fittings'].items():
        k,a,b,d,_,scale = props[int(idx)]
        if key!='toll_plaza': continue
        assert abs(y-b)<.02
        name = data['sorts'][int(k)]
        if name in ('HelpBooth','Cone','Barrier'):
            side = (a-x)*c-(d-z)*t
            assert min(abs(side-u) for u in (-6.7,0,6.7))>3.25
    print('Fittings',groups)


def check_markets():
    from markets import SHOPS
    from streets import houses,raw
    props = raw[:6*data["things"]].reshape(-1,6)
    from wayfinding import network
    lines = network(data)
    ring = lines['ring']
    stops = next(r['markets'] for r,_ in roads if r['name']=='ring')
    centres = [ring.s[i] for i,_,_ in stops]
    gaps = np.diff(centres+[ring.s[-1]+centres[0]])
    assert gaps.min()>=250 and gaps.max()<=400
    for i,side,shops in stops:
        assert len(shops)>=2
        assert not (set(range(i-5,i+6)) & (ring.excluded|ring.bridge))
        for j in range(i-3,i+4):
            pos = ring.p[j]+ring.n[j]*side*(ring.half+2.8)
            assert min(np.linalg.norm(props[:,[1,3]]-pos,axis=1))>2.3,(i,j)
    shops = []
    for k,x,_,z,yaw in houses:
        name = data['kinds'][int(k)]
        if name not in SHOPS: continue
        shops.append(name)
        face = np.array([np.sin(yaw),np.cos(yaw)])
        # Project the front wall onto the nearest segment, including curves.
        def nearest(r):
            d = np.diff(r.p,axis=0)
            offset = [x,z]-r.p[:-1]
            u = np.clip((offset*d).sum(1)/(d*d).sum(1),0,1)
            delta = u[:,None]*d-offset
            dist = np.linalg.norm(delta,axis=1)
            j = dist.argmin()
            return dist[j]-r.half,delta[j]@face/dist[j]
        gap,align = min(map(nearest,lines.values()))
        assert 4<=gap<=8 and align>.94,(name,x,z,gap,align)
        door = [x,z]+face
        loose = np.flatnonzero(np.linalg.norm(props[:,[1,3]]-door,axis=1)<1.25)
        assert all(str(j) in data['fittings'] for j in loose),(name,x,z)
    assert set(shops)==set(SHOPS)
    assert len(shops)==73
    print('Shops',len(shops),'ring stops',len(stops),'spacing',gaps.min(),gaps.max())


def check():
    issues=[]
    def require(ok,*error):
        if not ok: issues.append(error)
    paths={r['name']:np.array(r['line']).reshape(-1,5)[:,:3] for r,_ in roads}
    widths={r['name']:r['wide'] for r,_ in roads}
    links=set()
    angles=[]
    grades=[]
    tight={}
    shallow=[]
    for node in data['junctions']:
        centre=np.array(node['pos'])
        arms=[]
        polygon=np.vstack([np.array(arc).reshape(-1,4)[:,:2] for arc in node['arcs']])
        a=polygon
        b=np.roll(a,1,axis=0)
        def cross(x,y): return x[...,0]*y[...,1]-x[...,1]*y[...,0]
        if node['radius']>=12:
            edge=b-a
            t=np.clip(((centre-a)*edge).sum(1)/(edge*edge).sum(1),0,1)
            gap=min(np.linalg.norm(a+t[:,None]*edge-centre,axis=1))-node['radius']*.4
            require(gap>=5,'narrow roundabout',centre,gap)
        side=cross(b-a,a[:,None]-a)
        hit=side*np.roll(side,1,axis=0)<-1e-7
        require(not (hit&hit.T).any(),'crossed corner',centre)
        for name,i,sign in node['arms']:
            p=paths[name]
            require(abs(p[i,1]-node['y'])<.001,'step',name,i)
            # Each trimmed ribbon must meet both ends of its kerb opening.
            t=(p[i+1]-p[i-1])[[0,2]]
            offset=np.array([-t[1],t[0]])*road_half(name,p[i,[0,2]],widths[name])/np.linalg.norm(t)
            for edge in (-offset,offset):
                miss=np.linalg.norm(polygon-p[i,[0,2]]-edge,axis=1).min()
                require(miss<.005,'gap at mouth',name,i,miss)
            j=np.linalg.norm(p[:,[0,2]]-centre,axis=1).argmin()
            if name=='ring' and j in (0,len(p)-1):
                direct=p[1]-p[-2]
            else:
                direct=p[min(j+1,len(p)-1)]-p[max(j-1,0)]
            if j<2 or j>=len(p)-2: links.add((name,0 if j<2 else -1))
            direction=sign*direct[[0,2]]
            arms.append((name,direction/np.linalg.norm(direction)))
        for (n,u),(m,v) in combinations(arms,2):
            angle=np.degrees(np.arccos(np.clip(u@v,-1,1)))
            if n==m or angle>155: continue
            angles.append(angle)
            require(70<=angle<=110,'angle',n,m,round(angle,2))
    for n,p in paths.items():
        line=p[:,[0,2]]
        run=length(line)
        slope=(abs(np.diff(p[:,1]))/np.diff(run)).max()
        grades.append(slope)
        require(slope<=(.14 if n=='fort_road' else .10),'grade',n,slope)
        if n=='ring':
            require(np.allclose(p[0],p[-1]),'open loop')
            line=np.vstack((line,line[1]))
        else:
            for end in (0,-1): require((n,end) in links,'loose',n,end)
        r=radii(line)
        tight[radius(n)]=min(tight.get(radius(n),np.inf),min(r))
        require(min(r)>=radius(n),'curvature',n,min(r),r.argmin())
        d=np.diff(line,axis=0)
        require(np.all((d[1:]*d[:-1]).sum(1)>0),'kink',n)
        for i in range(len(run)):
            j=run.searchsorted(run[i]+120)
            if j>=len(run) or (np.max(abs(line[i:j]),1)<=154).any(): continue
            delta=line[j]-line[i]
            drift=max(abs((line[i:j]-line[i])@[-delta[1],delta[0]]))/np.linalg.norm(delta)
            shallow.append(drift)
            require(drift>.15,'straight',n,i)
    print('Junctions',len(data['junctions']),'angles',min(angles),max(angles),'minimum radii',tight,'max grade',max(grades),'least departure',min(shallow))
    print('Issues',len(issues),issues[:15])
    assert not issues
if __name__=='__main__':
    check()
    from wayfinding import audit
    from streets import props
    missing,failures = audit(data,props)
    assert not missing and not failures
    check_markets()
    check_main_road()
    check_counters()
    check_fittings()
    check_lanes()
    check_shore_and_airport()
    check_walks()
    check_details()
