"""Occupied blocks inside the city wall. Coordinates and gaps in metres."""
import numpy as np
import math
import base64
import json
import re
from pathlib import Path


# These lanes run between different streets and gates. Outer paths
# trace the inner wall and smaller lanes reach into each quarter.
LANES = [
    [(-1, -26), (-31, -47), (-73, -69), (-113, -80), (-145, -66), (-171, -50), (-178, -25)],
    [(49, -59), (75, -84), (106, -88), (139, -105), (176, -100), (207, -77), (228, -32)],
    [(31, 43), (19, 75), (-15, 94), (-52, 103), (-93, 94), (-134, 112), (-143, 112)],
    [(55, 37), (78, 50), (108, 73), (150, 76), (182, 94), (202, 102)],
    [(37, -208), (-12, -183), (-63, -160), (-106, -147), (-148, -135), (-172, -92), (-171, -50)],
    [(47, -209), (94, -182), (131, -168), (174, -153), (208, -125), (229, -81), (228, -32)],
    [(-176, -13), (-166, 26), (-149, 65), (-143, 112), (-118, 129), (-76, 155), (-36, 168), (33, 177)],
    [(232, -10), (221, 21), (219, 65), (202, 102), (158, 129), (131, 150), (88, 169), (48, 174)],
    [(33, -167), (11, -127), (-26, -122), (-66, -115), (-102, -121), (-106, -147)],
    [(49, -146), (79, -131), (104, -143), (131, -168), (141, -195)],
    [(31, 116), (3, 133), (-27, 136), (-54, 127), (-52, 103)],
    [(48, 94), (72, 107), (91, 121), (108, 137), (131, 150)],
    [(-152, 50), (-115, 42), (-86, 55), (-72, 75), (-93, 94)],
    [(216, 28), (192, 38), (174, 57), (150, 76)],
    [(24, -226), (-18, -225), (-52, -216), (-79, -196), (-98, -168), (-106, -147)],
    [(-26, -122), (-6, -105), (7, -82), (-9, -56), (-31, -47)],
    [(52, -228), (88, -222), (114, -208), (137, -199), (139, -195)],
    [(112, -50), (140, -60), (160, -57), (190, -64), (207, -77)],
    [(-111, 60), (-90, 61), (-76, 49), (-77, 28), (-71, 7), (-61, -15)],
    [(78, 50), (91, 27), (110, 22), (138, 9), (169, -13)],
]

# Short branches end at a turning court. Other lanes tie into the network.
COURT_ENDS = (9,)
LANE_CLEARANCE = (1.5, .8)
TREE_TRUNK_RADIUS = dict(Banyan=.8, Neem=.3, Palm=.25, Gulmohar=.3,
                         JungleTree=.8, Pine=.3, Mangrove=.5, Coconut=.25)
COURTS = [(-124,-113),(106,-112),(-115,107),(122,91),(-98,-184),(102,122),
          (77,-186),(201,-157),(-119,-56),(-143,35),(205,75),(58,163),
          (-165,-79),(-73,-128),(-53,-191),(71,-78),(160,-111),(216,-71),
          (-69,84),(-141,126),(-36,155),(79,70),(146,81),(181,116),(145,158),(141,-195)]


def lane_points(points):
    p = np.array(points,float)
    q = np.vstack((2*p[0]-p[1],p,2*p[-1]-p[-2]))
    spans = []
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        t = np.linspace(0,1,max(4,math.ceil(math.dist(b,c)*.8)),endpoint=False)[:,None]
        spans.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.vstack([*spans,p[-1]])


def authored_footprints(sizes):
    """Use the actual wall pivots of the authored bazaar and square."""
    source = Path('world/old_city.gd').read_text()
    def value(key):
        return json.loads(source.split(key+' := ')[1].splitlines()[0].split('#')[0])
    widths = value('HOUSES')
    boxes = []
    for a,b,direction,facing,names in re.findall(
            r'_row\(Vector3\(([-.0-9]+), 0.0, ([-.0-9]+)\), Vector3.(\w+), (\w+), (.*)\)',source):
        a,b = float(a),float(b)
        dx,dz = (1,0) if direction=='RIGHT' else (0,-1)
        angle = ('SOUTH','EAST','NORTH','WEST').index(facing)*math.pi/2
        for model in json.loads(names) if names.startswith('[') else value(names):
            w,d = widths[model],sizes[model.split('/')[0]][1]
            boxes.append((a+dx*w/2,b+dz*w/2,w,d,angle))
            a,b = a+dx*(w+.12),b+dz*(w+.12)
    return boxes


def blocks(origin,radius,roads,houses,kinds,sizes,front,paths,rounds):
    # Two metre cells. Each row of plots has a 4 m walking lane and
    # through lanes carry pedestrians from one district to the next.
    z,x = np.mgrid[-250:208:2,-196:260:2]+1
    ox,oz = origin
    free = np.hypot(x-ox,z-oz)<radius-1
    for a,b,c,d in [(16,24,-128,-25),(-70,25,-15,70),(-29,24,-16,36),(-7,7,-131,-25),

                    (28,52,-132,-102),(23,59,-37,-3),
                    (-112,-94,96,114)]:
        free &= ~((x>a)&(x<b)&(z>c)&(z<d))
    for a,b,w,d,t in authored_footprints(sizes):
        u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
        v = (x-a)*math.sin(t)+(z-b)*math.cos(t)
        free &= ~((abs(u)<w/2+.75)&(v> -d-.75)&(v<.75))
    for road in roads:
        if road['name'] not in ('north_south','west_east','old_city_north','old_city_south'): continue
        for a,b in road['p']:
            if abs(a-ox)>250 or abs(b-oz)>250: continue
            i,j = int((a+196)/2),int((b+250)/2)
            region = np.s_[max(j-9,0):j+10,max(i-9,0):i+10]
            verge = 4.35 if max(abs(a),abs(b))>146 else 2.8
            if a>190 and abs(b+20)<32:  # rising east gate approach
                verge = 14
            free[region] &= np.hypot(x[region]-a,z[region]-b)>road['wide']/2+verge
    for (a,b),ring in rounds:
        free &= np.hypot(x-a,z-b)>14
        for a,b in ring:
            free &= np.hypot(x-a,z-b)>2.05
    for k,a,_,b,t in houses:
        if math.hypot(a-ox,b-oz)>255: continue
        name = kinds[k]
        w,d,_ = sizes[name]
        u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
        v = (x-a)*math.sin(t)+(z-b)*math.cos(t)-front.get(name,0)
        margin = 1.8 if name.startswith("city_wall") else 1.25
        free &= ~((abs(u)<w/2+margin)&(v>-d-margin)&(v<margin))
        if name in ('round_dome','red_temple','dome_hall'):
            free &= ~((abs(u)<7)&(v>0)&(v<30))
    # Reserve connected lanes and four small tree courts. Inside each
    # quarter, change direction at bends instead of extending long rows.
    for index,(a,b) in enumerate(COURTS):
        breadth = 6.5 if index<4 else (4+index%3 if index<12 else 3.3+.4*(index%3))
        free &= np.hypot(x-a,(z-b)*.9)>=breadth
    curves = [unpack_walk(path) for path in paths]
    for path_id,curve in enumerate(curves):
        for a,b in lane_points(curve):
            i,j = int((a+196)/2),int((b+250)/2)
            area = np.s_[max(j-3,0):j+4,max(i-3,0):i+4]
            distance = np.hypot(np.maximum(abs(x[area]-a)-1,0),np.maximum(abs(z[area]-b)-1,0))
            free[area] &= distance>(1.55 if path_id<8 else .86)
    envelope = free.copy()
    tangent = np.vstack([np.gradient(path,axis=0) for path in curves])
    axes = np.vstack(curves)
    result = []
    # Fit the largest contiguous terraces first. Slender plots finish
    # the curved edges without breaking a street into detached houses.
    dimensions = sorted(((w,d) for w in range(4,81,2) for d in range(4,81,2) if w*d>=32),
                        key=lambda p: -p[0]*p[1]*(min(p)/max(p))**.10)
    for w,d in dimensions:
        a,b = d//2,w//2
        integral = np.pad(free.cumsum(0).cumsum(1),((1,0),(1,0)))
        full = integral[a:,b:]-integral[:-a,b:]-integral[a:,:-b]+integral[:-a,:-b]
        for j,i in np.argwhere(full==a*b):
            patch = free[j:j+a,i:i+b]
            if not patch.all(): continue
            patch[:] = False
            result.append((x[j,i]+b-1,z[j,i]+d-1,w,d,0))
            if len(result)==334:
                break
        if len(result)==334:
            break
    # Turn free-standing rows toward their actual nearest lane. Where
    # the houses share walls there is no room to rotate the whole row.
    centres = np.array([[a-d*.5*math.sin(t),b-d*.5*math.cos(t)] for a,b,_,d,t in result])
    dimensions = np.array([[w,d] for _,_,w,d,_ in result])
    angles = np.array([t for *_,t in result],float)
    extent = np.linalg.norm(dimensions,axis=1)/2
    taper_area = 0
    for index in np.argsort(-extent):
        if angles[index]: continue
        centre = centres[index]
        dx,dz = (centres-centre).T
        near = (np.hypot(dx,dz)<extent+extent[index]+.1)&(np.arange(len(result))!=index)
        nearest = np.linalg.norm(axes-centre,axis=1).argmin()
        a,b = tangent[nearest]
        direction = (math.atan2(-b,a)+math.pi/4)%(math.pi/2)-math.pi/4
        full_w,full_d = dimensions[index]
        tries = [(direction,full_w,full_d),(direction*.6,full_w,full_d)]
        if taper_area<540 and 7<min(full_w,full_d)<=15 and max(full_w,full_d)<=20:
            angle = float(np.clip(direction,-.106,.106))
            trim_w = math.floor((full_w-full_d*abs(math.sin(angle)))/math.cos(angle))
            trim_d = math.floor((full_d-full_w*abs(math.sin(angle)))/math.cos(angle))
            if (min(trim_w,trim_d)>=6 and trim_w<=full_w and trim_d<=full_d
                    and taper_area + full_w*full_d - trim_w*trim_d <= 540):
                tries.append((angle,trim_w,trim_d))
        for angle,w,d in tries:
            if abs(angle)<.09: continue
            c,t = math.cos(angle),math.sin(angle)
            region = np.hypot(x-centre[0],z-centre[1]) < extent[index]+2
            u,v = ((x[region]-centre[0]),(z[region]-centre[1]))
            inside = (abs(u*c-v*t)<w/2+.65)&(abs(u*t+v*c)<d/2+.65)
            if not np.all(envelope[region][inside]): continue
            co,si = np.cos(angles[near]),np.sin(angles[near])
            dot,cross = abs(co*c+si*t),abs(si*c-co*t)
            sw,sd = dimensions[near].T
            xx,zz = dx[near],dz[near]
            hits = ((abs(xx*c-zz*t)<(w+sw*dot+sd*cross)/2+.05)&
                    (abs(xx*t+zz*c)<(d+sw*cross+sd*dot)/2+.05)&
                    (abs(xx*co-zz*si)<(sw+w*dot+d*cross)/2+.05)&
                    (abs(xx*si+zz*co)<(sd+w*cross+d*dot)/2+.05))
            if hits.any(): continue
            result[index] = (centre[0]+d*t/2,centre[1]+d*c/2,w,d,angle)
            angles[index] = angle
            dimensions[index] = (w,d)
            taper_area += full_w*full_d-w*d
            break
    # A quarter turn changes which wall has the entrance while
    # preserving the footprint and the widths of the adjoining lanes.
    for i,(_,_,w,d,t) in enumerate(result):
        centre = centres[i]
        nearest = axes[np.linalg.norm(axes-centre,axis=1).argmin()]
        dx,dz = nearest-centre
        c,s = math.cos(t),math.sin(t)
        u,v = dx*c-dz*s,dx*s+dz*c
        if abs(u)-w/2>abs(v)-d/2:
            t += math.copysign(math.pi/2,u)
            w,d = d,w
        elif v<0:
            t += math.pi
        front = centre+[math.sin(t)*d/2,math.cos(t)*d/2]
        result[i] = (*front,w,d,t)
    print('City blocks',len(result),'area',sum(w*d for a,b,w,d,t in result))
    return result


def walkways(houses,kinds,sizes,front):
    """Thread each lane along its reserved strip, skirting doors and plinths."""
    from heapq import heappop, heappush
    paths = []
    plot_paths = []
    trails = LANES
    hand = authored_footprints(sizes)
    for index,lane in enumerate(trails):
        route = lane_points(lane)
        lo = np.floor(route.min(0)-19).astype(int)
        hi = np.ceil(route.max(0)+19).astype(int)
        z,x = np.mgrid[lo[1]:hi[1]:.5,lo[0]:hi[0]:.5]
        clearance = np.full(x.shape, np.inf)
        for a,b in route[::2]:
            clearance = np.minimum(clearance,np.hypot(x-a,z-b))
        free = clearance<18
        free &= ~((x>-71)&(x<26)&(z>-16)&(z<71))
        court_gap = np.full(x.shape,np.inf) if index in COURT_ENDS else None
        for k,a,_,b,t in houses:
            w,d,_ = sizes[kinds[k]]
            if a<lo[0]-w-d or b<lo[1]-w-d or a>hi[0]+w+d or b>hi[1]+w+d: continue
            u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
            v = (x-a)*math.sin(t)+(z-b)*math.cos(t)-front.get(kinds[k],0)
            safe = 1.14 if index<8 else .85
            free &= ~((abs(u)<w/2+safe)&(v<safe)&(v>-d-safe))
            if court_gap is not None:
                court_gap = np.minimum(court_gap,np.hypot(np.maximum(abs(u)-w/2,0),
                                                         np.maximum(np.maximum(v,-v-d),0)))
        for a,b,w,d,t in hand:
            u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
            v = (x-a)*math.sin(t)+(z-b)*math.cos(t)
            free &= ~((abs(u)<w/2+1.15)&(v> -d-1.15)&(v<1.15))
            if court_gap is not None:
                court_gap = np.minimum(court_gap,np.hypot(np.maximum(abs(u)-w/2,0),
                                                         np.maximum(np.maximum(v,-v-d),0)))
        def nearest(point):
            return np.unravel_index(np.where(free,(x-point[0])**2+(z-point[1])**2,np.inf).argmin(),x.shape)
        start, end = nearest(route[0]), nearest(route[-1])
        if court_gap is not None:
            # Only end a longer branch where there is room to turn.
            room = free & (court_gap>=2.75)
            distance = np.hypot(x-route[-1,0],z-route[-1,1])
            if room.any():
                end = np.unravel_index(np.where(room,distance,np.inf).argmin(),x.shape)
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
                trial = cost[at]+math.hypot(di,dj)*(.95+.12*clearance[p,q])
                if trial>=cost.get((p,q),np.inf): continue
                cost[p,q] = trial
                previous[p,q] = at
                heappush(waiting,(trial+math.dist((p,q),end),(p,q)))
        else:
            targets = cost
            if court_gap is not None:
                courts = [point for point in cost if court_gap[point]>=2.75]
                if courts:
                    targets = courts
            end = min(targets, key=lambda point: math.dist(point,end))
        chain = [end]
        while chain[-1]!=start: chain.append(previous[chain[-1]])
        chain = np.array(chain[::-1])
        if len(chain)<9:
            raise ValueError(f'Old City lane {index} is blocked at {route[0]}')
        # Retain each turn and a point every three metres on straight runs.
        turn = np.flatnonzero(np.any(np.diff(chain,n=2,axis=0),axis=1))+1
        j,i = chain[np.unique(np.r_[0,len(chain)-1,turn,np.arange(0,len(chain),6)])].T
        points = np.column_stack((x[j,i],z[j,i]))
        bend = .6*points[1:-1]+.2*(points[:-2]+points[2:])
        cells = np.rint((bend-lo)*2).astype(int)
        smooth = free[cells[:,1],cells[:,0]]
        points[1:-1][smooth] = bend[smooth]
        plot_paths.append(np.rint(points*10).astype(int).ravel().tolist())
        rounded = [points[0]]
        for a,b,c in zip(points[:-2],points[1:-1],points[2:]):
            ab,bc = b-a,c-b
            len_ab,len_bc = np.linalg.norm(ab),np.linalg.norm(bc)
            u,v = ab/len_ab,bc/len_bc
            if np.dot(u,v)>.80:
                rounded.append(b)
                continue
            distance = min(2.45,len_ab*.44,len_bc*.44)
            first,last = b-u*distance,b+v*distance
            t = np.linspace(0,1,7)[:,None]
            for arc in (.55,.82,1.08):
                p,q = first+u*distance*arc,last-v*distance*arc
                part = (1-t)**3*first+3*(1-t)**2*t*p+3*(1-t)*t*t*q+t**3*last
                cells = np.rint((part-lo)*2).astype(int)
                if free[cells[:,1],cells[:,0]].all():
                    rounded.extend(part[::2])
                    break
            else:
                rounded.append(b)
        rounded.append(points[-1])
        points = np.rint(np.array(rounded)*10).astype(int)
        points = points[np.r_[True,np.any(np.diff(points,axis=0),axis=1)]]
        paths.append(points.ravel().tolist())
    print('Old City walking lanes',len(paths))
    return paths,plot_paths



def pack_walk(lane):
    points = np.asarray(lane,'<i2').reshape(-1,2)
    delta = np.diff(points,axis=0)
    if np.max(abs(delta),initial=0)>127:
        return base64.b64encode(points.tobytes()).decode()
    return '~'+base64.b64encode(points[0].tobytes()+delta.astype('i1').tobytes()).decode()


def unpack_walk(lane):
    if not isinstance(lane,str):
        return np.asarray(lane).reshape(-1,2)/10
    if not lane.startswith('~'):
        return np.frombuffer(base64.b64decode(lane),'<i2').reshape(-1,2)/10
    raw = base64.b64decode(lane[1:])
    first = np.frombuffer(raw,'<i2',count=2)
    delta = np.frombuffer(raw,'i1',offset=4).reshape(-1,2)
    return np.vstack((first,first+np.cumsum(delta,axis=0)))/10


def pack_widths(widths):
    pairs = bytearray()
    for value in widths:
        if pairs and value==pairs[-2] and pairs[-1]<255:
            pairs[-1] += 1
        else:
            pairs.extend((value,1))
    if len(pairs)<len(widths):
        return '~'+base64.b64encode(pairs).decode()
    return base64.b64encode(widths).decode()


def unpack_widths(widths):
    if not widths.startswith('~'):
        return np.frombuffer(base64.b64decode(widths),'u1')*.02
    runs = np.frombuffer(base64.b64decode(widths[1:]),'u1').reshape(-1,2)
    return np.repeat(runs[:,0],runs[:,1])*.02


def walk_widths(lanes,plots,sizes):
    """Widen the through lanes wherever the street wall gives room."""
    obstacles = np.array([*plots, *((a,b,math.cos(t),math.sin(t),w/2,d,0.)
                                   for a,b,w,d,t in authored_footprints(sizes))])
    x,z,c,t,w,d,f = obstacles.T
    widths = []
    for index,lane in enumerate(lanes):
        path = np.asarray(lane).reshape(-1,2)/10
        dx,dz = path[:,0,None]-x,path[:,1,None]-z
        u,v = dx*c-dz*t,dx*t+dz*c-f
        distance = np.hypot(np.maximum(0,abs(u)-w),
                            np.maximum(0,np.maximum(v,-d-v))).min(1)
        radius = np.clip(distance-.16,.60,LANE_CLEARANCE[index>=8])
        # Limit the change of width between adjacent vertices.
        for j in range(1,len(radius)):
            radius[j] = min(radius[j],radius[j-1]+.20)
        for j in range(len(radius)-2,-1,-1):
            radius[j] = min(radius[j],radius[j+1]+.20)
        widths.append(np.floor(radius*50).astype('u1').tobytes())
    return widths


def lane_clearance(centres):
    """Sample the whole way, including narrow gaps between route vertices."""
    points, radii = [], []
    for i,lane in enumerate(centres):
        path = unpack_walk(lane)
        samples = [np.linspace(a,b,max(2,math.ceil(math.dist(a,b)/.35)))
                   for a,b in zip(path[:-1],path[1:])]
        points.extend(np.vstack(samples))
        radii.extend([LANE_CLEARANCE[i>=8]]*sum(map(len,samples)))
    return np.asarray(points),np.asarray(radii)


def furnish_lanes(lanes,things,sorts,plots,trees,height,origin,step,gap,old,emit,terrace_sills):
    """Dressing follows foot traffic and verge conditions across all lanes."""
    from collections import defaultdict
    before = len(things)
    rng = np.random.default_rng(197)
    walks = [np.asarray(lane).reshape(-1,2)/10 for lane in lanes]
    centres,edges = lane_clearance(lanes)
    by_kind = defaultdict(list)
    all_objects = defaultdict(list)
    bx,bz,bc,bt,bw,bd,bf = np.array(plots).T

    def key(p):
        return int(p[0]//6),int(p[1]//6)

    def remember(name,p,scale=1):
        a,b = key(p)
        by_kind[name].append(p)
        for x in range(a-1,a+2):
            for z in range(b-1,b+2):
                all_objects[x,z].append((p,scale))

    for k,x,_,z,_,scale in things:
        remember(sorts[int(k)],np.array([x,z]),scale)

    def site(p):
        x,z = p
        if -73<x<28 and -18<z<74: return False
        col,row = np.rint((p-origin)/step).astype(int)
        if not old[row,col] or gap[row,col]<5: return False
        if np.any(np.linalg.norm(centres-p,axis=1)<edges+1.65): return False
        u,v = (x-bx)*bc-(z-bz)*bt,(x-bx)*bt+(z-bz)*bc-bf
        if np.any((abs(u)<bw+.8)&(v>-bd-.85)&(v<.85)): return False
        if np.any((abs(u)<1.7)&(v>=0)&(v<2.6)): return False
        if any(math.dist(p,q)<max(1.05,scale*.85) for q,scale in all_objects[key(p)]): return False
        a = np.array([-.4,.4,-.4,.4])
        b = np.array([-.4,-.4,.4,.4])
        return np.ptp(height(x+a,z+b))<.24

    def mount(centre):
        """Find a facade which really faces this stretch of lane."""
        dx,dz = centre[0]-bx,centre[1]-bz
        u,v = dx*bc-dz*bt,dx*bt+dz*bc-bf
        choices = []
        for index in terrace_sills:
            if abs(dx[index])>56 or abs(dz[index])>56: continue
            w,d = bw[index],bd[index]
            for side in (-1,1):
                if side*u[index]>w and -d+1.3<v[index]<-1.3:
                    choices.append((side*u[index]-w,index,np.array([side*w,v[index]]),np.array([side,0.])))
            if abs(u[index])<w-1.4:
                if v[index]>0: choices.append((v[index],index,np.array([u[index],0.]),np.array([0.,1.])))
                if v[index]<-d: choices.append((-d-v[index],index,np.array([u[index],-d]),np.array([0.,-1.])))
        for distance,i,contact,normal in sorted(choices,key=lambda row:row[0]):
            if distance>11: break
            turn = np.array([[bc[i],bt[i]],[-bt[i],bc[i]]])
            face = turn@normal
            wall = np.array([bx[i],bz[i]])+turn@(contact+[0,bf[i]])
            if math.dist(wall,centre)>.5:
                probe = np.linspace(wall+.4*face,centre,5)
                u = (probe[:,0,None]-bx)*bc-(probe[:,1,None]-bz)*bt
                v = (probe[:,0,None]-bx)*bt+(probe[:,1,None]-bz)*bc-bf
                if np.any((abs(u)<bw-.05)&(v> -bd+.05)&(v<-.05)): continue
            return wall,face,normal[1]>0,terrace_sills[i]
        return None

    groups = []
    mounted = 0
    for i,path in enumerate(walks):
        distance = np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
        at = rng.uniform(3,8)
        while at<distance[-1]-1:
            j = np.clip(distance.searchsorted(at),1,len(path)-2)
            at += rng.uniform(12.5,19.5)
            if rng.random()<.045: continue
            centre = path[j]
            if any(math.dist(centre,p)<4.7 for p in groups): continue
            direction = path[j+1]-path[j-1]
            direction /= np.linalg.norm(direction)
            normal = direction[::-1]*[-1,1]
            grade = abs(height(*(centre+2*direction))-height(*(centre-2*direction)))/4
            under_tree = any(math.dist(centre,p)<8 for p in trees)
            if under_tree:
                options = ['Bench','LeafPot','BambooStack','Bucket','BushPot','Stool']
            elif grade>.12:
                options = ['TulsiPot','BrickPile','MarigoldPot','ShoeRepair','WaterPot','BambooStack']
            else:
                options = ['PaanStall','VegMat','MarketStall','Bicycle','NoticeWall','CycleRickshaw','Stool']
            reserve = rng.choice([-1,1])
            placed = []
            max_objects = 3 if rng.random()<.24 else 2
            for side in (reserve,-reserve):
                if len(placed)>=max_objects: break
                for along,off in [(0,3.1),(1.6,3.1),(-1.6,3.1),(0,4.3),(2.4,4.3),(-2.4,4.3),(0,5.7),(3.25,5.7),(-3.25,5.7),(4.25,4.3),(-4.25,4.3)]:
                    p = centre + along*direction + off*side*normal
                    if not site(p) or any(math.dist(p,q)<1.4 for _,q in placed): continue
                    ranked = list(rng.permutation(options))
                    for name in ranked:
                        if any(n==name for n,_ in placed): continue
                        if name in ('PaanStall','VegMat','MarketStall') and off<3.5: continue
                        if any(math.dist(p,q)<26 for q in by_kind[name]): continue
                        placed.append((name,p))
                        break
                    if len(placed)>=max_objects: break
            if len(placed)<2:
                mount_at = mount(centre)
                if not mount_at: continue
                wall,face,front,sill = mount_at
                direction = face[::-1]*[-1,1]
                wall_group = []
                options = ['HangingSign','ShopAwning','FlowerBasket','WallLamp','BalconyWash','WireBundle','AirUnit'] if front else [
                    'DrainPipe','WireBundle','FlowerBasket','WallLamp','BalconyWash','HangingSign','AirUnit']
                for offset in (-.95,.95,.0):
                    p = wall+direction*offset+.015*face
                    for name in rng.permutation(options):
                        if any(k==name for k,*_ in wall_group): continue
                        if any(math.dist(p,q)<26 for q in by_kind[name]): continue
                        if name=='ShopAwning' and offset!=0: continue
                        wall_group.append((name,p,2.30 if name!='DrainPipe' else .10))
                        break
                    if len(wall_group)>=2: break
                if len(wall_group)<2: continue
                for name,p,y in wall_group:
                    emit(name,*p,float(math.atan2(*face)),1,sill+y)
                    remember(name,p)
                mounted += 1
                groups.append(centre)
                continue
            for name,p in placed:
                look = centre-p
                emit(name,*p,float(math.atan2(*look)))
                remember(name,p)
            groups.append(centre)

    for k,x,_,z,_,scale in list(things):
        if sorts[int(k)]!='Neem' or not any(math.hypot(x-a,z-b)<.9 for a,b in trees): continue
        p = np.array([x,z])
        if scale>1.25 or any(math.dist(p,q)<26 for q in by_kind['TreeGuard']): continue
        emit('TreeGuard',x,z)
        remember('TreeGuard',p)
    print("Old City wall-mounted groups",mounted)
    return len(groups),len(things)-before
