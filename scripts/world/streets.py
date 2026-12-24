"""Check sliding 100 m windows on generated roads and draw district close-ups."""
import json, re
from pathlib import Path
import subprocess
import numpy as np
from layout import world,pixels
from roadside import RADII,district,TOWNS

root = Path('assets/island')
data = json.loads((root/'island.json').read_text())
raw = np.fromfile(root/'things.bin','<f4')
props = raw[:6*data['things']].reshape(-1,6)
props = np.delete(props,[int(i) for i in data.get("mark_pitch",{})],axis=0)
houses = raw[6*data['things']:].reshape(-1,5)
roads = []
for road in data['roads']:
    if not road['edges']: continue
    line = np.array(road['line']).reshape(-1,5)[:,[0,2]]
    roads.append((road,line))

def old_city():
    # Include the original lamp and pole rows, and the main road extension.
    gd = Path('world/old_city.gd').read_text()

    points = [(33.85,60-i*30) for i in range(7)]+[(47,55-i*28) for i in range(7)]
    # Fixed placements in the square, bazaar and original main road.
    points.extend((float(x),float(z)) for x,z in re.findall(
        r'\["\w+", ([-.0-9]+), ([-.0-9]+),',gd.split('func _square()')[1].split('# The two 2 m')[0]))
    def coords(axis,start):
        rest = gd.split(f'for {axis} in [{start}',1)[1].split(']:')[0]
        return json.loads('['+start+rest+']')
    for sign in (-1,1):
        points.extend((40+sign*6.65,z) for z in coords('z','-114'))
        points.extend((x,-20+sign*5) for x in coords('x','-38'))
        key = 'WEST_STREET' if sign<0 else 'EAST_STREET'
        rows = json.loads(gd.split('const '+key+' := ')[1].split('\n\n')[0])
        points.extend((40+sign*d,z) for _,d,z in rows)
        points.extend((40+sign*(7-2*np.clip((abs(z)-126)/18,0,1)),z) for z in coords('z','-147'))
        points.extend((x,-20+sign*7) for x in coords('x','-146'))
    return points

def check():
    failures = []
    checked = 0
    # Keep the density measurement separate from the continuity test.
    # Count furniture only, excluding vegetation, decals and the start block.
    metres,items = np.zeros((2,2,2))
    fixed = old_city()
    for road,line in roads:
        half = road['wide']/2
        lengths = np.linalg.norm(np.diff(line,axis=0),axis=1)
        run = np.r_[0,lengths.cumsum()]
        # Project onto the closest segment, counting each object once.
        furniture = np.r_[props[:,0]>=20,np.zeros(len(fixed),bool)]
        pos = np.vstack((props[:,[1,3]],fixed))
        nearby = ((pos>=line.min(0)-half-12)&(pos<=line.max(0)+half+12)).all(1)
        pos,furniture = pos[nearby],furniture[nearby]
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
        segments = usable[:-1].copy()
        segments[np.intersect1d(np.arange(len(segments)),road['skip']+road['cuts'])] = False
        town = np.array([district(road['name'],*pixels(*point)) in TOWNS for point in line[:-1]])
        idx = np.clip(run.searchsorted(at,'right')-1,0,len(segments)-1)
        for area in (0,1):
            mask = segments & (town==area)
            metres[area] += lengths[mask].sum()
            for col,sign in enumerate((-1,1)):
                items[area,col] += np.count_nonzero(mask[idx]&furniture&(side*sign>=half)&(dist<=(half+12)**2))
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
    print('Metres per roadside prop by side, outside then town',np.round(metres/items,2))
    print('Street windows',checked,'shortfalls',len(failures),failures[:25])
    return failures

def views():
    """One 112 m plan per district. Yellow lamps, orange furniture, green planting."""
    def view(px,pz):
        x,z = world((px,pz))
        n = 336
        v,u = np.mgrid[:n,:n]/3-56
        # Use the exported land cover beneath buildings and street furniture.
        w,h = data['size']
        ground = np.memmap(root/'ground.bin','u1','r',offset=4*w*h,shape=(h,w))
        i,j = [np.rint((a-o)/data['step']).astype(int) for a,o in zip((x+u,z+v),data['origin'])]
        palette = np.array([[144,155,105],[224,201,140],[69,121,69],[133,105,77],
                            [122,118,108],[106,133,82],[161,145,129],[155,100,73],
                            [65,66,71],[168,162,153],[184,134,107],[157,146,132],
                            [182,152,76],[127,151,88],[126,155,88],[82,123,91]],dtype='u1')
        img = palette[ground[j,i]&127]
        img[(abs(x+u)<=150)&(abs(z+v)<=150)] = palette[10]
        def box(a,b,angle,w,d,color):
            dx,dz = u-(a-x),v-(b-z)
            c,t = np.cos(angle),np.sin(angle)
            img[(abs(dx*c-dz*t)<=w/2)&(abs(dx*t+dz*c)<=d/2)] = color
        def polygon(points,color):
            lo,hi = (points-[x,z]+56)*3, n
            i,j = np.clip(np.floor(lo.min(0)).astype(int),0,hi)
            k,l = np.clip(np.ceil(lo.max(0)).astype(int)+1,0,hi)
            if i>=k or j>=l: return
            a,b = u[j:l,i:k]+x,v[j:l,i:k]+z
            inside = np.zeros(a.shape,bool)
            for (x1,z1),(x2,z2) in zip(points,np.roll(points,1,axis=0)):
                if z1!=z2:
                    inside ^= ((z1>b)!=(z2>b))&(a<x1+(b-z1)*(x2-x1)/(z2-z1))
            img[j:l,i:k][inside] = color
        for shoulder,color in [(True,[211,193,156]),(False,[65,66,71])]:
            for road,line in roads:
                tangent = np.gradient(line,axis=0)
                normal = tangent[:,::-1]*[-1,1]/np.linalg.norm(tangent,axis=1)[:,None]
                width = np.full(len(line),road['wide']/2)
                town = np.array(road['edges'])&32
                if road['name']=='north_south':
                    width[road['skip']] = 6
                    town[road['skip']] = line[road['skip'],1]>=30
                if shoulder:
                    width += np.where(town,2.25,1.05)
                left,right = line+width[:,None]*normal,line-width[:,None]*normal
                for i in np.flatnonzero(np.linalg.norm(line[:-1]-[x,z],axis=1)<93):
                    if i not in road['cuts']:
                        polygon(np.array([left[i],left[i+1],right[i+1],right[i]]),color)
                if shoulder: continue
                for i,sign in road['marks']:
                    if np.linalg.norm(line[i]-[x,z])>84: continue
                    t = tangent[i]/np.linalg.norm(tangent[i])*sign
                    angle = np.arctan2(*t)
                    for shift in np.arange(-width[i]+.6,width[i],.85):
                        box(*(line[i]+t*1.45+normal[i]*shift),angle,.42,1.85,[243,237,210])
                    box(*(line[i]+t*3.34+sign*normal[i]*width[i]/2),angle,width[i],.28,[243,237,210])
            for node in data['junctions']:
                a,b = node['pos']
                if np.hypot(a-x,b-z)>110: continue
                arc = np.vstack([np.array(row).reshape(-1,4) for row in node['arcs']])
                offset = (2.25 if node['town'] else 1.05) if shoulder else 0
                polygon(arc[:,:2]+arc[:,2:]*offset,color)
                if not shoulder and node['radius']>=12:
                    img[(u+x-a)**2+(v+z-b)**2<(.4*node['radius'])**2] = [72,122,47]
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
