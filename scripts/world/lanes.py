"""Bake directed left lanes and the connecting turns across the shared decks."""
import numpy as np
from layout import pixels
from roadside import district


def clear_turn(turn,node):
    """Fair the turn between the actual kerb normals and the centre island."""
    edges = [np.array(a).reshape(-1,4) for a in node['arcs']]
    # Resample through the mouth so even a short return turn has room.
    run=np.r_[0,np.linalg.norm(np.diff(turn,axis=0),axis=1).cumsum()]
    samples=np.linspace(0,run[-1],max(12,round(run[-1]/1.65)))
    path=np.stack([np.interp(samples,run,col) for col in turn.T],1)
    a,b=[np.vstack([arc[s] for arc in edges]) for s in (slice(None,-1),slice(1,None))]
    v=b[:,:2]-a[:,:2]
    p=path[1:-1]
    for step in range(24):
        if step<21: p[:]=.25*(path[:-2]+2*p+path[2:])
        delta=p[:,None]-a[:,:2]
        t=np.clip((delta*v).sum(2)/np.maximum((v*v).sum(1),1e-9),0,1)
        gap=delta-v*t[:,:,None]
        nearest=np.linalg.norm(gap,axis=2).argmin(1)
        i=np.arange(len(p))
        n=a[nearest,2:]*(1-t[i,nearest,None])+b[nearest,2:]*t[i,nearest,None]
        n/=np.linalg.norm(n,axis=1)[:,None]
        p-=n*np.maximum(0,1.53+(gap[i,nearest]*n).sum(1))[:,None]
        if node['radius']>=12:
            d=p-node['pos']
            p+=d*np.maximum(0,(node['radius']*.4+2.1)/np.linalg.norm(d,axis=1)-1)[:,None]
    return path


def lanes(roads,nodes):
    paths=[]
    for road in roads:
        name=road['name']
        if not road['edges']: continue
        arms=sorted((i,s,k) for k,node in enumerate(nodes) for n,i,s in node['arms'] if n==name)
        for (a,s,start),(b,_,end) in zip(arms,arms[1:]):
            if s<0: continue
            p=road['p'][a:b+1]
            t=np.gradient(p,axis=0)
            left=t[:,::-1]*[1,-1]/np.linalg.norm(t,axis=1)[:,None]
            zone=district(name,*pixels(*p[len(p)//2]))
            for sign in (1,-1):
                offset=road['wide']*.25
                if name=='ring' and zone=='City': offset+=.35
                if name=='north_south':
                    # The hand-built street tapers from 12 m to 8 m at its ends.
                    offset = (offset+np.clip((150-abs(p[:,1]))/20,0,1))[:,None]
                if 'toll' in road:
                    approach = np.clip((9-abs(np.arange(a,b+1)-road['toll']))/6,0,1)
                    offset = (offset+(6.7-offset)*approach)[:,None]
                x,z=(p+left*sign*offset).T
                y=road['y'][a:b+1]+.02
                xyz=np.column_stack([x,y,z])[::sign]
                paths.append(dict(road=name,zone=zone,start=start if sign==1 else end,
                                  end=end if sign==1 else start,p=xyz))
    def unit(d): return d/np.linalg.norm(d)
    for lane in paths:
        node=nodes[lane['end']]
        p=lane['p'][:,[0,2]]
        f=unit(p[-1]-p[-2])
        def merit(other):
            r=other['p'][:,[0,2]]
            return f@unit(r[1]-r[0])
        choices=[q for q in paths if q['start']==lane['end']]
        target=max(choices,key=merit)
        lane['next']=next(i for i,q in enumerate(paths) if q is target)
        q=target['p'][:,[0,2]]
        g=unit(q[1]-q[0])
        a,b=p[-1],q[0]
        centre=np.array(node['pos'])
        if node['radius']:
            # Clockwise in map coordinates. Stay outside the planted disk.
            u,v=[np.arctan2(z,x) for x,z in (a-centre,b-centre)]
            sweep=(v-u)%(2*np.pi)
            radius=node['radius']*.4+2.65
            angles=np.linspace(u+.38,u+sweep-.38,max(4,int(radius*sweep/2)))
            arc=centre+radius*np.stack([np.cos(angles),np.sin(angles)],1)
            turn=np.vstack((a,a+4*f,arc,b-4*g,b))
            for _ in range(3): turn[1:-1]=.25*(turn[:-2]+2*turn[1:-1]+turn[2:])
        else:
            t=np.linspace(0,1,14)[:,None]
            d=np.linalg.norm(b-a)*.44
            turn=(1-t)**3*a+3*t*(1-t)**2*(a+d*f)+3*t*t*(1-t)*(b-d*g)+t**3*b
        turn=clear_turn(turn,node)
        lane['mouth']=len(p)-1
        lane['turn']=np.column_stack([turn[1:-1,0],np.full(len(turn)-2,node['y']+.02),turn[1:-1,1]])
    for lane in paths:
        line=np.vstack([lane['p'],lane.pop('turn'),paths[lane['next']]['p'][0]])
        lane['xyz']=np.rint(line*[10,100,10]).astype(int).ravel().tolist()
    for lane in paths: del lane['p']
    return paths
