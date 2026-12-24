"""Occupied blocks inside the city wall. Coordinates and gaps in metres."""
import numpy as np
import math


# The long lanes lead from the main roads to the wall. Short branches
# end at a landmark or tree court. Points are in street order.
LANES = [
    [(29,-73),(-12,-82),(-49,-59),(-103,-75),(-152,-83),(-177,-73)],
    [(48,-66),(82,-76),(125,-64),(169,-110),(216,-118)],
    [(32,89),(21,89),(-14,97),(-55,83),(-112,92),(-143,81),(-151,92)],
    [(51,62),(77,73),(115,62),(153,80),(185,72),(232,57)],
    [(-48,-59),(-67,-98),(-81,-133),(-101,-186)],
    [(-102,-76),(-122,-116),(-144,-132),(-145,-154)],
    [(81,-76),(96,-116),(86,-157),(96,-189)],
    [(163,-105),(153,-129),(159,-166),(136,-192)],
    [(-112,92),(-121,128),(-98,145),(-99,157)],
    [(-15,97),(-25,129),(-9,151),(-32,166)],
    [(116,63),(101,108),(130,136),(124,172)],
    [(186,73),(177,108),(181,136),(161,149)],
    [(-146,-137),(-166,-111),(-174,-84),(-180,-51)],
    [(185,132),(209,105),(226,75),(235,49)],
]


COURTS = [(-124,-113),(106,-112),(-115,107),(122,91),(-98,-184),(102,122),
          (77,-186),(201,-157),(-119,-56),(-143,35),(205,75),(58,163)]


def lane_points(points):
    p = np.array(points,float)
    q = np.vstack((2*p[0]-p[1],p,2*p[-1]-p[-2]))
    spans = []
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        t = np.linspace(0,1,max(4,math.ceil(math.dist(b,c)*.8)),endpoint=False)[:,None]
        spans.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.vstack([*spans,p[-1]])


def blocks(origin,radius,roads,houses,kinds,sizes,front):
    # Two metre cells. Each row of plots has a 4 m walking lane and
    # through lanes carry pedestrians from one district to the next.
    z,x = np.mgrid[-250:208:2,-196:260:2]+1
    ox,oz = origin
    free = np.hypot(x-ox,z-oz)<radius-2
    for a,b,c,d in [(16,24,-128,-25),(-68,-32,0,67),(-38,24,40,69),(-32,24,-16,40),(-16,16,-131,-25),
                    (24,58,-84,34),(-156,156,-27,-13),
                    (28,52,-132,-102),(23,59,-37,-3),
                    (-112,-94,96,114)]:
        free &= ~((x>a)&(x<b)&(z>c)&(z<d))
    for road in roads:
        if road['name'] not in ('north_south','west_east','old_city_north','old_city_south'): continue
        for a,b in road['p']:
            if abs(a-ox)>250 or abs(b-oz)>250: continue
            i,j = int((a+196)/2),int((b+250)/2)
            region = np.s_[max(j-9,0):j+10,max(i-9,0):i+10]
            verge = 7.2 if max(abs(a),abs(b))>146 else 4.2
            if a>190 and abs(b+20)<32:  # rising east gate approach
                verge = 14
            free[region] &= np.hypot(x[region]-a,z[region]-b)>road['wide']/2+verge
    for k,a,_,b,t in houses:
        if math.hypot(a-ox,b-oz)>255: continue
        name = kinds[k]
        w,d,_ = sizes[name]
        u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
        v = (x-a)*math.sin(t)+(z-b)*math.cos(t)-front.get(name,0)
        margin = 1.5 if name.startswith('city_wall') else 2.7
        free &= ~((abs(u)<w/2+margin)&(v>-d-margin)&(v<margin))
        if name in ('round_dome','red_temple','dome_hall'):
            free &= ~((abs(u)<7)&(v>0)&(v<80))
    # Reserve connected lanes and four small tree courts. Inside each
    # quarter, change direction at bends instead of extending long rows.
    for a,b in COURTS:
        free &= (abs(x-a)>=6)|(abs(z-b)>=6)
    for path_id,points in enumerate(LANES):
        for a,b in lane_points(points):
            i,j = int((a+196)/2),int((b+250)/2)
            area = np.s_[max(j-3,0):j+4,max(i-3,0):i+4]
            free[area] &= np.hypot(x[area]-a,z[area]-b)>(3.0 if path_id<4 else 2.15)
    result = []
    # Rasterise a plot including its safety margin. Test at sub-cell
    # intervals around the corners before claiming it.
    angle_set = np.deg2rad([-34,-23,-12,12,23,34])
    planes = []
    for angle in angle_set:
        c,s = np.cos(angle),np.sin(angle)
        u,v = np.meshgrid(np.arange(-330,331,2),np.arange(-330,331,2))
        xx,zz = ox+u*c+v*s,oz-u*s+v*c
        i,j = ((xx+196)/2).astype(int), ((zz+250)/2).astype(int)
        valid = (i>=1)&(j>=1)&(i<x.shape[1]-1)&(j<x.shape[0]-1)
        planes.append((angle,xx,zz,np.clip(i,1,x.shape[1]-2),np.clip(j,1,x.shape[0]-2),valid))
    for w,d in [(32,24),(26,18)]:
        candidates = []
        for angle,xx,zz,i,j,valid in planes:
            sample = valid & free[j,i]
            if angle:
                sample &= free[j+1,i] & free[j-1,i] & free[j,i+1] & free[j,i-1]
            integral = np.pad(sample.cumsum(0).cumsum(1),((1,0),(1,0)))
            a,b = d//2+1,w//2+1
            total = integral[a:,b:]-integral[:-a,b:]-integral[a:,:-b]+integral[:-a,:-b]
            v,u = np.nonzero(total==a*b)
            px,pz = xx[v+a//2,u+b//2],zz[v+a//2,u+b//2]
            target = np.arctan2(px-ox,pz-oz)
            target = ((target+np.pi/4)%(np.pi/2))-np.pi/4
            inland = np.hypot(px-ox,pz-oz)<radius-32
            target[inland] = (.58*np.sin(px[inland]/43)+.34*np.sin(pz[inland]/33))
            score = abs(target-angle) + .05*np.sin(px/8)*np.sin(pz/11)
            candidates.extend(zip(score,px,pz,np.full(len(px),angle)))
        for _,a,b,angle in sorted(candidates):
            if len(result)>=10: break
            if any(math.dist((a,b),(p,q))<35 for p,q,_,_,_ in result): continue
            c,s = math.cos(angle),math.sin(angle)
            i,j = int((a+196)/2),int((b+250)/2)
            r = math.ceil(math.hypot(w,d)/4)+3
            region = np.s_[max(0,j-r):j+r+1,max(0,i-r):i+r+1]
            dx,dz = x[region]-a,z[region]-b
            u,v = abs(dx*c-dz*s),abs(dx*s+dz*c)
            mask = (u<w/2+.65)&(v<d/2+.65)
            if not np.all(free[region][mask]): continue
            free[region][(u<w/2+1.8)&(v<d/2+1.8)] = False
            result.append((a+s*d/2,b+c*d/2,w,d,angle))
    # Fit the smaller terraces to the clipped edges of the lane grid.
    for j in range(len(x)):
        while free[j].any():
            i = free[j].argmax()
            part = free[j:j+39,i:i+39]
            widths = np.minimum.accumulate(np.cumprod(part,axis=1).sum(1))
            score = widths*np.arange(1,len(widths)+1)
            score[(widths<3)|(np.arange(len(score))<2)] = 0
            if score.max()<14:
                free[j,i] = False
                continue
            h = score.argmax()+1
            w = widths[h-1]
            part[:h,:w] = False
            result.append((x[j,i]+w-1,z[j,i]+2*h-1,2*w,2*h,0))
    print('City blocks',len(result),'area',sum(w*d for a,b,w,d,t in result))
    return result


def walkways(houses,kinds,sizes,front):
    """Thread each lane along its reserved strip, skirting doors and plinths."""
    from heapq import heappop, heappush
    paths = []
    for index,lane in enumerate(LANES):
        route = lane_points(lane)
        lo = np.floor(route.min(0)-19).astype(int)
        hi = np.ceil(route.max(0)+19).astype(int)
        z,x = np.mgrid[lo[1]:hi[1]:.5,lo[0]:hi[0]:.5]
        clearance = np.full(x.shape, np.inf)
        for a,b in route[::2]:
            clearance = np.minimum(clearance,np.hypot(x-a,z-b))
        free = clearance<18
        for k,a,_,b,t in houses:
            w,d,_ = sizes[kinds[k]]
            if a<lo[0]-w-d or b<lo[1]-w-d or a>hi[0]+w+d or b>hi[1]+w+d: continue
            u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
            v = (x-a)*math.sin(t)+(z-b)*math.cos(t)-front.get(kinds[k],0)
            safe = 1.85 if index<4 else 1.05
            free &= ~((abs(u)<w/2+safe)&(v<safe)&(v>-d-safe))
        def nearest(point):
            return np.unravel_index(np.where(free,(x-point[0])**2+(z-point[1])**2,np.inf).argmin(),x.shape)
        start, end = nearest(route[0]), nearest(route[-1])
        if index>=4:
            # Join a branch to the actual routed path, rather than to
            # a control point the main lane may have had to skirt.
            parent = (0,0,1,1,2,2,3,3,0,3)[index-4]
            previous_route = np.asarray(paths[parent]).reshape(-1,2)/10
            j0,i0 = np.rint((previous_route-lo)*2).astype(int).T[::-1]
            inside = (j0>=0)&(i0>=0)&(j0<x.shape[0])&(i0<x.shape[1])
            j0,i0 = j0[inside],i0[inside]
            valid = free[j0,i0]
            j0,i0 = j0[valid],i0[valid]
            if len(j0):
                d = np.hypot(x[j0,i0]-route[0,0],z[j0,i0]-route[0,1])
                n = d.argmin()
                if d[n]<16:
                    start = (j0[n],i0[n])
        previous, cost = {}, {start:0.}
        waiting = [(math.dist(start,end),start)]
        while waiting:
            _,at = heappop(waiting)
            if at==end: break
            j,i = at
            for dj,di in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
                p,q = j+dj,i+di
                if not (0<=p<x.shape[0] and 0<=q<x.shape[1] and free[p,q]): continue
                if di and dj and not (free[j,q] and free[p,i]): continue
                trial = cost[at]+math.hypot(di,dj)*(.95+.05*clearance[p,q])
                if trial>=cost.get((p,q),np.inf): continue
                cost[p,q] = trial
                previous[p,q] = at
                heappush(waiting,(trial+math.dist((p,q),end),(p,q)))
        else:
            end = min(cost, key=lambda point: math.dist(point,end))
        chain = [end]
        while chain[-1]!=start: chain.append(previous[chain[-1]])
        chain = np.array(chain[::-1])
        # Encode changes of direction and a point every two metres.
        turn = np.flatnonzero(np.any(np.diff(chain,n=2,axis=0),axis=1))+1
        j,i = chain[np.unique(np.r_[0,len(chain)-1,turn,np.arange(0,len(chain),4)])].T
        points = np.column_stack((x[j,i],z[j,i]))
        bend = .6*points[1:-1]+.2*(points[:-2]+points[2:])
        cells = np.rint((bend-lo)*2).astype(int)
        smooth = free[cells[:,1],cells[:,0]]
        points[1:-1][smooth] = bend[smooth]
        paths.append(np.rint(points*10).astype(int).ravel().tolist())
    print('Old City walking lanes',len(paths))
    return paths
