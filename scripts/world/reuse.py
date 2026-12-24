"""Place shared objects on suitable ground near their activities."""
import math
import numpy as np


def buildings(houses,kinds,sizes):
    sizes['chai_tapri'] = (2.7,1.5,2.5)
    # Vary the northern shopping street. The earlier shop pad is 13 m wide.
    for name,x,z in [('haveli',618,-369),('apartment',627,-315),('sweet_shop',664,-278),
                     ('garage',705,-228),('chai_tapri',649,-327)]:
        i = min((j for j,q in enumerate(houses) if kinds[q[0]]=='city_shops'),
                key=lambda j:math.dist((x,z),houses[j][1:4:2]))
        _,a,y,b,angle = houses[i]
        if name not in kinds: kinds.append(name)
        houses[i] = kinds.index(name),a,y,b,angle
    if 'fort_wall_broken' not in kinds: kinds.append('fort_wall_broken')
    for i,(k,x,y,z,angle) in enumerate(houses):
        if kinds[k]=='fort_wall' and i%9==0:
            houses[i] = kinds.index('fort_wall_broken'),x,y,z,angle


def furnish(data,things,ground,houses,grid,levels,water,gap):
    gx,gz = grid
    kinds,sorts = data['kinds'],data['sorts']
    xy = np.array(things)[:,[1,3]]
    plots = np.array([(x,z,math.cos(t),math.sin(t),*data['sizes'][kinds[k]][:2])
                      for k,x,_,z,t in houses])
    reserved = []
    def add(name,p,y,yaw=0,reach=60):
        if name not in sorts: sorts.append(name)
        data['prop_ranges'][name] = reach
        things.append((sorts.index(name),p[0],float(y),p[1],yaw,1.))
        reserved.append((name,p))
    def clear(name,p,r):
        if np.min(np.hypot(xy[:,0]-p[0],xy[:,1]-p[1]))<r+1: return False
        if any(math.dist(p,q)<(26 if k==name else r+2) for k,q in reserved): return False
        x,z,c,t,w,d = plots.T
        a,b = p[0]-x,p[1]-z
        return not np.any((abs(a*c-b*t)<w/2+r+1)&(abs(a*t+b*c+d/2)<d/2+r+1))
    def site(name,target,r,mask,yaw=0,floating=None):
        j,i = np.nonzero(mask & (abs(gx-target[0])<125)&(abs(gz-target[1])<125))
        for n in np.argsort((gx[j,i]-target[0])**2+(gz[j,i]-target[1])**2):
            p = np.array([gx[j[n],i[n]],gz[j[n],i[n]]])
            if not clear(name,p,r): continue
            y = ground(*p)
            edge = ground(*(p+np.array([[1,0],[-1,0],[0,1],[0,-1]])*r).T)
            if floating is None:
                if np.max(abs(edge-y))>(.42 if name in ('RopeBridge','FishingNet') else .15): continue
            else:
                y = water[j[n],i[n]]+floating
                if edge.max()>y-.2: continue
            add(name,p,y,yaw)
            return p
        raise ValueError((name,target))
    dry = (levels>water+.3)&(gap>6)
    for target in [(817,-693),(950,42),(550,-725)]:
        wet = (levels<water-.5)&(gap>10)
        boat = site('FishingBoat',target,3.4,wet,.24,-.23)
        site('Canoe',boat+[12,7],2.3,wet,-.3,-.18)
        site('Buoy',boat+[-17,12],.5,wet,0,-.14)
        # Lay the jetty along the local shore normal, with its landward
        # end on the bank. Stay on this water body even near the dam.
        surface = water[(gx==boat[0])&(gz==boat[1])].item()
        shore = (water==surface)&(gap>7)
        net = site('FishingNet',boat,1.1,dry&shore&(levels<water+8),.55)
        candidates = np.argwhere(shore & (levels<=surface) & (abs(gx-net[0])<55)&(abs(gz-net[1])<55))
        choices = []
        for j,i in candidates:
            for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
                if levels[j+b,i+a]<=surface+.1: continue
                t = (surface+.1-levels[j,i])/(levels[j+b,i+a]-levels[j,i])
                p = np.array([gx[j,i],gz[j,i]])+(5*t-1.5)*np.array([a,b])
                choices.append((math.dist(p,net),p,math.atan2(-b,a)))
        for _,p,yaw in sorted(choices,key=lambda q:q[0]):
            if clear('Jetty',p,1.65):
                add('Jetty',p,surface-.7,yaw)
                break
        else: raise ValueError(('Jetty',boat))
    for target in [(-467,31),(-437,-198),(714,-737)]:
        site('ClayStove',target,.5,dry)
        site('GrainBasket',target,.55,dry)
        site('WoodenGate',target,1.1,dry&(gap<12))
    for target in [(-158,-930),(-372,-585)]:
        site('CampTent',target,1.6,dry)
        site('TeaBasket',target,.4,dry)
    site('RoadBlock',(555,453),.6,dry&(gap<10))
    for x in range(-292,345,48):
        for z in (662,716):
            if clear('RunwayLight',(x,z),.32) and gap[round((z-gz[0,0])/5),round((x-gx[0,0])/5)]>1:
                add('RunwayLight',(x,z),ground(x,z),0,48)
    # A narrow trail crossing where the hill path cuts a gully.
    notch = (levels<np.minimum(np.roll(levels,1,1),np.roll(levels,-1,1))-.01)
    site('RopeBridge',(-360,-619),1.5,dry&notch)
    for road in data['roads']:
        if road['name'] not in ('beach_bridge','south_bridge'): continue
        p = np.column_stack([road['p'][:,0],road['y'],road['p'][:,1]])
        for i in np.flatnonzero(road['bridge'][:-1]):
            if not road['bridge'][i+1]: continue
            x,y,z = p[i,:3]
            dx,dy,dz = p[i+1,:3]-p[i,:3]
            angle = math.atan2(-dz,dx)
            if i%8==4 and ground(x,z)>y-9.3:
                add('BridgePillar',(x,z),y-9.3,angle+math.pi/2,160)
            if abs(dy)>.12 or i%8!=0: continue
            # A taller guard section on the outside face of the parapet.
            side = np.array([math.sin(angle),math.cos(angle)])
            add('BridgeRail',[x+dx/2,z+dz/2]+side*(road['wide']/2+.61),y+dy/2-.34,angle,100)
    # The raised centre replaces its palm. Keep the existing flower ring.
    x,z,y,r = max(data['rounds'],key=lambda q:q[3])
    things[:] = [q for q in things if not (sorts[int(q[0])]=='Palm' and math.dist((x,z),q[1:4:2])<1)]
    add('Fountain',(x,z),y+.49,0,130)
