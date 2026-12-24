"""Audit exported road geometry. Also runs the terrain and building checks in relief.py."""
from itertools import combinations
import numpy as np
from network import length, radii, radius
from streets import data,roads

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
            kerb = name in ('TactilePath','DrainGrate')
            datum = (h[i]+h[i+1])/2+(.14 if kerb else .02)
            assert abs(y-datum)<.001 and abs(np.tan(pitch)*np.linalg.norm(travel)+side*(h[i+1]-h[i]))<.002,name
            if name.startswith('Arrow'):
                assert offset@np.array([ahead[1],-ahead[0]])>0
                assert any(n==road['name'] and j+min(s,0)+3*s==i and s==side
                           for node in data['junctions'] for n,j,s in node['arms'])
            break
        else: raise AssertionError((name,x,z))
    assert len(pieces)==9
    for i,name in enumerate(data['sorts'][20:],20):
        if name in ('HighwayLamp','StreetLamp','Bollard','PowerPole','CrashBarrier','FootRail'): continue
        xy = props[props[:,0]==i][:,[1,3]]
        for j,pos in enumerate(xy):
            assert np.all(np.linalg.norm(xy[:j]-pos,axis=1)>=(150 if name=='StoneWell' else 25)-.001),name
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
            offset=np.array([-t[1],t[0]])*widths[name]/(2*np.linalg.norm(t))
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
    check_details()
    import relief
