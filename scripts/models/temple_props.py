"""Two garden meshes in a shared set. Run in background from the project root."""
import sys
from pathlib import Path
from math import cos, sin, tau, pi
import numpy as np
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, V, material, painted, picture, pivot, save, spread, start, studio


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
            elif key!='roots':
                cut(key,56,25,328,486,1)
            if key=='face':
                cut('bark',555,406,595,449,1)

            # The small inter-leaf gaps in the drawings reveal deeper leaves
            # on a solid canopy. Extend the nearest leaf up to each gap.
            src = sheet[j*512+56:j*512+451,390:763]
            leaf = np.abs(src-grey).max(2)>.04
            crops['leaf_'+key] = (spread(src,12,leaf),)
            masks['leaf_'+key] = leaf
            if suffix=='_top':
                cut('cap_'+key,544,216,608,280,1)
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
        w = np.maximum(0,normal)**18*mask[row,col]
        wrap += rgb[row,col]*w[:,:,None]
        weight += w
    masks['leaves'] = weight>1e-6
    rgb = wrap/np.maximum(weight[:,:,None],1e-16)
    crops['leaves'] = spread(rgb,8,masks['leaves']),0,0,960,480,1
    return Atlas(crops,1024,masks=masks)


def lion(atlas):
    # Work in pixels from the four elevations, with +depth towards the tail.
    m = Mesh(None)
    m.edge = .018
    k = 2/446
    def point(x,y,z):
        return V((x*k,z*k,(479-y)*k))
    def paint(p,n):
        uv = []
        nose = all(q.y/k < -77 and q.z/k>328 for q in p)
        crest = all(q.z/k>419 or q.y/k>0 for q in p)
        on_base = all(q.z/k<=143.01 for q in p)
        for v in p:
            x,y,z = v.x/k,479-v.z/k,v.y/k
            if nose and n.y<-.26:
                key,u,v = 'face',192+x,y
            elif n.z>.76 and crest and not on_base:
                key,u,v = 'crown',192+x,256-z
            elif abs(n.z)>.76 and not crest and not on_base:
                key,u,v = 'tail',192-x*.23,206+z*.13
            elif abs(n.z)>.76 and on_base:
                # The plinth is hidden by the animal in plan.
                key,u,v = 'face',192+x*.69,405+z*.21
            elif abs(n.y)>abs(n.x):
                key,u,v = ('face',192+x,y) if n.y<0 else ('tail',192-x,y)
            else:
                key,u,v = ('flank',192+z,y+512) if n.x>0 else ('mane',192-z,y+512)
            uv.append((u,v))
        return atlas.face(key,uv)

    m.loft([[point(a*x,y,b*z) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
              for y,a,b in [(479,108,127),(454,108,127),(449,101,119),(438,98,114),(435,92,109),
                            (378,92,109),(373,98,115),(364,98,115),(362,102,122),(347,102,122),(344,89,106),(336,89,106)]],paint)
    def round_part(x,profile,n=8):
        m.loft([[point(x+a*cos(i*tau/n),y,z+b*sin(i*tau/n))
                   for i in range(n)] for y,z,a,b in profile],paint)
    round_part(0,[(336,37,46,58),(312,42,57,58),(265,39,63,66),
                  (213,12,63,75),(164,-16,54,62),(125,-32,48,52)],10)
    # Full mane, narrower face and protruding muzzle.
    round_part(0,[(249,-61,10,17),(206,-53,58,39),(164,-44,76,54),
                  (119,-28,72,54),(78,-32,61,46),(50,-36,43,40),(33,-35,18,20)],12)
    round_part(0,[(145,-84,18,16),(132,-91,29,19),(114,-86,35,22),(86,-76,38,25),
                  (64,-66,32,24),(53,-67,17,13)],12)
    round_part(0,[(134,-98,14,11),(117,-106,25,13),(106,-111,20,10),(94,-96,12,8)],12)
    for sign in (-1,1):
        round_part(sign*44,[(80,-61,14,11),(59,-58,16,14),(48,-56,8,7)],6)
        round_part(sign*55,[(336,49,22,54),(309,65,30,46),(266,64,32,50),
                            (236,54,26,43),(223,50,15,26),(220,48,6,12)],10)
        round_part(sign*26,[(336,-87,23,25),(325,-88,23,27),(314,-85,20,24),
                            (302,-75,16,17),(256,-61,18,19),(215,-48,26,32),(182,-31,28,32)],8)
        # Rear paw curves forward under the thigh.
        round_part(sign*54,[(336,22,26,58),(327,22,26,59),(315,29,19,48)],8)
    # The tail descends over the spine, hooks to the animal's right and
    # curls up around the haunch. Its tuft flares before tapering to a point.
    tail = [(0,190,51),(0,222,81),(0,264,100),(1,291,109),
            (8,310,110),(24,322,108),(49,325,100),(66,321,89),
            (76,308,78),(74,294,72),(65,284,69),(61,275,72),(60,260,76)]
    m.tube([point(*p) for p in tail],[k*r for r in (14,16,16,15,14,13,12,11,10,11,15,13,2)],8,paint)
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
            radius = 179*sin(angle)*(1+.015*sin(5*a+2*j))
            ring.append(point(radius*cos(a),y,radius*sin(a)))
        rings.append(ring)
    for j in range(7):
        for i in range(sides):
            indices = [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
            uv = [(u*959/sides,479*(v+.44)/7.88) for v,u in indices]
            m.face([rings[v][u%sides] for v,u in indices],lambda p,n: atlas.face('leaves',uv))
    for row,centre in [(rings[0],246),(rings[-1][::-1],756)]:
        m.face(row,lambda p,n: atlas.face('cap_crown' if centre==246 else 'cap_roots',
                     [(576+v.x/k*.85,centre+(-1 if centre==246 else 1)*v.y/k*.85) for v in p]))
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
