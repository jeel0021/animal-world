"""Inspect the exported island, using the same triangles and start block as the game.
Run after island.py with the bundled Python. Pictures go in tmp/.
"""
from pathlib import Path
import json
import subprocess
from collections import Counter
import numpy as np
from layout import METRES_PER_PIXEL, pixels, world

root = Path('assets/island')
data = json.loads((root/'island.json').read_text())
w, h = data['size']
x0, z0 = data['origin']
step = data['step']
sea, lake = data['sea'], data['lake']
raw = (root/'ground.bin').read_bytes()
a = np.frombuffer(raw, '<f4', w*h).reshape(h, w).copy()
material = np.frombuffer(raw, 'u1', w*h, w*h*4).reshape(h, w)
gz, gx = np.mgrid[:h, :w]*step
gx += x0
gz += z0
if not data.get("old_city_terrain"):
    a[(abs(gx) <= 150) & (abs(gz) <= 150)] = 0
water = np.where(material > 127, lake, sea)
houses = np.fromfile(root/'things.bin', '<f4', offset=data['things']*24).reshape(-1, 5)
assert len(houses) == data['houses']
kind = np.array(data['kinds'])[houses[:, 0].astype(int)]
width, depth, high = np.array([data['sizes'][k] for k in kind]).T
_, x, y, z, yaw = houses.T
co, si = np.cos(yaw), np.sin(yaw)
front = np.select([kind == 'round_dome', kind == 'red_temple'], [11, 12.765], default=np.where(kind=="cricket_ground",87.,0.))
from markets import FRONTS
for name,offset in FRONTS.items(): front[kind==name] = offset
cx, cz = x+si*(front-depth/2), z+co*(front-depth/2)
u, v = np.array([-1, 1, 1, -1])[:, None]*width/2, np.array([-1, -1, 1, 1])[:, None]*depth/2
xx, zz = cx+u*co+v*si, cz-u*si+v*co

def ground(x, z):
    u, v = np.clip((x-x0)/step, 0, w-1.001), np.clip((z-z0)/step, 0, h-1.001)
    i, j = u.astype(int), v.astype(int)
    u, v = u-i, v-j
    p, q, r, t = a[j,i], a[j,i+1], a[j+1,i], a[j+1,i+1]
    return np.where(u+v < 1, p+(q-p)*u+(r-p)*v, t+(r-t)*(1-u)+(q-t)*(1-v))

def inspect():
    grades = {}
    for road in data['roads']:
        p = np.array(road['line']).reshape(-1, 5)
        grades[road['name']] = np.max(abs(np.diff(p[:, 1]))/np.linalg.norm(np.diff(p[:, [0,2]], axis=0), axis=1))
    bad = [k for k, g in grades.items() if g > .12]
    steepest = max(grades, key=grades.get)
    print(f'Steepest road {steepest} {100*grades[steepest]:.3f}%, fort {100*grades["fort_road"]:.3f}%, over limit {len(bad)}', bad)
    assert not bad
    # Boats, dam sections and piers are designed to be in the water. The
    # pitch has a central pivot and its floor sits on the stadium platform.
    buildings = ~np.isin(kind, ['tug_boat','cargo_ship','fish_pier','dam','cricket_ground'])
    terrace = np.char.startswith(kind,'terrace_')
    regular = buildings & ~terrace
    floor = ground(xx, zz)
    assert np.all((y-floor.min(0))[terrace]<8), 'terrace plinth exceeds 8 m'
    assert np.all((floor.max(0)-y)[terrace]<.03), 'terrain above terrace sill'
    print('Tallest exposed terrace plinth',round(float((y-floor.min(0))[terrace].max()),2))
    wet = water[np.rint((zz-z0)/step).astype(int), np.rint((xx-x0)/step).astype(int)]
    for label, error in [('Floating', y-floor.min(0) > .001), ('Sunk', floor.max(0)-y > .001), ('In water', (floor < wet).any(0))]:
        ids = np.flatnonzero((buildings if label=='In water' else regular) & error)
        print(label, len(ids), Counter(kind[ids].tolist()), 'examples', ids[:12])
        assert not len(ids)
    # Sample interiors as well as corners. The circular pitch has a centre pivot.
    for u in np.linspace(-.5,.5,21):
        for v in np.linspace(-.5,.5,21):
            px,pz = cx+u*width*co+v*depth*si, cz-u*width*si+v*depth*co
            assert abs(ground(px,pz)-y)[regular].max()<.001
            assert (ground(px,pz)-y)[terrace].max()<.03
    pitch = kind=='cricket_ground'
    assert np.allclose(y[pitch],y[kind=='stadium'])
    assert abs(ground(cx[pitch],cz[pitch])-y[pitch]).max()<.001
    # Separating axes on oriented footprints. Adjacent sections of one
    # structure intentionally interlock, including towers along the wall.
    groups = [('fort_gate','fort_tower','fort_wall','fort_wall_broken'), ('city_wall','city_gate','city_wall_tower'),
              ('stadium',), ('sea_wall',), ('terminal','jet_bridge','airliner')]
    group = {k: i for i, names in enumerate(groups) for k in names}
    overlaps = []
    reach = np.hypot(width, depth)/2
    for i in np.flatnonzero(buildings):
        dx, dz = cx-cx[i], cz-cz[i]
        close = np.flatnonzero(buildings[:i] & (dx[:i]**2+dz[:i]**2 < (reach[i]+reach[:i])**2))
        for j in close:
            if kind[i] in group and group[kind[i]] == group.get(kind[j]): continue
            c, s = abs(co[i]*co[j]+si[i]*si[j]), abs(co[i]*si[j]-si[i]*co[j])
            if all(abs(dx[j]*co[k]-dz[j]*si[k]) < (width[k]+width[m]*c+depth[m]*s)/2-.02 and
                   abs(dx[j]*si[k]+dz[j]*co[k]) < (depth[k]+width[m]*s+depth[m]*c)/2-.02 for k,m in ((i,j),(j,i))):
                overlaps.append((int(i),int(j)))
    print('Crossing buildings', len(overlaps), [(i,str(kind[i]),j,str(kind[j])) for i,j in overlaps[:16]])
    assert not overlaps
    print('Buildings', len(houses), 'objects', data['things'], 'peak', round(float(a.max()),1))
    for name, px, pz, radius, tx, tz in data['places']:
        region = (gx-px)**2+(gz-pz)**2 < radius**2
        q = a[region & (a > water)]
        print(name, '%.1f..%.1f m, road arrival %.1f m' % (q.min(), q.max(), ground(tx,tz)))

def save(name, img):
    rows, cols = img.shape[:2]
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{cols}x{rows}',
                    '-i','-','-frames:v','1','-q:v','2',f'tmp/{name}.jpg'], input=np.clip(img,0,255).astype('u1').tobytes(), check=True)

def routes():
    """Connect the sampled decks where their widths meet at the same elevation."""
    network = []
    for road in data['roads']:
        p = np.array(road['line']).reshape(-1, 5)
        network.append((p[:,:3], road['wide']/2))
    reached = {i for i,(p,_) in enumerate(network) if np.any((abs(p[:,0])<150)&(abs(p[:,2])<150))}
    visited = set()
    while reached-visited:
        i = (reached-visited).pop()
        visited.add(i)
        line, radius = network[i]
        for j,(other, r) in enumerate(network):
            if j in reached: continue
            lo, hi = other.min(0)-radius-r, other.max(0)+radius+r
            q = line[((line>=lo)&(line<=hi)).all(1)]
            if not len(q): continue
            dx, dy, dz = (q[:,None,:]-other[None,:,:]).transpose(2,0,1)
            if np.any((dx*dx+dz*dz < (radius+r)**2)&(abs(dy)<.4)):
                reached.add(j)
    # An arrival can also be reached on foot across dry land, for
    # example between the airport access road and the apron. Exclude
    # building footprints and steps above a 1 in 3 walking gradient.
    dry = a > water
    for k in range(len(kind)):
        r = np.hypot(width[k], depth[k])*.5
        part = np.s_[max(0,int((cz[k]-r-z0)/step)):int((cz[k]+r-z0)/step)+1,
                     max(0,int((cx[k]-r-x0)/step)):int((cx[k]+r-x0)/step)+1]
        dx, dz = gx[part]-cx[k], gz[part]-cz[k]
        dry[part] &= (abs(dx*co[k]-dz*si[k]) > width[k]/2) | (abs(dx*si[k]+dz*co[k]) > depth[k]/2)
    access = np.zeros_like(dry)
    for k in reached:
        line, _ = network[k]
        access[np.rint((line[:,2]-z0)/step).astype(int), np.rint((line[:,0]-x0)/step).astype(int)] = True
    def reachable(j, i):
        todo, seen = [(j,i)], {(j,i)}
        while todo:
            y, x = todo.pop()
            if access[y,x]: return True
            for u,v in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if (u,v) not in seen and dry[u,v] and abs(a[y,x]-a[u,v]) <= step/3:
                    seen.add((u,v))
                    todo.append((u,v))
        return False
    stops = []
    for name, _, _, _, tx, tz in data['places']:
        j, i = round((tz-z0)/step), round((tx-x0)/step)
        if ground(tx,tz) <= water[j,i] or not reachable(j,i):
            stops.append(name)
    print('Wet or disconnected arrivals', len(stops), stops)

    assert not stops

def check_cascade():
    chain = []
    widths = []
    for strip in data['rivers']:
        points = np.array(strip['line']).reshape(-1,3)
        if chain and not np.array_equal(chain[-1][-1],points[0]): break
        chain.append(points if not chain else points[1:])
        widths.append(strip['wide'])
    x,y,z = np.concatenate(chain).T
    assert np.all(ground(x,z)<y) and np.all(np.diff(y)<=0)
    steep = -np.diff(y)>.5*np.hypot(np.diff(x),np.diff(z))
    assert np.sum(np.diff(steep.astype(int))==1)==3
    assert np.sum(np.diff((np.array(widths)>24).astype(int))==1)==3
    print('Three drops and three pools, centre line above the bed')


def check_old_city_roofs():
    centre_x, centre_z = world((487,683))
    radius = 128*METRES_PER_PIXEL-30
    z, x = np.mgrid[-radius:radius:.5,-radius:radius:.5]+.25
    circle = x*x+z*z<radius*radius
    covered = np.zeros_like(circle)
    for i in np.flatnonzero(np.hypot(cx-centre_x,cz-centre_z)<radius+30):
        if kind[i]=='city_wall': continue
        dx, dz = x+centre_x-cx[i], z+centre_z-cz[i]
        covered |= (abs(dx*co[i]-dz*si[i])<width[i]/2)&(abs(dx*si[i]+dz*co[i])<depth[i]/2)
    # The hand-built square and bazaar use the same front-wall pivots.
    import re
    source = Path('world/old_city.gd').read_text()
    def value(key):
        return json.loads(source.split(key+' := ')[1].splitlines()[0].split('#')[0])
    widths = value('HOUSES')
    for a,b,direction,facing,names in re.findall(
            r'_row\(Vector3\(([-.0-9]+), 0.0, ([-.0-9]+)\), Vector3.(\w+), (\w+), (.*)\)',source):
        a,b = float(a),float(b)
        axis = (1,0) if direction=='RIGHT' else (0,-1)
        angle = ('SOUTH','EAST','NORTH','WEST').index(facing)*np.pi/2
        c,t = np.cos(angle),np.sin(angle)
        for model in json.loads(names) if names.startswith('[') else value(names):
            w = widths[model]
            d = data['sizes'][model.split('/')[0]][1]
            dx,dz = x+centre_x-a-axis[0]*w/2,z+centre_z-b-axis[1]*w/2
            covered |= (abs(dx*c-dz*t)<w/2)&(dx*t+dz*c<0)&(dx*t+dz*c>-d)
            a += axis[0]*(w+.12)
            b += axis[1]*(w+.12)
    share = (covered&circle).sum()/circle.sum()
    print(f'Old City roof footprint {share:.1%} inside the wall')
    assert share>=.60


def check_city_lanes():
    from quarters import COURT_ENDS, authored_footprints, unpack_walk, unpack_widths
    lanes = [unpack_walk(row) for row in data['city_walks']]
    stepped = 0
    extent = []
    sectors = Counter()
    samples = []
    authored = np.array(authored_footprints(data['sizes']))
    for index,vertices in enumerate(lanes):
        assert len(vertices)>3
        sectors[tuple(vertices[0]>[40,-20])] += 1
        sides = unpack_widths(data['city_widths'][index])
        lengths = np.linalg.norm(np.diff(vertices,axis=0),axis=1)
        if index<4:
            assert lengths.sum()>135,(index,lengths.sum())
        parts = [np.linspace(a,b,max(2,int(np.linalg.norm(b-a)*4)))
                 for a,b in zip(vertices[:-1],vertices[1:])]
        points = np.vstack(parts)
        samples.append(points)
        dx,dz = points[:,0,None]-cx,points[:,1,None]-cz
        gap = np.hypot(np.maximum(abs(dx*co-dz*si)-width/2,0),
                       np.maximum(abs(dx*si+dz*co)-depth/2,0))
        edge = np.concatenate([np.linspace(a,b,len(part)) for a,b,part in zip(sides[:-1],sides[1:],parts)])
        clear = gap.min(1)
        px,pz,wide,deep,angle = authored.T
        dx,dz = points[:,0,None]-px, points[:,1,None]-pz
        u,v = dx*np.cos(angle)-dz*np.sin(angle), dx*np.sin(angle)+dz*np.cos(angle)
        authored_gap = np.hypot(np.maximum(abs(u)-wide/2,0),np.maximum(np.maximum(v,-v-deep),0))
        assert np.minimum(clear,authored_gap.min(1)).min()>=.48,index
        assert np.min(np.minimum(clear,authored_gap.min(1))-edge)>=-.11,(index,np.min(clear-edge))
        height = ground(*vertices.T)
        slope = abs(np.diff(height))/lengths
        stepped += bool((slope>.145).any())
        extent.append(np.ptp(height))
        if index in COURT_ENDS:
            assert gap[-1].min()>=2.70,(index,vertices[-1],gap[-1].min())
    assert stepped>=6 and len(sectors)==4,(stepped,sectors)

    # The main streets include pavements beside the asphalt.
    roads = [np.array(r['line']).reshape(-1,5)[:,[0,2]] for r in data['roads']
             if r['name'] in ('north_south','west_east','old_city_north','old_city_south')]
    reached = np.vstack(roads)
    pending = samples.copy()
    while pending:
        more = []
        for route in pending:
            low,high = route.min(0)-7,route.max(0)+7
            local = reached[((reached>=low)&(reached<=high)).all(1)]
            if len(local) and (np.sum((route[:,None]-local)**2,axis=2)<7**2).any():
                reached = np.vstack((reached,route))
            else:
                more.append(route)
        assert len(more)<len(pending),[p[0] for p in more]
        pending = more

    centre = world((487,683))
    pz,px = np.mgrid[-220:221:2,-220:221:2]+centre[:,None,None][::-1]
    park = (px>=-70)&(px<=25)&(pz>=-15)&(pz<=70)
    inside = np.hypot(px-centre[0],pz-centre[1])<220
    nearest = np.full(px.shape,np.inf)
    for p,q in reached:
        nearest = np.minimum(nearest,(px-p)**2+(pz-q)**2)
    distance = np.sqrt(nearest[inside&~park])
    coverage, worst = (distance<=25).mean(),distance.max()
    print('Old City lanes',len(lanes),'with treads',stepped,'tallest climb',round(max(extent),2))
    print(f'Old City path reach {coverage:.2%} within 25 m, worst {worst:.2f} m')
    assert coverage>=.95 and worst<=35,(coverage,worst)
    assert abs(ground(px[park],pz[park])).max()<.001
    # The authored square keeps its own surfaces, obstacles and courses.
    park_crossings = [(i,p) for i,path in enumerate(lanes) for p in path
                      if -70<p[0]<25 and -15<p[1]<70]
    assert not park_crossings,park_crossings[:8]
    source = Path('world/stunt_park.gd').read_text()
    import re
    circuits = np.full(px[park].shape,np.inf)
    for name in ('PARKOUR','STUNT_LOOP'):
        rows = source.split(f'const {name} := [')[1].split(']')[0]
        route = np.array(re.findall(r'Vector3\(([-.\d]+), ([-.\d]+), ([-.\d]+)\)',rows),float)[:,[0,2]]
        for a,b in zip(route[:-1],route[1:]):
            for p,q in np.linspace(a,b,max(2,int(np.linalg.norm(b-a)*2))):
                circuits = np.minimum(circuits,(px[park]-p)**2+(pz[park]-q)**2)
    print(f'Practice square, maximum distance to its authored circuits {np.sqrt(circuits).max():.2f} m')


def check_turned_bays():
    import re
    source = Path('world/island.gd').read_text()
    turn = re.search(r'shape = shape\.translated_local\(Vector3\(([-.\d]+), 0, ([-.\d]+)\)\)'
                     r'\.rotated_local\(Vector3\.UP, PI \* \.5\)',source)
    assert turn
    # The normalized unit bay occupies x [-.5,.5], z [-1,0].
    # Turning the visible mesh must preserve its reserved footprint.
    corners = np.array([(u,v) for u in (-.5,.5) for v in (-1,0)])
    turned = corners[:,::-1]*[1,-1]+np.array(turn.groups(),float)
    assert np.allclose(turned.min(0),corners.min(0))
    assert np.allclose(turned.max(0),corners.max(0))


def check_terrace_fronts():
    import re
    from quarters import unpack_walk
    points = np.vstack([unpack_walk(lane) for lane in data['city_walks']])
    fronts = 0
    for i in np.flatnonzero(np.char.startswith(kind,'terrace_')):
        dx,dz = (points-[cx[i],cz[i]]).T
        u,v = dx*co[i]-dz*si[i],dx*si[i]+dz*co[i]
        for across,along,wide,deep in ((u,v,width[i],depth[i]),(v,u,depth[i],width[i])):
            for side in (-1,1):
                gap = across*side-wide/2
                fronts += bool(((abs(along)<deep/2)&(gap>=0)&(gap<5)).any())
    source = Path('world/island.gd').read_text()
    facade = source.split('func _terrace_facade(')[1].split('\n\n')[0]
    assert 'atlas[j] = _terrace_facade(vertices[j], face, 6.02)' in source
    assert 'backing_uv[j] = _terrace_facade(backing_vertices[j], normal, 6.02)' in source
    left_a,left_b,right_a,right_b = [tuple(map(int,m)) for m in re.findall(r'Vector2\((\d+), (\d+)\)',facade)]
    art = subprocess.check_output(['ffmpeg','-v','error','-i','assets/far_houses/FarHouses.webp',
                                   '-f','rawvideo','-pix_fmt','gray','-'])
    atlas = np.frombuffer(art,'u1').reshape(2048,2048)
    # Both projected facades contain a dark, framed opening. A flat
    # plaster sample would have neither the centre shadow nor its range.
    for (x,z),(end_x,end_z) in ((left_a,right_a),(left_b,right_b)):
        patch = atlas[z:end_z,x:end_x]
        assert np.percentile(patch,15)+35<np.percentile(patch,85)
        assert (patch<96).mean()>.08
    print(f'Lane-facing terrace walls {fronts}, blank materials 0')


def check_export():
    check_old_city_roofs()
    check_city_lanes()
    check_turned_bays()
    check_terrace_fronts()
    check_cascade()
    props = np.fromfile(root/'things.bin','<f4',count=data['things']*6).reshape(-1,6)
    total = sum(f.stat().st_size for f in [*root.glob('*.bin'), root/'island.json'])
    assert total < 3_000_000 and len(houses)<=1600
    assert 250%step == (w-1)*step%250 == (h-1)*step%250 == 0
    assert (root/'cover.bin').stat().st_size == 4*((w-1)//5+1)*((h-1)//5+1)
    assert len(raw)==5*w*h
    def bound(items,radius):
        # Each centre rounds by at most half the grid diagonal.
        counts = np.zeros_like(gx)
        radius += step/np.sqrt(2)
        n = int(radius/step)+2
        for px,pz in items[:,[1,3]].astype(float):
            i,j = round((px-x0)/step), round((pz-z0)/step)
            part = np.s_[max(0,j-n):j+n+1,max(0,i-n):i+n+1]
            counts[part] += (gx[part]-px)**2+(gz[part]-pz)**2 <= radius**2
        return counts.max()
    buildings, plants = bound(houses,150), bound(props,85)
    print(f'{total} bytes, circle upper bounds {buildings} buildings and {plants} objects')
    assert plants<=900 and (props[:,0]<data['sorts'].index('StoneLion')).sum()<=24000
    assert len(data['places'])==21
    pins = [[name,*map(round,pixels(tx,tz))] for name,_,_,_,tx,tz in data['places']]
    assert dict(metresPerPixel=METRES_PER_PIXEL,places=pins)==json.loads(Path('app/src/places.json').read_text())
    assert {'mahal','fort_gate','fort_tower','terminal','port_crane','dam','stadium','cricket_ground','lighthouse','control_tower'} <= set(kind)
    assert sum(kind=='stadium')==31 and sum(kind=='city_gate')==4
    # Every bay except the south entrance faces the centre from the same radius.
    stands, pitch = kind=='stadium', kind=='cricket_ground'
    angles = np.arange(1,32)*np.pi/16
    assert np.allclose(np.sort(yaw[stands] % (2*np.pi)), angles)
    assert np.allclose(x[stands]-102*si[stands], x[pitch])
    assert np.allclose(z[stands]-102*co[stands], z[pitch])
    assert 'runway' in {r['name'] for r in data['roads']}
    def clearance(px,pz):
        dx,dz = px-cx,pz-cz
        gap = np.hypot(np.maximum(abs(dx*co-dz*si)-width/2,0),np.maximum(abs(dx*si+dz*co)-depth/2,0))
        return np.where(kind=='cricket_ground',np.hypot(dx,dz)-87,gap)
    from details import FIELD, COAST, PLANTS, FACADES
    names = np.array(data['sorts'])[props[:,0].astype(int)]
    from quarters import COURTS, TREE_TRUNK_RADIUS, lane_clearance
    path,clear_width = lane_clearance(data['city_walks'])
    trunk = np.isin(names,list(TREE_TRUNK_RADIUS))
    local = np.hypot(props[:,1]-32,props[:,3]+23)<231
    for a,b in COURTS[:4]:
        crowns = trunk & (np.hypot(props[:,1]-a,props[:,3]-b)<9)
        assert 2<=crowns.sum()<=4,(a,b,crowns.sum())
    for idx in np.flatnonzero(local & (trunk | (names=='CycleRickshaw'))):
        _,px,_,pz,_,scale = props[idx]
        margin = TREE_TRUNK_RADIUS.get(names[idx],1.5)*scale
        assert np.all(np.linalg.norm(path-[px,pz],axis=1)>=clear_width+margin-.001),(names[idx],px,pz)
    fields = np.flatnonzero(np.isin(names,list(FIELD)+list(set(COAST)-{'SeaRailing'})))
    errs = []
    for idx in fields:
        k,px,py,pz,angle,_ = props[idx]
        name = names[idx]
        w_,d_ = (FIELD|COAST)[name]
        dx,dz = data['tilt'].get(str(idx),(0.,0.)) if name=='LotusPads' else data['tilt'][str(idx)]
        u = np.array([1,dx,0])
        u /= np.linalg.norm(u)
        n = np.array([-dx,1,-dz])
        v = np.cross(u,n/np.linalg.norm(n))
        off = np.array([a*w_*u/2+b*d_*v/2 for a in (-1,1) for b in (-1,1)])
        i,j = np.cos(angle),np.sin(angle)
        a,b = px+off[:,0]*i+off[:,2]*j,pz-off[:,0]*j+off[:,2]*i
        if name=='LotusPads':
            assert (ground(a,b)<py).all()
        else:
            errs.append(max(abs(ground(a,b)-py-off[:,1])))
    assert max(errs)<.005,max(errs)
    for part in np.array_split(fields,20):
        px,pz = props[part][:,[1,3]].T
        assert clearance(px[:,None],pz[:,None]).min()>1
        assert np.hypot(px[:,None]-x-2*si,pz[:,None]-z-2*co).min()>2
    assert (np.isin(names,list(PLANTS))|(props[:,0]<19)).sum()<=24000
    walls = {name for choices in FACADES.values() for name,*_ in choices}
    walls.update(('BalconyWash','WireBundle','DrainPipe','FlowerBasket','ShopAwning',
                  'HangingSign','WallLamp','AirUnit'))
    ids = np.flatnonzero(np.isin(names,list(walls)))
    terrace = np.char.startswith(kind,'terrace_')
    for idx in ids:
        _,px,py,pz,angle,_ = props[idx]
        candidates = np.flatnonzero((abs(yaw-angle)<.001)&(np.hypot(x-px,z-pz)<width/2+1))
        authored = any(np.hypot(x[j]+u*co[j]+v*si[j]-px,z[j]-u*si[j]+v*co[j]-pz)<.001
                       and abs(py-(y[j]+h if h else ground(px,pz)))<.001
                       for j in candidates for name,u,h,v in FACADES.get(kind[j],[]) if name==names[idx])
        if authored:
            continue
        dx,dz = px-x,pz-z
        u,v = dx*co-dz*si,dx*si+dz*co-front
        turn = angle-yaw
        side = (abs(abs(u)-width/2-.015)<.002)&(v>-depth+.3)&(v<-.3)
        side &= abs(np.sin(turn)-np.sign(u))<.0002
        end = (abs(v-.015)<.002)&(abs(np.cos(turn)-1)<.0002)
        end |= (abs(v+depth+.015)<.002)&(abs(np.cos(turn)+1)<.0002)
        end &= abs(u)<width/2-.4
        rise = .1 if names[idx]=='DrainPipe' else 2.3
        assert np.any(terrace & (side|end) & (abs(py-y-rise)<.002)),(names[idx],px,pz)
    rails = props[names=='SeaRailing']
    rails = rails[rails[:,3].argsort()]
    length = np.linalg.norm(np.diff(rails[:,1:4],axis=0),axis=1)
    assert ((abs(length-2)<.03)|(length>5)).all()
    print('Fixtures',len(ids),'ground placements',len(fields),'max corner error',max(errs),'railing runs',1+(length>5).sum())
    for name,_,_,_,px,pz in data['places']:
        assert clearance(px,pz).min()>4 and np.hypot(props[:,1]-px,props[:,3]-pz).min()>4,name
    for node in data['junctions']:
        outline = np.vstack([np.array(arc).reshape(-1,4)[:,:2] for arc in node['arcs']])
        # Sample each corner and its approach to the shared centre.
        samples = np.linspace(node['pos'],outline,25).reshape(-1,2)
        assert (ground(*samples.T)-node['y']).max()<=.01,node['pos']
        assert clearance(*outline.T[:,:,None]).min()>.25,node['pos']
    for px,pz,_,r in data['rounds']:
        assert clearance(px,pz).min()>(r*.4+5.6 if max(abs(px),abs(pz))<150 else r),(px,pz)
    for road in data['roads']:
        name = road['name']
        p = np.array(road['line']).reshape(-1,5)
        if name in ('north_south','west_east'):
            assert np.any((p[:,:3]==[40,0,-20]).all(1))
            axis = 0 if name=='north_south' else 2
            join = abs(p[:,2-axis])<=154
            assert np.all(p[join,axis]==(40 if axis==0 else -20)) and not p[join,1].any()
        # Sample the width of the deck to catch raised plot edges.
        tx,tz = np.gradient(p[:,[0,2]],axis=0).T
        off = np.linspace(-.5,.5,7)[:,None]*road['wide']/np.hypot(tx,tz)
        exposed = ground(p[:,0]+off*tz,p[:,2]-off*tx)-p[:,1]
        exposed[:,road['skip']] = 0
        assert exposed.max()<=.01,name
        # At 0.5 m spacing, a 0.25 m margin covers the entire segment.
        run = np.r_[0.,np.linalg.norm(np.diff(p[:,[0,2]],axis=0),axis=1).cumsum()]
        at = np.linspace(0,run[-1],int(np.ceil(run[-1]*2))+1)
        gap = np.full(len(kind),np.inf)
        for part in np.array_split(at,1+len(at)//256):
            px,pz = [np.interp(part,run,p[:,i])[:,None] for i in (0,2)]
            gap = np.minimum(gap,clearance(px,pz).min(0))
        # Only the approach through the arch can enter a gate footprint.
        gate = {'fort_road':'fort_gate','north_south':'city_gate','west_east':'city_gate'}.get(name,'')
        blocked = (gap<road['wide']/2+.25)&(kind!=gate)
        assert not blocked.any(),(name,kind[blocked])
    print('Landmarks, start joins, road clearance and arrivals passed')


inspect()
routes()
check_export()

def photo():
    rgb = subprocess.run(['ffmpeg','-v','error','-i','concept/map/island_map.webp','-pix_fmt','rgb24',
                          '-f','rawvideo','-'], capture_output=True, check=True).stdout
    return np.frombuffer(rgb, 'u1').reshape(1536,1024,3)

reference = photo()
# Invert the picture-to-world transform, including the off-centre start block.
j, i = np.mgrid[:1536,:1024]
X, Z = world(np.stack([i,j],-1)).transpose(2,0,1)
elevation = ground(X, Z)
wet = water[np.rint((Z-z0)/step).astype(int).clip(0,h-1), np.rint((X-x0)/step).astype(int).clip(0,w-1)]
def light(grid, spacing):
    dz, dx = np.gradient(grid, spacing)
    return np.clip(.28+(.73+.84*dx+.89*dz)/np.sqrt(1+1.8*(dx**2+dz**2)), .36, 1.34)

tone = np.clip(elevation/130,0,1)[...,None]
rgb = ((1-tone)*[146,168,100]+tone*[217,203,177])*light(elevation,METRES_PER_PIXEL)[...,None]
rgb[np.floor(elevation/10)!=np.floor(np.roll(elevation,1,0)/10)] *= .8
rgb[elevation <= wet] = [35,98,150]
save('shade', np.hstack((rgb, reference)))

def view(name, px, pz, span, exaggeration):
    """Orthographic view from the south. Keep the nearest row for each
    projected pixel, then depth-test the plain building sides and roofs."""
    cols, rows = 1280, 760
    span *= METRES_PER_PIXEL/3
    scale = cols/span
    left, mid = world((px,pz))-[span/2,0]
    X = left+np.arange(cols)/scale
    Z = mid+(np.arange(-rows,rows*2)-rows*.58)/(.59*scale)
    ground_y = ground(X[None,:], Z[:,None])
    types = material[np.clip(np.rint((Z-z0)/step).astype(int),0,h-1)[:,None],
                     np.clip(np.rint((X-x0)/step).astype(int),0,w-1)[None,:]]
    surface = np.maximum(ground_y, np.where(types>127, lake, sea))
    palette = np.array([[126,155,75],[226,197,137],[59,113,61],[112,94,65],[141,136,122],
        [109,129,76],[165,143,103],[134,103,72],[84,87,82],[161,158,148],[177,130,93],
        [155,145,130],[198,175,80],[90,135,67],[109,159,68],[64,113,90]],'f')
    colors = palette[types & 127]
    colors[ground_y <= surface-1e-4] = [39,113,155]
    dz, dx = np.gradient(surface, 1/(.59*scale), 1/scale)
    colors *= np.clip(.25+(.76+dx+dz)/np.sqrt(1+2*(dx**2+dz**2)),.35,1.36)[...,None]
    for line in data['rivers']+data['roads']:
        road = 'name' in line
        points = np.array(line['line']).reshape(-1,5 if road else 3)
        radius = line['wide']/2
        for x1,y1,z1 in points[:,:3]:
            if not (left-radius < x1 < left+span+radius and Z[0] < z1 < Z[-1]): continue
            u = np.searchsorted(X,[x1-radius,x1+radius])
            v = np.searchsorted(Z,[z1-radius,z1+radius])
            part = np.s_[v[0]:v[1],u[0]:u[1]]
            mask = (X[u[0]:u[1]]-x1)**2+(Z[v[0]:v[1],None]-z1)**2 <= radius**2
            mask &= surface[part] <= y1+.3
            surface[part][mask] = np.maximum(surface[part][mask],y1)
            colors[part][mask] = [230,191,131] if road else [66,164,201]
    for x1, z1, y1, radius in data['rounds']:
        if not (left-radius < x1 < left+span+radius and Z[0] < z1 < Z[-1]): continue
        dist = np.hypot(X[None,:]-x1,Z[:,None]-z1)
        surface[dist<=radius] = y1+.14
        colors[dist<=radius] = [230,191,131]
        colors[dist<=radius*.4] = [198,178,155]
        surface[dist<=radius*.4] = y1+.55
        colors[dist<=radius*.4-.4] = [98,138,57]
    # Plot crowns from the exported positions. Clip work to the visible strip
    # and depth-test each crown against both the ground and its neighbours.
    props = np.fromfile(root/'things.bin', '<f4', count=data['things']*6).reshape(-1,6)
    visible = (props[:,1]>left-6)&(props[:,1]<left+span+6)&(abs(props[:,3]-mid)<span*.85)
    for index, x1, y1, z1, _, size in props[visible]:
        item = data['sorts'][int(index)]
        if item in ('SeaRock','Boulder','CliffTall','CliffWide'): continue
        tree = index < 8
        radius = size*(3.7 if tree else .9)
        peak = size*(10 if tree else 1.55)
        tint = [48,99,43] if tree else [80,131,53]
        if item in ('RoundBush','StoneLion'):
            radius,peak,tint = (.78,1.6,[51,102,36]) if item=='RoundBush' else (.55,2,[228,208,159])
        a,b = np.searchsorted(X,[x1-radius,x1+radius])
        c,e = np.searchsorted(Z,[z1-radius,z1+radius])
        if a==b or c==e: continue
        part = np.s_[c:e,a:b]
        crown = 1-((X[None,a:b]-x1)/radius)**2-((Z[c:e,None]-z1)/radius)**2
        top = y1+peak*(.65+.35*crown)
        mask = (crown>0)&(top>surface[part])
        surface[part][mask] = top[mask]
        colors[part][mask] = (.84+.35*crown[mask,None])*tint
    def project(z, y):
        return rows*.58+scale*((z-mid)*.59-y*exaggeration)
    screen = np.rint(project(Z[:,None],surface)).astype(int)
    # Fill each visible slope between consecutive projected scan lines.
    front = np.minimum.accumulate(screen[::-1],axis=0)[::-1]
    counts = np.diff(np.clip(front,0,rows),axis=0)
    r,c = np.nonzero(counts)
    ri,ci = np.repeat(r,counts[r,c]),np.repeat(c,counts[r,c])
    base = np.cumsum(counts[r,c])-counts[r,c]
    line = front[ri,ci].clip(0,rows)+np.arange(len(ri))-np.repeat(base,counts[r,c])
    img = np.full((rows,cols,3),[183,204,213],dtype='f')
    depth_buffer = np.full((rows,cols),-np.inf)
    img[line,ci] = colors[ri,ci]
    depth_buffer[line,ci] = Z[ri]
    def triangle(p, color):
        (u0,v0,z1),(u1,v1,z2),(u2,v2,z3) = p
        area = (u1-u0)*(v2-v0)-(u2-u0)*(v1-v0)
        if abs(area)<.001: return
        part = np.s_[max(0,int(min(v0,v1,v2))):max(0,min(rows,int(max(v0,v1,v2))+1)),
                     max(0,int(min(u0,u1,u2))):max(0,min(cols,int(max(u0,u1,u2))+1))]
        if any(s.start >= s.stop for s in part): return
        V,U = np.mgrid[part]
        s = ((U-u0)*(v2-v0)-(V-v0)*(u2-u0))/area
        t = ((V-v0)*(u1-u0)-(U-u0)*(v1-v0))/area
        zz1 = z1+s*(z2-z1)+t*(z3-z1)
        use = (s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)&(zz1>=depth_buffer[part])
        img[part][use] = color
        depth_buffer[part][use] = zz1[use]
    for k in np.flatnonzero((cx>left-55)&(cx<left+span+55)&(abs(cz-mid)<span*.8)):
        if kind[k]=='cricket_ground': continue
        top = [(scale*(u-left),project(v,y[k]+high[k]),v) for u,v in zip(xx[:,k],zz[:,k])]
        bottom = [(scale*(u-left),project(v,y[k]),v) for u,v in zip(xx[:,k],zz[:,k])]
        for side in range(5):
            b = side%4
            corners = top if side==4 else [top[b-1],top[b],bottom[b],bottom[b-1]]
            color = [233,211,171] if side==4 else ([174,132,96] if b%2 else [143,106,76])
            triangle(corners[:3], color)
            triangle([corners[0],*corners[2:]], color)
    save('map_'+name, img)

for args in [('north',493,165,2180,1.45), ('fort',507,130,1050,1.2), ('lake',697,393,1370,1.6),
             ('old_city',487,680,1120,1.3), ('wetlands',215,943,1120,2), ('south_coast',551,1250,2390,2),
             ('jungle',313,402,1180,2), ('fields',255,652,880,2.4),
             ('city',735,666,984,1.4), ('airport',492,985,1500,1.65),
             ('industry',766,945,910,2), ('islands',636,1335,1990,2),
             ('beach',930,657,1020,2), ('ravine',634,173,635,1),
             ('round',831,667,210,1), ('garden',467,786,246,1), ('domes',492,590,370,1)]:
    view(*args)
