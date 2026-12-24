"""Fit the painted routes in metres, then share one level platform per junction."""
import numpy as np
from layout import world

# Start and finish connections. A square is a public turning court.
LINKS = dict(north_south=('ring','terminal_access'),west_east=('ring','ring'),
    beach_bridge=('ring','beach_road'),beach_road=('square','square'),
    fort_road=('ring','square'),old_city_north=('west_east','west_east'),
    old_city_south=('west_east','west_east'),industry_north=('old_city_south','ring'),
    industry_west=('industry_north','ring'),farm_north=('ring','old_city_north'),
    farm_south=('west_east','old_city_south'),port_road=('ring','ring'),
    city_1=('old_city_north','ring'),city_2=('city_1','industry_north'),
    city_3=('city_1','west_east'),city_4=('city_1','west_east'),
    city_5=('city_2','ring'),city_6=('old_city_south','city_2'),
    industry_1=('industry_west','ring'),industry_2=('industry_1','ring'),
    south_bridge=('ring','square'),terminal_access=('north_south','square'))

def radius(name):
    if name=='fort_road': return 10
    if name.startswith('farm'): return 8
    return 40 if name in ('ring','north_south','west_east','beach_bridge','south_bridge') else 15

def length(line):
    return np.r_[0,np.linalg.norm(np.diff(line,axis=0),axis=1).cumsum()]

def radii(p):
    a,b = np.diff(p,axis=0)[:-1],np.diff(p,axis=0)[1:]
    return np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)*np.linalg.norm(a+b,axis=1)/(2*abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])+1e-10)

def fair(name,p):
    loop = name=='ring'
    if loop: p=p[:-1]
    # Fair a succession of short chords, spreading tight bends into their approaches.
    for i in range(400):
        if loop: q=np.vstack((p[-1],p,p[0]))
        else: q=p
        r=radii(q)
        if i>12 and r.min()>radius(name)*1.06: break
        weight = np.clip(1.15-r/radius(name),0,.6)
        weight = np.maximum.reduce([np.roll(weight,k) for k in range(-3,4)])
        if i<=12: weight[:]=.6
        q[1:-1] += (.5*(q[:-2]+q[2:])-q[1:-1])*weight[:,None]
        if loop: p=q[1:-1]
        if i%8==7:
            line = np.vstack((p,p[0])) if loop else p
            s=length(line)
            at=np.linspace(0,s[-1],len(line))
            p=np.stack([np.interp(at,s,v) for v in line.T],1)
            if loop: p=p[:-1]
    return np.vstack((p,p[0])) if loop else p

def plan(roads,curve):
    paths = {}
    for name,w,pts in roads:
        p=curve(pts,closed=name=='ring')
        if name!='ring' and name not in LINKS:
            paths[name]=p
            continue
        if name=='north_south': p[abs(p[:,1])<=166,0]=40
        if name=='west_east': p[abs(p[:,0])<=166,1]=-20
        paths[name]=fair(name,p)
    for name,targets in LINKS.items():
        for end,target in zip((0,-1),targets):
            if target=='square' or {name,target}=={'north_south','terminal_access'}: continue
            p=paths[name] if end==0 else paths[name][::-1]
            q=paths[target]
            j=np.linalg.norm(q-p[0],axis=1).argmin()
            tangent=q[min(j+2,len(q)-1)]-q[max(j-2,0)]
            normal=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
            normal*=np.sign(normal@(p[5]-p[0]))
            s=length(p)
            delta=q[j]-p[0]
            alpha=np.clip(1-s/65,0,1)
            p+=alpha[:,None]**2*delta
            p+=np.clip(1-s[:,None]/54,0,1)**2*(q[j]+s[:,None]*normal-p)
        paths[name]=fair(name,paths[name])
    for name,axis,coord in [('north_south',0,40),('west_east',1,-20)]:
        p=paths[name]
        p[abs(p[:,1-axis])<=159,axis]=coord
        p[np.linalg.norm(p-[40,-20],axis=1).argmin()]=[40,-20]
    for name,axis in [('north_south',0),('west_east',1)]:
        p = paths[name]
        along = p[:,1-axis]
        bend = np.clip((abs(along)-159)/65,0,1)
        p[:,axis] += np.sign(along)*2.0*np.sin(np.pi*bend)**2
    return paths

def crossings(paths):
    """Find shared junctions, including through crossings and the highway seam."""
    nodes=[]
    names=['ring',*LINKS]
    def add(xz,refs):
        for pos,links in nodes:
            if np.linalg.norm(pos-xz)<18:
                links.update(refs)
                return
        nodes.append((xz,set(refs)))
    for count,name in enumerate(names):
        p=paths[name]
        for other in names[:count]:
            q=paths[other]
            delta=p[:,None,:]-q
            d2=(delta**2).sum(2)
            i,j=np.where((d2<25)&(d2==d2.min(1)[:,None])&(d2==d2.min(0)))
            for a,b in zip(i,j):
                if max(abs(p[a]))<150: continue
                add((p[a]+q[b])/2,[name,other])
        if name!='ring':
            for end,link in zip((0,-1),LINKS[name]):
                if link=='square': add(p[end],[name])
    return nodes

def tie(roads,rounds):
    """Trim the approaches at shared platforms. Each edge belongs to one mesh."""
    lookup={q['name']:q for q in roads}
    paths={n:q['p'] for n,q in lookup.items()}
    nodes=crossings(paths)
    nodes += [(np.array([40.,-20.]),{'north_south','west_east'}),
              (np.array([40.,-117.]),{'north_south'})]
    result=[]
    groups=[]
    for q in roads:
        q['cuts']=[]
        q['marks']=[]
    for pos,links in nodes:
        radius=next((r for p,r in rounds if np.linalg.norm(world(p)-pos)<23),0)
        if len(links)==1 and not radius: radius=9
        # A wide ring road needs one more chord for the 6 m fillet.
        extent=max(radius+4,18 if "ring" in links and not radius else 14)
        endpoints=[]
        group=[]
        for n in sorted(links):
            q=lookup[n]
            dist=np.linalg.norm(paths[n]-pos,axis=1)
            inside=dist<=extent
            changes=np.flatnonzero(inside[1:]!=inside[:-1])
            for i in changes:
                sign=1 if inside[i] else -1
                j=int(i+(sign==1))
                endpoints.append([n,j,sign])
                if not radius and n.startswith(('city','old_city','industry','port','terminal','west_east','north_south')):
                    q['marks'].append([j,sign])
            q['cuts'].extend(map(int,np.flatnonzero(inside[1:]|inside[:-1])))
            ids=np.union1d(np.flatnonzero(inside),np.r_[changes,changes+1])
            group.append((q['y'],ids))
            q['bridge'][ids]=False
        result.append(dict(pos=pos.round(3).tolist(),radius=radius,arms=endpoints))
        groups.append(group)
    # A lower envelope respects the steepest permitted rise in both directions.
    # Reapply shared levels until propagation along all links has converged.
    for k in range(20):
        for q in roads:
            y=q['y']
            rise=length(q['p'])*(.134 if q['name']=='fort_road' else .096)
            y[:]=np.minimum(np.minimum.accumulate(y-rise)+rise,np.minimum.accumulate((y+rise)[::-1])[::-1]-rise)
        for group in groups:
            floor=min(y[ids].min() for y,ids in group)
            for y,ids in group: y[ids]=floor
    for node,group in zip(result,groups):
        y,ids=group[0]
        node['y']=round(float(y[ids[0]]),3)
    return result

def road_half(name,point,width):
    if name=='north_south':
        return width/2+2*np.clip((144-abs(point[1]))/18,0,1)
    return width/2


def outline(node,roads):
    """Clockwise mouths linked by tangent circular fillets, or a turning head."""
    pos=np.array(node['pos'])
    arms=[]
    for name,i,sign in node['arms']:
        road=roads[name]
        p=road['p']
        t=sign*(p[i+1]-p[i-1])
        t=t/np.linalg.norm(t)
        n=np.array([-t[1],t[0]])
        arms.append((np.arctan2(t[1],t[0]),p[i],t,n,road_half(road['name'],p[i],road['wide'])))
    arms.sort(key=lambda a:a[0])
    arcs=[]
    for i,(_,p,t,n,w) in enumerate(arms):
        _,q,u,m,v=arms[(i+1)%len(arms)]
        a,b=p+n*w,q-m*v
        points=[a]
        if len(arms)==1:
            theta=np.linspace(.55,2*np.pi-.55,26)[:,None]
            points.extend(pos+node['radius']*(np.cos(theta)*t+np.sin(theta)*n))
        elif t@u>-.85:
            # Centre lies on both offset lines. Tangency leaves each
            # road edge exactly parallel to its approach at the seam.
            r=4 if min(w,v)<=3 else 6
            l,h=np.linalg.solve(np.array([t,u]).T,a+n*r-b+m*r)
            assert min(l,-h)>=0, ('short approach',pos,r)
            centre=a+n*r-l*t
            theta=np.arctan2(-n[1],-n[0])
            angles=np.linspace(theta,theta-np.arccos(np.clip(-t@u,-1,1)),10)
            points.extend(centre+r*np.stack([np.cos(angles),np.sin(angles)],1))
        else:
            # Continuous kerb along the back of a T junction.
            f=np.linspace(0,1,9)[1:-1,None]
            k=np.linalg.norm(a-b)/3
            points.extend((1-f)**3*a+3*(1-f)**2*f*(a-k*t)+3*(1-f)*f**2*(b-k*u)+f**3*b)
        points.append(b)
        points=np.array(points)
        if node['radius']>=12:
            # Flare the inside of each slip around the raised island.
            # Subdivide long tangents so their chords clear the island too.
            start,end=[np.arctan2(z,x) for x,z in (a-pos,b-pos)]
            sweep=(end-start)%(2*np.pi)
            if sweep>np.pi*.66:
                # The back of a three-way roundabout or a two-arm elbow
                # must follow the long sector instead of cutting across it.
                theta=np.linspace(start+.18,end if end>start else end+2*np.pi,40,endpoint=False)
                theta=theta[theta<start+sweep-.18]
                rim=pos+(node['radius']*.4+6)*np.stack((np.cos(theta),np.sin(theta)),1)
                points=np.vstack((a,a-3*t,rim,b-3*u,b))
                for _ in range(5):
                    points[1:-1]=.25*(points[:-2]+2*points[1:-1]+points[2:])
            run=length(points)
            samples=np.linspace(0,run[-1],max(16,int(run[-1]/1.25)))
            delta=np.stack([np.interp(samples,run,col) for col in points.T],1)-pos
            dist=np.linalg.norm(delta,axis=1)
            clearance=node['radius']*.4+5.6
            lift=np.maximum(0,clearance-dist)
            blend=np.maximum(0,3-abs(dist-clearance))**2/12
            points=pos+delta*(1+(lift+blend)/dist)[:,None]
        normal=np.gradient(points,axis=0)
        normal=np.stack((normal[:,1],-normal[:,0]),1)
        normal[0],normal[-1]=n,-m
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        arcs.append(np.column_stack((points,normal)).round(4).ravel().tolist())
    return arcs
