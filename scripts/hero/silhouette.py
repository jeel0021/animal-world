"""Check front and side contours on every row in the painted body's coordinates.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/silhouette.py -- Peahen Rhino
"""
from pathlib import Path
import sys
import bpy
import numpy as np

root = Path.cwd()
sys.path.insert(0,str(root/'scripts/hero'))
from fit import mask
from specs import SPECS, SIZES


def profile(key,sole,top):
    """The first profile in the turnaround. Register the centre of the hips and the sole."""
    path = root/f'concept/people/npc_{key}_views.webp'
    if not path.exists(): return None
    m = mask('../people/npc_'+key,'views',.03)
    return align(m[:,:int(m.shape[1]*.285)],sole,top)


def align(m,sole,top):
    rows = np.flatnonzero(m.sum(1)>3)
    k = (rows[-1]+1-rows[0])/(sole-top)
    sample = m[np.clip(np.rint(rows[-1]+1-(sole-np.arange(sole))*k).astype(int),0,len(m)-1)]
    left = sample.argmax(1)
    right = sample.shape[1]-sample[:,::-1].argmax(1)
    mid = np.median((left+right)[sole//2:sole//2+50])/2
    return np.stack([left-mid,right-mid],axis=1)/k


def collar(side,neck,throat=False):
    """Beside the throat the side drawing shows the snout and the hair. Keep the collar within the chest and the back below it."""
    side = side.copy(); rows = slice(max(0,neck-34),neck+60); below = side[neck+60:neck+100]
    side[rows,0] = np.maximum(side[rows,0],below[:,0].min()); side[rows,1] = np.minimum(side[rows,1],below[:,1].max())
    if throat:      # the chest leans back towards the throat, so nothing stands out under the chin
        y = np.arange(max(0,neck-34),neck+34); side[y,0] = np.minimum(np.maximum(side[y,0],below[:,0].min()+(neck+34-y)*.75),side[y,1]-12)
    return side


def bounds(points,edges,rows):
    """Exact line intersections of mesh edges, including long triangles."""
    span = np.full((rows,2),[np.inf,-np.inf])
    a,b = points[edges].transpose(1,0,2)
    for y in range(rows):
        active = (a[:,1] > y) != (b[:,1] > y)
        if not active.any(): continue
        p,q = a[active],b[active]
        hit = p[:,0]+(q[:,0]-p[:,0])*(y-p[:,1])/(q[:,1]-p[:,1])
        span[y] = hit.min(),hit.max()
    return span


def fit_depth(verts,wts,faces,side,sole,s,neck,front,cx,head=0,whole=False,moved=lambda row: 0):
    """Fit the side drawing at each row without changing front or back width. moved(row): how far the legs stand outside of the drawing, in its pixels. The first points are the head: its lower edge closes inside the neck."""
    points = np.array([v[:] for v in verts])/s
    points[:,2] = sole-points[:,2]
    edges = np.array([(f[i-1],v) for f in faces for i,v in enumerate(f)])
    span = bounds(points[:,[1,2]],edges,sole)
    for i,v in enumerate(verts):
        owner = max(wts[i],key=wts[i].get)
        if owner.startswith(('LowerArm','Hand','Middle','Index','Pinky','Ring','Thumb')): continue
        if i<head and (points[i,2]>neck-32 or whole): continue
        row = round(points[i,2])
        if sole-180 < row < sole:
            # The cuffs and the ankle shaft must taper together, even on narrow hooves.
            x = np.flatnonzero(front[row,cx:])
            if len(x):
                outside = x[-1]+2+moved(row)
                width = abs(v.x)/s
                v.x = np.sign(v.x)*s*min(width,outside+max(0,10-(row-sole+180)*.1))
        if row<neck-32 or row>=sole-15: continue
        l,r = span[row]
        a,b = side[row]
        if not np.isfinite(l) or r-l<4: continue
        amount = min(1,(row-neck+32)/24,(sole-15-row)/31)
        v.y += (s*(a+(b-a)*min(1,max(0,(points[i,1]-l)/(r-l))))-v.y)*amount


def finish_profile(ob, profile, sole, s, neck):
    """Cut narrow horizontal sections across abrupt changes at a chin or cuff."""
    import bmesh
    groups = {g.index for g in ob.vertex_groups if g.name.startswith('Tail')}
    tail = {v.index for v in ob.data.vertices if v.groups and max(v.groups, key=lambda g: g.weight).group in groups}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    def point(v): return sole-v.co.z/s
    def intersection(row):
        return [(e,(row-y)/(z-y)) for e in bm.edges
                if e.verts[0].index not in tail and e.verts[1].index not in tail
                and ((y:=point(e.verts[0]))>row) != ((z:=point(e.verts[1]))>row)]
    def depth(e,t): return (e.verts[0].co.y*(1-t)+e.verts[1].co.y*t)/s
    for _ in range(12):
        a = np.array([[v.co.y/s, point(v)] for v in bm.verts])
        bm.verts.index_update()
        edges = np.array([[v.index for v in e.verts] for e in bm.edges if e.verts[0].index not in tail and e.verts[1].index not in tail])
        span = bounds(a,edges,sole)
        delta = abs(span-profile)
        delta[:neck+60] = delta[sole-47:] = 0       # the head has its own shape
        row,col = np.unravel_index(delta.argmax(),delta.shape)
        if delta[row,col]<13: break
        target = profile[row,col]
        sign = 1 if col else -1
        # Add a ring only to the faces that cross the measured boundary.
        pairs = intersection(row)
        boundary = span[row,col]
        level = min(target*sign,boundary*sign)-3
        selected = [e for e,t in pairs if depth(e,t)*sign>=level]
        faces = {f for e in selected for f in e.link_faces}
        geom = [*faces,*{e for f in faces for e in f.edges},*{v for f in faces for v in f.verts}]
        bmesh.ops.bisect_plane(bm,geom=geom,plane_co=(0,0,(sole-row)*s),plane_no=(0,0,1),dist=.00002)
        ring = [v for v in bm.verts if abs(point(v)-row)<.05]
        if not ring: continue
        edge = max(v.co.y*sign/s for v in ring)
        for v in ring:
            k = max(0,1-(edge-v.co.y*sign/s)/36)
            if k: v.co.y += (target-sign*edge)*k*s
            if (v.co.y/s-target)*sign>0: v.co.y = target*s
    bm.to_mesh(ob.data)
    bm.free()


def shape(person):
    from build_person import PEOPLE, OUTFITS
    name = person.removesuffix('Street')
    if name in PEOPLE:
        c = PEOPLE[name]
        key = SIZES[c['size']].lower()
        front = read(root/f"concept/people/npc_{c['pic']}.webp")
        front = front[:,:front.shape[1]//2]
        rows = np.flatnonzero(front.sum(1)>3)
        top,sole = rows[0],rows[-1]+1
        side = profile(c['pic'],sole,top)
        return 'people',front,side,c['cx'],c['head'][1],c['arm'][1][1],sole,SPECS[key]['s']
    outfit = OUTFITS.get(name)
    key = outfit['hero'].lower() if outfit else name.lower()
    spec = SPECS[key]
    pic = outfit['pic'] if outfit else key
    front = mask(pic,'body')
    front = front[:,:front.shape[1]//2]
    side = mask(pic,'side') if outfit else mask(key,'parts')[:640,:500]
    sole = spec['sole']
    return ('outfits' if outfit else 'heroes'),front,align(side,sole,np.flatnonzero(front.sum(1)>3)[0]),(outfit['cx'] if outfit else spec['front_cx']),spec['neck_y'],(outfit['arm'][1][1] if outfit else spec['armF'][1][1]),sole,spec['s']


def read(path):
    from outline import figure
    im = bpy.data.images.load(str(path))
    w,h = im.size
    p = np.array(im.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]
    bpy.data.images.remove(im)
    return figure(p,.03 if 'people' in str(path) else .07)


def check(name):
    folder,front,side,cx,neck,wrist,sole,s = shape(name)
    path = root/f'blender/{folder}/{name}.blend'
    if '--old' in sys.argv: path = root/f'tmp/old/{name}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    body = next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature())
    arm = body.find_armature()
    points = np.array([v.co[:] for v in body.data.vertices])/s
    points[:,2] = sole-points[:,2]
    edges = np.array([e.vertices[:] for e in body.data.edges])
    limit = .02*(sole-np.flatnonzero(front.sum(1)>3)[0])
    errors = []
    for sd in 'LR':
        x,_,z = arm.data.bones['UpperArm'+sd].head_local/s
        if not front[round(sole-z),round(cx+x)]: errors.append('shoulder'+sd)
    y = np.arange(sole)
    for ax,tag in enumerate(('front','side')):
        if ax and side is None:
            errors.append('missing profile')
            continue
        expected = side if ax else np.stack([front.argmax(1)-cx,front.shape[1]-front[:,::-1].argmax(1)-cx],axis=1)[:sole]
        # Below the cuffs use only the torso and legs. Test the arms above the cuffs separately.
        trunk = edges[(np.abs(points[edges,0])<168).all(1)] if not ax else edges
        actual = bounds(points[:,[ax,2]],trunk,sole)
        if not ax:
            silhouette = bounds(points[:,[0,2]],edges,sole)
            actual[:wrist-14] = silhouette[:wrist-14]
            for i in range(wrist-14, min(wrist+145,sole)):
                # The gap between the trousers is part of the silhouette.
                # Keep both legs when the central painted run splits.
                block = np.flatnonzero(front[i,cx-168:cx+168])-168
                expected[i] = block[0],block[-1]
            # A drawing sometimes ends a pixel earlier on one sole. Register
            # the last row of each foot separately against the common floor.
            for foot,half in enumerate((front[:,:cx],front[:,cx:])):
                end = np.flatnonzero(half.sum(1)>2)[-1]+1
                if end<sole:
                    expected[sole-40:,foot] = expected[end-40:end,foot].copy()
        test = y >= neck+8
        diff = np.max(abs(actual-expected),axis=1)
        worst = np.where(test,diff,0).argmax()
        print('OUTLINE',name,tag,round(diff[worst],1),'px at',worst,'limit',round(limit,1),np.round(actual[worst]),np.round(expected[worst]))
        if '--detail' in sys.argv:
            for i in np.flatnonzero(test & (diff>limit))[::6]:
                print(tag,i,np.round(actual[i]),np.round(expected[i]))
        if diff[worst]>limit: errors.append(tag)
    print('RESULT',name,errors or 'OK',flush=True)
    return errors


if __name__ == '__main__':
    from build_person import PEOPLE,OUTFITS
    names = [n for n in sys.argv[sys.argv.index('--')+1:] if not n.startswith('--')] or [*SIZES.values(),*OUTFITS,*PEOPLE]
    bad = [name for name in names if check(name)]
    if bad: raise ValueError(bad)
