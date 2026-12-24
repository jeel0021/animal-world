"""Inspect a single assembled vehicle. Run in Blender with Traffic.blend open and -- CityBus etc."""
import sys
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

sys.path.insert(0,str(Path.cwd()/'scripts/models'))
from traffic import FLEET, picture

name = sys.argv[-1]
_,kind,length,width,height,_,axles,bounds = next(a for a in FLEET if a[0]==name)
out = Path.cwd()/'tmp/traffic'/name
out.mkdir(parents=True,exist_ok=True)
near = [o for o in bpy.data.objects[name].children if o.type=="MESH" and "__" not in o.name]
far = [bpy.data.objects[name+'_Far']]
tex = bpy.data.images['Traffic']
n = tex.size[0]
rgb = np.empty((n,n,4),np.float32)
tex.pixels.foreach_get(rgb.ravel())
source = picture('vehicles/traffic_'+kind+'.webp')


def write(file,arr):
    h,w = arr.shape[:2]
    im = bpy.data.images.new(file,w,h)
    a = np.ones((h,w,4),np.float32)
    a[:,:,:3] = arr[::-1]
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = str(out/(file+'.png'))
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def mesh(objects,spin=False):
    triangles = []
    for o in objects:
        m = o.data
        transform = o.matrix_world
        if spin:
            transform = transform @ Matrix.Rotation(np.pi/4,4,'X')
        xyz = np.array([transform@v.co for v in m.vertices])
        uv = np.array([l.uv for l in m.uv_layers.active.data])
        triangles.extend(np.column_stack((xyz[list(p.vertices)],uv[list(p.loop_indices)])) for p in m.polygons)
    return np.array(triangles)


def project(tri,axes,scale,center,shape,ground=False,perspective=False):
    h,w = shape
    a = (tri[:,:,:3]-center)@np.array(axes).T
    if perspective:
        a[:,:,:2] *= 40/(40-a[:,:,2:])
    a[:,:,:2] = a[:,:,:2]*scale+[w/2,h/2]
    depth = np.full(shape,-np.inf)
    view = np.full((h,w,3),.94,np.float32)
    if ground:
        view[int(h/2+center[2]*scale):] = .76
    # Orthographic triangle coverage, with a z-buffer for all overlapping parts.
    for pts,uv in zip(a,tri[:,:,3:]):
        x,y,z = pts[0]
        (dx,dy,dz),(ex,ey,ez) = pts[1:]-pts[0]
        det = dx*ey-dy*ex
        if abs(det)<1e-8:
            continue
        l,t = np.maximum(np.floor(pts[:,:2].min(0)).astype(int),0)
        r,b = np.minimum(np.ceil(pts[:,:2].max(0)).astype(int),[w,h])
        if r<=l or b<=t:
            continue
        xx = np.arange(l,r)+.5-x
        yy = np.arange(t,b)[:,None]+.5-y
        u,v = (ey*xx-ex*yy)/det,(dx*yy-dy*xx)/det
        d = z+u*dz+v*ez
        j,i = np.where((u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(d>depth[t:b,l:r]))
        if not len(i):
            continue
        depth[j+t,i+l] = d[j,i]
        weights = np.column_stack((1-u[j,i]-v[j,i],u[j,i],v[j,i]))
        if perspective:
            weights /= 40-pts[:,2]
            weights /= weights.sum(1,keepdims=True)
        st = weights@uv
        s,f = (st*n).astype(int).clip(0,n-1).T
        normal = np.cross(pts[1]-pts[0],pts[2]-pts[0])
        normal[:2] /= scale
        normal[2] /= np.prod(np.broadcast_to(scale,2))
        shade = .73+.31*abs(normal@[-.4,-.5,.77])/np.linalg.norm(normal)
        view[j+t,i+l] = rgb[f,s,:3]*shade
    return view,np.isfinite(depth)


def camera(direction):
    d = Vector(direction).normalized()
    u = Vector((0,0,1)).cross(d).normalized() if abs(d.z)<1 else Vector((0,1,0))
    return np.array([u,u.cross(d),d])


def outline(mask):
    # Flood the connected studio background one horizontal run at a time.
    # Interior paint, windows and highlights are not silhouette edges.
    runs = [np.flatnonzero(np.diff(row,prepend=False,append=False)).reshape(-1,2)
            for row in ~mask]
    outside = np.zeros_like(mask)
    pending = [(0,0,mask.shape[1])]
    while pending:
        y,left,right = pending.pop()
        if outside[y,left]:
            continue
        outside[y,left:right] = True
        for row in (y-1,y+1):
            if 0<=row<len(runs):
                for l,r in runs[row]:
                    if l<right and left<r and not outside[row,l]:
                        pending.append((row,l,r))
    return mask & np.logical_or.reduce([np.roll(outside,k,axis)
                                       for axis in (0,1) for k in (-1,1)])


def distance(a,b,scale,other=None):
    def points(m,scale):
        y,x = np.where(m)
        return list(zip((x-419.5)/scale[0],(y-209.5)/scale[1],np.zeros(len(x))))
    p,q = points(a,scale),points(b,scale if other is None else other)
    tree = KDTree(len(p))
    for i,v in enumerate(p):
        tree.insert(v,i)
    tree.balance()
    return max((tree.find(v)[2]*100,v) for v in q)


def overlay(tri):
    diffs = {}
    outlines = {}
    panels = []
    for key,(l,t,r,b),direction in zip('RLFBT',bounds,[(1,0,0),(-1,0,0),(0,-1,0),(0,1,0),(0,0,1)]):
        size = (length,height) if key in 'RL' else (length,width) if key=='T' else (width,height)
        scale = np.array([(r-l)/size[0],(b-t)/size[1]])
        axes = camera(direction)
        if key=='T':
            axes[1] *= -1
        panel = np.full((420,840,3),.49,np.float32)
        x,y = 420-(l+r)//2,210-(t+b)//2
        # Include mirrors outside the body box, stopping at sheet dividers.
        left,right = (4,764) if l<768 else (772,1532)
        top,bottom = (3,337) if key in 'RL' else (688,1021) if key=='T' else (346,678)
        if kind=='tanker':
            top,bottom = (3,327) if key in 'RL' else (696,1021) if key=='T' else (334,689)
        left,right = max(left,-x),min(right,840-x)
        panel[top+y:bottom+y,left+x:right+x] = source[top:bottom,left:right]
        _,sil = project(tri,axes,scale,[0,0,height/2],panel.shape[:2])
        ref = (abs(panel-.49).max(2)>.09)
        # Suppress isolated speckles.
        ref &= sum(np.roll(ref.astype(int),s,a) for a in (0,1) for s in (-1,1))>=2
        a,b = outline(ref),outline(sil)
        outlines[key] = a,scale
        gap,point = max(distance(a,b,scale),distance(b,a,scale))
        diffs[key] = round(gap,2)
        x0,y0 = np.round(np.array(point[:2])*scale+[419.5,209.5]).astype(int)
        yy,xx = np.ogrid[:420,:840]
        panel[abs(np.hypot(xx-x0,yy-y0)-8)<1] = [1,.15,.3]
        panel[a] = [1,.72,0]
        panel[b] = [0,1,1]
        panels.append(panel)
    write('overlay',np.vstack(panels))
    lower = {}
    for first,second in ('RL','FB'):
        a,s = outlines[first]
        b,t = outlines[second]
        b = b[:,::-1]
        lower[first+second] = round(max(distance(a,b,s,t),distance(b,a,t,s))[0]/2,2)
    return diffs,lower


def inspect():
    tri,low = mesh(near),mesh(far)
    xyz = tri[:,:,:3].reshape(-1,3)
    center = [0,0,height/2]
    data = dict(near=len(tri),far=len(low),dimensions=np.ptp(xyz.astype(float),0).round(4).tolist(),
                wheels={})
    data["cm"],data["lower"] = overlay(tri)
    if '--overlay' in sys.argv:
        record = json.loads((out/'measure.json').read_text())
        record['cm'] = data['cm']
        record['lower'] = data['lower']
        (out/'measure.json').write_text(json.dumps(record,indent=2))
        print('OUTLINE',name,data['cm'])
        return
    corners = []
    for direction in [(1,-1,.52),(-1,-1,.52),(-1,1,.52),(1,1,.52),(0,0,1),(0,0,-1)]:
        axes = camera(direction)
        extent = abs((xyz-center)@axes.T).max(0)
        scale = min(740/extent[0],445/extent[1])
        corners.append(project(tri,axes,scale,center,(960,1560))[0])
    write('corners',np.vstack([np.hstack(corners[i:i+2]) for i in range(0,6,2)]))
    write('40m',np.vstack([np.hstack([project(m,camera(d),1920/40,center,(280,600),perspective=True)[0]
                                      for m in (tri,low)]) for d in [(1,0,0),(-1,-1,.35),(1,1,.35)]]))
    rows = []
    for ob in sorted(near,key=lambda o:o.name):
        if '_Wheel_' not in ob.name:
            continue
        hub = np.array(ob.location,dtype=float)
        vertices = np.array([v.co for v in ob.data.vertices],dtype=float)
        radius = np.linalg.norm(vertices[:,1:],axis=1)
        rings = [radius[np.isclose(vertices[:,0],x,atol=1e-6)] for x in np.unique(vertices[:,0])]
        assert len(rings)==6 and min(map(len,rings))>=14
        error = max(np.ptp(r)/r.mean() for r in rings)
        assert error<.01 and abs(hub[2]-radius.max())<1e-5 and abs((vertices[:,2]+hub[2]).min())<1e-5
        data['wheels'][ob.name.split('_Wheel_')[1]] = [*hub.round(5),round(error*100,6)]
        sign = 1 if hub[0]>=0 else -1
        rows.append(np.hstack([project(mesh([ob],spin),camera(d),186/hub[2],hub,(420,440),True)[0]
                               for d,spin in [((sign,0,0),False),((-sign,0,0),False),
                                              ((sign,-1,0),False),((sign,0,0),True)]]))
    write('wheels',np.vstack(rows))
    print('MEASURE',name,data)
    (out/'measure.json').write_text(json.dumps(data,indent=2,default=float))


inspect()
