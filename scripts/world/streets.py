"""Check sliding 100 m windows on generated roads and draw district close-ups."""
import json, re
from pathlib import Path
import subprocess
import numpy as np
from layout import world
from roadside import RADII

root = Path('assets/island')
data = json.loads((root/'island.json').read_text())
raw = np.fromfile(root/'things.bin','<f4')
props = raw[:6*data['things']].reshape(-1,6)
houses = raw[6*data['things']:].reshape(-1,5)
roads = []
for road in data['roads']:
    if not road['edges']: continue
    line = np.array(road['line']).reshape(-1,5)[:,[0,2]]
    roads.append((road,line))

def old_city():
    # Include the original lamp and pole rows, and the main road extension.
    gd = Path('world/old_city.gd').read_text()
    rows = json.loads(gd.split('const SOUTH_STREET := ')[1].split('\n\n')[0])
    points = [(33.2,60-i*30) for i in range(7)]+[(47,62-i*28) for i in range(7)]
    # Fixed placements in the square, bazaar and original main road.
    points.extend((float(x),float(z)) for x,z in re.findall(
        r'\["\w+", ([-.0-9]+), ([-.0-9]+),',gd.split('func _square()')[1].split('# The two 2 m')[0]))
    def coords(axis,start):
        rest = gd.split(f'for {axis} in [{start}',1)[1].split(']:')[0]
        return json.loads('['+start+rest+']')
    for sign in (-1,1):
        points.extend((40+sign*6.65,z) for z in coords('z','-114'))
        points.extend((x,-20+sign*5) for x in coords('x','-38'))
        points.extend((40+sign*d,z) for _,d,z in rows)
        points.extend((40+sign*7,z) for z in coords('z','-147'))
        points.extend((x,-20+sign*7) for x in coords('x','-146'))
    return points

def check():
    failures = []
    checked = 0
    for road,line in roads:
        half = road['wide']/2
        lengths = np.linalg.norm(np.diff(line,axis=0),axis=1)
        run = np.r_[0,lengths.cumsum()]
        # Project onto the closest segment, counting each object once.
        pos = np.vstack((props[:,[1,3]],old_city()))
        pos = pos[((pos>=line.min(0)-half-12)&(pos<=line.max(0)+half+12)).all(1)]
        dist = np.full(len(pos),np.inf)
        at,side = np.zeros((2,len(pos)))
        for i,((x,z),(dx,dz)) in enumerate(zip(line,np.diff(line,axis=0)/lengths[:,None])):
            a,b = pos[:,0]-x,pos[:,1]-z
            t = np.clip(a*dx+b*dz,0,lengths[i])
            d = (a-t*dx)**2+(b-t*dz)**2
            hit = d<dist
            dist[hit],at[hit],side[hit] = d[hit],run[i]+t[hit],(b*dx-a*dz)[hit]
        usable = np.ones(len(line),bool)
        usable[road['bridge']] = False
        for seg in np.split(run,np.flatnonzero(np.diff(usable))+1):
            if not usable[np.searchsorted(run,seg[0])] or np.ptp(seg)<100: continue
            for sign in (-1,1):
                q = np.sort(at[(side*sign>=half)&(dist<=(half+12)**2)])
                # Counts can drop only when a thing leaves the trailing edge.
                starts = np.r_[seg[0],q[(q>=seg[0])&(q<seg[-1]-100)]+1e-6]
                counts = np.searchsorted(q,starts+100,'right')-np.searchsorted(q,starts)
                checked += len(starts)
                if counts.min()<6:
                    worst = starts[counts.argmin()]
                    failures.append((road['name'],sign,int(counts.min()),round(worst),line[np.searchsorted(run,worst+50)].tolist()))
    print('Street windows',checked,'shortfalls',len(failures),failures[:25])
    return failures

def views():
    """One 112 m plan per district. Yellow lamps, orange furniture, green planting."""
    def view(px,pz):
        x,z = world((px,pz))
        n = 336
        v,u = np.mgrid[:n,:n]/3-56
        img = np.full((n,n,3),[144,155,105],dtype='u1')
        def box(a,b,angle,w,d,color):
            dx,dz = u-(a-x),v-(b-z)
            c,t = np.cos(angle),np.sin(angle)
            img[(abs(dx*c-dz*t)<=w/2)&(abs(dx*t+dz*c)<=d/2)] = color
        for road,line in roads:
            half = road['wide']/2
            for i in np.flatnonzero(np.linalg.norm(line[:-1]-[x,z],axis=1)<93):
                a,b = (line[i]+line[i+1])/2
                dx,dz = line[i+1]-line[i]
                angle = np.arctan2(dx,dz)
                town = road['edges'][i]&32
                if i in road['skip']:
                    if road['name']=='north_south' and b>=30: half=6
                    else: town=False
                box(a,b,angle,2*half+(4.5 if town else 2.1),4.4,[211,193,156])
                box(a,b,angle,half*2,4.35,[65,66,71])
        for k,a,_,b,angle in houses:
            name = data['kinds'][int(k)]
            if np.hypot(a-x,b-z)>100 or name=='cricket_ground': continue
            w,d,_ = data['sizes'][name]
            box(a-np.sin(angle)*d/2,b-np.cos(angle)*d/2,angle,w,d,[132,75,52])
        for k,a,_,b,angle,size in props[np.hypot(props[:,1]-x,props[:,3]-z)<81]:
            name = data['sorts'][int(k)]
            r = max(.65,RADII.get(name,1.1)) if k>=20 else (2.1 if k<8 else .65)
            i,j = round((a-x+56)*3),round((b-z+56)*3)
            m = round(r*3)
            part = np.s_[max(0,j-m):max(0,j+m+1),max(0,i-m):max(0,i+m+1)]
            color = ([249,215,52] if 'Lamp' in name else [237,107,32]) if k>=20 else [34,91,42]
            img[part][(u[part]-a+x)**2+(v[part]-b+z)**2<=r*r] = color
        for a,b in old_city():
            if abs(a-x)<56 and abs(b-z)<56: box(a,b,0,1.4,1.4,[239,114,41])
        return img
    panels = [(491,740),(735,630),(738,812),(140,540),(740,938),(480,933),
              (250,687),(170,482),(535,107),(950,614),(450,1262),(460,257)]
    grid = np.vstack([np.hstack([view(*p) for p in panels[i:i+3]]) for i in range(0,12,3)])
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                    '-s','1008x1344','-i','-','-frames:v','1','tmp/streets.png'],input=grid.tobytes(),check=True)

if __name__=='__main__':
    views()
    assert not check()
