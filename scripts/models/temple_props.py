"""Two garden meshes in a shared set. Run in background from the project root."""
import sys
from pathlib import Path
from math import cos, sin, tau, pi
import numpy as np
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, V, material, painted, picture, pivot, save, spread, start, studio


# Sections run continuously from the seated haunches through the chest,
# cheek and brow. The last column is the relief at the centre of the face.
PROFILE = [
    (336,69,-10,95,0),(322,78,-12,105,0),(303,83,-14,111,0),
    (279,87,-25,114,0),(254,85,-41,110,0),(235,78,-58,101,3),
    (218,68,-71,88,6),(196,65,-83,67,6),(176,72,-91,48,3),
    (152,76,-94,36,0),(141,74,-87,33,6),(134,74,-84,31,19),
    (124,73,-84,29,23),(115,71,-85,25,28),(105,70,-85,22,32),
    (98,69,-85,20,29),(91,67,-85,17,20),(83,65,-87,14,11),
    (76,62,-90,10,8),(67,57,-86,5,7),(57,53,-79,-2,3),
    (46,43,-71,-11,0),(38,29,-61,-19,0),(33,12,-49,-29,0)]


def carving(crops,masks):
    # Bake the four drawings onto the same sections as the sculpture.
    # Feather across the carved locks, leaving the face entirely frontal.
    angle,y = np.meshgrid(np.linspace(0,tau,529),np.arange(33,337))
    rows = np.array(PROFILE[::-1]).T
    width,f,b,relief = [np.interp(y,rows[0],r) for r in rows[1:]]
    c = np.cos(angle)
    x = width*np.sin(angle)
    z = (b+f)/2-(b-f)*c/2-relief*np.maximum(0,c)**9
    face = np.clip((c-.34)/.33,0,1)
    back = np.clip((-c-.52)/.36,0,1)
    side = 1-face-back
    total = np.zeros_like(y,dtype=float)
    rgb = np.zeros((*y.shape,3))
    for key,u,w in [('face',x,face),('tail',-x,back),
                    ('flank',z,side*(x>=0)),('mane',-z,side*(x<0))]:
        col = np.rint(136+u).astype(int)
        w = w*masks[key][y-25,col]
        rgb += crops[key][0][y-25,col]*w[:,:,None]
        total += w
    mask = total>0
    rgb /= np.maximum(total[:,:,None],1e-8)
    crops['body'] = spread(rgb,16,mask),0,0,529,304,1
    masks['body'] = mask


def garden_atlas():
    crops, masks = {}, {}
    for suffix, pair in [('', ('face','flank')), ('_back', ('tail','mane')),
                         ('_top', ('crown','roots'))]:
        sheet = picture('props/temple_props'+suffix+'.webp')
        grey = studio(sheet)
        for j,key in enumerate(pair):
            def cut(label,l,t,r,b,detail):
                t += j*512
                b += j*512
                rgb = sheet[t:b,l:r]
                masks[label] = painted(rgb,grey)
                crops[label] = spread(rgb,12,masks[label]),l,t,r,b,detail
            if key=='crown':
                cut(key,80,124,304,388,1)
                # The plan shows bare top stone beside the paws. Tile that
                # sample at native scale under the body, without painting
                # another figure onto the exposed pedestal.
                tile = sheet[331:358,106:128]
                tile = np.concatenate([tile,tile[:,::-1]],axis=1)
                tile = np.concatenate([tile,tile[::-1]],axis=0)
                crops['cap'] = np.tile(tile,(4,5,1))[:212,:178],0,0,178,212,.65
                masks['cap'] = np.ones((212,178),bool)
            elif key!='roots':
                cut(key,56,25,328,486,1)
            if key=='face':
                cut('bark',555,406,595,449,1)

            # The small inter-leaf gaps in the drawings reveal deeper leaves
            # on a solid canopy. Extend the nearest leaf up to each gap.
            src = sheet[j*512+56:j*512+451,390:763]
            leaf = (src.max(2)-src.min(2))>.11
            crops['leaf_'+key] = (spread(src,12,leaf),)
            masks['leaf_'+key] = leaf
            if suffix=='_top':
                cut('cap_'+key,544,216,608,280,1)
                if key=='crown':
                    # Project the pole directly so no petal straddles a UV singularity.
                    crops['cap_crown'] = crops['leaf_crown'][0][61:319,56:314],0,0,258,258,.9
                    masks['cap_crown'] = leaf[61:319,56:314]
    # Bake a continuous spherical wrap from the six orthographic projections.
    # Blend only where two views are equally close to the foliage normal.
    az,el = np.meshgrid(np.linspace(0,tau,960), np.linspace(0,pi,480))
    x,z,v = np.sin(el)*np.cos(az), np.sin(el)*np.sin(az), -np.cos(el)
    projections = [('face',-z,x,v),('flank',x,z,v),('tail',z,-x,v),
                   ('mane',-x,-z,v),('crown',-v,x,-z),('roots',v,x,z)]
    weight = np.zeros_like(x)
    wrap = np.zeros((*x.shape,3))
    for key,normal,u,t in projections:
        rgb = crops.pop('leaf_'+key)[0]
        mask = masks.pop('leaf_'+key)
        row = np.rint((190 if key=='crown' else 188)+t*175).astype(int)
        col = np.rint(185+u*178).astype(int)
        # Prefer one complete flower to translucent petals from two views.
        colour = rgb[row,col]
        flower = colour[:,:,0] > colour[:,:,1]*1.3
        w = np.maximum(0,normal)**32*mask[row,col]*np.where(flower,8,1)
        if key=='crown':
            w *= np.where(v<-.72,1000,.06)
        wrap += rgb[row,col]*w[:,:,None]
        weight += w
    masks['leaves'] = weight>1e-10
    rgb = wrap/np.maximum(weight[:,:,None],1e-16)
    crops['leaves'] = spread(rgb,8,masks['leaves']),0,0,960,480,1
    carving(crops,masks)
    return Atlas(crops,1024,masks=masks)


def lion(atlas):
    m = Mesh(None)
    m.edge = .012
    k = 2/446
    def point(x,y,z):
        return V((x*k,z*k,(479-y)*k))

    def project(key):
        def paint(pts,n):
            uv = []
            for p in pts:
                x,y,z = p.x/k,479-p.z/k,p.y/k
                uv.append({'face':(192+x,y),'tail':(192-x,y),
                           'flank':(192+z,512+y),'mane':(192-z,512+y),
                           'crown':(192+x,256-z)}[key])
            return atlas.face(key,uv)
        return paint

    front,back,right,left,plan = map(project,('face','tail','flank','mane','crown'))
    def stone(pts,n):
        if abs(n.z)>.48:
            return plan(pts,n)
        if abs(n.y)>abs(n.x):
            return (front if n.y<0 else back)(pts,n)
        return (right if n.x>0 else left)(pts,n)

    # The cap, bevels and ledges share the outer border of the plan. Only
    # the central area under the statue needs a sample of uncovered stone.
    pedestal = [(479,108,127),(454,108,127),(449,101,119),(438,98,114),
                (435,92,109),(378,92,109),(373,98,115),(364,98,115),
                (362,102,122),(347,102,122),(344,89,106),(336,89,106)]
    def rectangle(y,w,d):
        return [point(a*w,y,b*d) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    rings = [rectangle(*row) for row in pedestal]
    m.loft(rings,stone,caps=False)
    m.face(rings[0][::-1],lambda p,n: atlas.face('cap',[(89+v.x/k*.8,106-v.y/k*.8) for v in p]))
    def cap(pts,n):
        return atlas.face('cap',[(p.x/k+89,106-p.y/k) for p in pts])
    m.face(rings[-1],cap)

    rings = []
    for y,width,f,b,relief in PROFILE:
        ring = []
        for i in range(24):
            a = tau*i/24
            x = width*sin(a)
            z = (b+f)/2-(b-f)/2*cos(a)-relief*max(0,cos(a))**9
            ring.append(point(x,y,z))
        rings.append(ring)
    # Keep one projection over the eyes, muzzle and cheeks. Changes of
    # view fall on the long waves of the mane, independently on either side.
    def tuft(p,n):
        return atlas.face('crown',[(192+v.x/k,200-v.y/k) for v in p])
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(24):
            q = (i+1)%24
            u,v = i*22,(i+1)*22
            y,t = PROFILE[j][0]-33,PROFILE[j+1][0]-33
            def paint(p,n):
                return atlas.face('body',[(u,y),(v,y),(v,t),(u,t)])
            m.face([lo[i],lo[q],hi[q],hi[i]],tuft if j>=21 else paint)
    m.face(rings[0][::-1],cap)
    m.face(rings[-1],tuft)

    def paw(p,n):
        if abs(n.z)>.58:
            if sum(v.y for v in p)<-45*k*len(p):
                return front(p,n)
            return atlas.face('flank',[(234+v.y/k*.35,770+(abs(v.x/k)-54)*.65) for v in p])
        if abs(n.x)>.65:
            return (right if n.x>0 else left)(p,n)
        return front(p,n)
    def part(x,profile,sides,paint):
        m.loft([[point(x+a*cos(i*tau/sides),y,z+b*sin(i*tau/sides))
                 for i in range(sides)] for y,z,a,b in profile],paint)
    for sign in (-1,1):
        # Rounded ears grow out of the mane. Keep the whole inner ear
        # on its own front view and carry the sculpted rim round its back.
        def ear(p,n):
            if n.y<-.64:
                return front(p,n)
            return (right if sign>0 else left)(p,n)
        part(sign*48,[(84,-36,9,10),(74,-39,15,15),(63,-38,15,16),
                      (53,-35,11,13),(49,-35,5,6)],8,ear)
        part(sign*27,[(336,-85,23,23),(325,-86,23,25),(314,-83,20,22),
                      (304,-74,16,17),(262,-60,17,19),(223,-44,23,26),
                      (195,-34,24,29)],8,paw)
        part(sign*54,[(336,22,24,56),(326,22,26,59),(313,29,17,45)],8,paw)

    # Lay the curl on the measured rear contour, following the hip round
    # to the right flank. The tip tapers back into the carving.
    tail = [(0,183,31),(0,220,79),(0,255,104),(0,286,109),
            (5,307,108),(21,320,101),(44,324,90),(62,319,78),
            (59,308,86),(58,298,93),(56,289,95),(60,282,88),(65,272,75)]
    m.tube([point(*p) for p in tail],[k*r for r in (11,15,15,14,13,12,11,10,10,10,13,11,2)],7,lambda p,n: right(p,n) if sum(v.x for v in p)>len(p)*k*50 else back(p,n))
    return m


def bush(atlas):
    m = Mesh(None)
    k = 1.6/381
    def point(x,y,z):
        return V((x*k,z*k,(445-y)*k))
    m.edge = 0
    rings = []
    sides = 16
    for j in range(8):
        angle = (j+.44)*pi/7.88
        y = 238.5-174.5*cos(angle)
        if j==0 or j==7:
            y = 64 if j==0 else 413
        ring = []
        for i in range(sides):
            a = i*tau/sides
            radius = 174*sin(angle)*(1+.046*sin(5*a+2*j)+.029*cos(7*a-j))
            if 0<j<7 and (i+3*j)%5==0:
                radius += 16*sin(angle)
            ring.append(point(radius*cos(a),y,radius*sin(a)))
        rings.append(ring)
    for j in range(7):
        for i in range(sides):
            indices = [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
            uv = [(u*959/sides,479*(v+.44)/7.88) for v,u in indices]
            corners = [rings[v][u%sides] for v,u in indices]
            if j==0:
                m.face(corners,lambda p,n: atlas.face('cap_crown',[(129+q.x/k,129-q.y/k) for q in p]))
            elif j<6 and (i+2*j)%3==0:
                centre = sum(corners,V())/4
                normal = (centre-point(0,239,0)).normalized()
                peak = centre+normal*(.067+.016*sin(3*i+j))
                mid = (np.mean(uv,axis=0)).tolist()
                for a in range(4):
                    b = (a+1)%4
                    m.face([corners[a],corners[b],peak],
                           lambda p,n: atlas.face('leaves',[uv[a],uv[b],mid]))
            else:
                m.face(corners,lambda p,n: atlas.face('leaves',uv))
    m.face(rings[0],lambda p,n: atlas.face('cap_crown',[(129+q.x/k,129-q.y/k) for q in p]))
    m.face(rings[-1][::-1],lambda p,n: atlas.face('cap_roots',[(576+q.x/k*.85,756+q.y/k*.85) for q in p]))
    def wood(p,n):
        return atlas.face('bark',[(575+(v.x+v.y)/k*.13,443-v.z/k*.23) for v in p])
    m.loft([[point(r*cos(i*tau/7),y,r*sin(i*tau/7)) for i in range(7)]
            for y,r in [(445,11),(430,10),(405,7)]],wood)
    for side in (-1,1):
        m.tube([point(0,435,0),point(side*12,420,0),point(side*38,400,side*8)],
               [k*7,k*6,k*4],5,wood)
    return m


start()
atlas = garden_atlas()
mat = material('TempleProps',atlas,metal=0)
root = pivot('TempleProps',(0,0,0))
for name,build,x in [('StoneLion',lion,-1),('RoundBush',bush,1)]:
    mesh = build(atlas)
    obj = mesh.build(name,mat,root)
    # Space the nodes for inspection. The game reads each mesh in local space.
    obj.location.x = x
    print('PROP',name,mesh.tris,tuple(round(d,3) for d in obj.dimensions))
save('TempleProps','temple_props')
