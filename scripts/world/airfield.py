"""Airside equipment and open service gates, in world metres."""
import math
import numpy as np


def furnish(things, sorts, ranges, roads, houses, kinds, sizes, height):
    occupied = np.array([(x,z) for _,x,_,z,*_ in things if -380<x<440 and 405<z<780])
    lines = np.vstack([np.column_stack((r['p'],np.full(len(r['p']),r['wide']/2))) for r in roads])
    lines = lines[(lines[:,1]>390)&(lines[:,1]<800)]
    plots = []
    for k,x,_,z,yaw in houses:
        if not (-380<x<440 and 405<z<780): continue
        w,d,_ = sizes[kinds[k]]
        plots.append((x,z,math.cos(yaw),math.sin(yaw),w/2,d))
    def clear(x,z,r):
        if np.min(np.hypot(lines[:,0]-x,lines[:,1]-z)-lines[:,2])<r+3: return False
        if np.min(np.hypot(occupied[:,0]-x,occupied[:,1]-z))<r+2: return False
        for a,b,c,s,w,d in plots:
            if abs((x-a)*c-(z-b)*s)<w+r and -d-r<(x-a)*s+(z-b)*c<r: return False
        return True
    def put(name,x,z,yaw,reach):
        if name not in sorts: sorts.append(name)
        ranges[name] = reach
        things.append((sorts.index(name),x,float(height(x,z)),z,yaw,1.))

    # Two drive-through entrances from the forecourt, a freighter gate
    # west of the hangars and a maintenance gate at the east end.
    for a,b,z in [(-304,-254,487),(-239,-75,487),(84,270,487),(284,328,487),(-304,328,735)]:
        for x in range(a+2,b-1,3):
            if clear(x,z,1.5) and abs(height(x,z)-1)<.001:
                put('MeshFence',x,z,0,80)
    for x in (-304,328):
        for z in range(490,733,3):
            if 650<z<726 or not clear(x,z,1.5) or abs(height(x,z)-1)>.001: continue
            put('MeshFence',x,z,math.pi/2,80)
    # Place service vehicles in the gaps between stands without blocking
    # the wing tips or the path from the nose to its jet bridge.
    sites = [('WindSock',-46,647,0,2,135), ('WindSock',292,647,math.pi,2,135),
             ('FuelPump',-142,541,0,1,65), ('GasCage',-146,541,0,1.4,60),
             ('Drum',-149,541,0,1,45), ('BaggageTug',85,592,1.57,3,65),
             ('LuggageTrolley',91,594,1.57,1,45), ('PalletStack',98,594,0,2,45),
             ('StairsTruck',-49,590,-1.57,3.4,65), ('FlightScreen',-24,550,0,1.4,45)]
    used = []
    for name,x,z,yaw,r,reach in sites:
        for dx,dz in sorted(((i,j) for i in range(-18,19,2) for j in range(-16,17,2)),key=lambda p:p[0]**2+p[1]**2):
            a,b = x+dx,z+dz
            if abs(height(a,b)-1)>.001 or not clear(a,b,r): continue
            if any(math.hypot(a-i,b-j)<r+w+.5 for i,j,w in used): continue
            if name in sorts and any(k==sorts.index(name) and math.hypot(a-i,b-j)<25 for k,i,_,j,*_ in things): continue
            used.append((a,b,r))
            put(name,a,b,yaw,reach)
            print(name,a,b)
            break
        else: raise ValueError(name)
