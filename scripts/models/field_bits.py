"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/field_bits.py
Dimensions in centimetres. Sheet banks contain four props and two projections each.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, Sheet, V, bpy, material, np, pivot, save, start
from prop_kit import _apply_alpha
from flora import F, card, px


def upright(d, key, x, y, z, width, height, angle, box=(0,1,0,1)):
    side = V((math.cos(angle),math.sin(angle),0))*width*.01
    card(d.m,d.name+key,d.p(x,y,z),side,V((0,0,height*.01)),box)


def canopy(d, key, x, y, z, w, depth, rise, box=(0,1,0,1), count=12):
    """A low dome of leaves. The picture edge follows the canopy down."""
    a,b,c,e = box
    def point(i):
        if i is None:
            return d.p(x,y,z+rise),px(d.name+key,(a+b)/2,(c+e)/2)
        t = math.tau*i/count
        u,v = math.cos(t),math.sin(t)
        k = 1/max(abs(u),abs(v))
        return (d.p(x+w*u*k/2,y+depth*v*k/2,z),
                px(d.name+key,(a+b+u*k*(b-a))/2,(c+e-v*k*(e-c))/2))
    for j in range(count):
        pts,uv = zip(point(None),point(j),point(j+1))
        d.m.face(pts,lambda p,q:uv)


def plant(d):
    w,b,h = d.w,d.d,d.h
    # Keep full-height drawings on the axes. Stagger the inner stems and
    # sink the cut ends so the plants break up into separate tufts at soil level.
    for i,key in enumerate('FRBL'):
        a = i*math.pi/4
        width = math.hypot(w*math.cos(a),b*math.sin(a))
        if i%2:
            width = min(width,b*1.28,w*1.28)
        base = -h*(.035+.006*i)
        upright(d,key,w/2,b/2,base,width,h*(1-.035*(i%2))-base,a)
    canopy(d,'T',w/2,b/2,h*.43,w*.94,b*.94,h*.39)


def lotus(d):
    canopy(d,'Pads',55,46.5,-1,110,93,8)
    for x,y,left,right,v in [(37,51,.24,.49,0),(79,44,.63,.81,.13)]:
        for a in (0,math.pi/2):
            upright(d,'F',x,y,3,(right-left)*110,28-v*36,a,(left,right,v,.39))
        size = 26 if x == 37 else 21
        u = .33 if x == 37 else .71
        canopy(d,'Bloom',x,y,21-v*36,size,size,8,(u-.14,u+.14,.32,.64),8)


def roots(d):
    # Conform a cutout to the central knot and the spreading roots.
    def point(i,j):
        u,v = i/6,j/6
        r = math.hypot(2*u-1,2*v-1)
        z = 43*max(0,1-r)**2-2
        return d.p(u*150,v*122,z),px(d.name+'T',u,1-v)
    for j in range(6):
        for i in range(6):
            p,uv = zip(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1))
            d.m.face(p,lambda pts,q:uv)
    upright(d,'F',75,61,-3,150,46,0)
    upright(d,'R',75,61,-3,122,46,math.pi/2)


def stone(d,x,y,a,b,angle,sides,levels,paint):
    rings = []
    for z,k in levels:
        ring = []
        for j in range(sides):
            t = math.tau*j/sides
            u,v = a*k*math.cos(t),b*k*math.sin(t)
            ring.append(d.p(x+u*math.cos(angle)-v*math.sin(angle),
                            y+u*math.sin(angle)+v*math.cos(angle),z))
        rings.append(ring)
    d.m.loft(rings,paint)


def pebbles(d):
    for x,y,a,b,h,t in [(20,21,21,14,17,-.6),(51,9,9,8,8,.3),(72,16,14,9,12,1),
                        (91,27,9,6,8,.7),(56,36,16,12,20,.4),(32,43,10,10,12,0),
                        (26,59,14,6,9,.7),(54,62,15,11,16,.8),(79,48,13,7,12,-.9)]:
        ring = []
        for i in range(5):
            u,v = a*math.cos(math.tau*i/5),b*math.sin(math.tau*i/5)
            ring.append(d.p(x+u*math.cos(t)-v*math.sin(t),y+u*math.sin(t)+v*math.cos(t),h*.32))
        def grain(pts,q):
            centre = d.p(x,y,0)
            # The two stone plans share the same left-to-right order.
            key = 'T' if q.z > 0 else 'U'
            return [d.uv(key,.5+p.x,.5-p.y/.74) for p in
                    (centre.lerp(v,.78) for v in pts)]
        for i in range(5):
            d.m.face([ring[i-1],ring[i],d.p(x,y,h*.62)],grain)
            d.m.face([ring[i],ring[i-1],d.p(x,y,-3)],grain)


def path(d):
    for x,t,h in [(25,-.09,14),(77,-.04,12),(127,.08,13)]:
        stone(d,x,26,24,26,t,8,[(-4,1),(h,.88)],d.paint)


def fruit(d):
    canopy(d,'Leaves',29,22,-1,58,44,4)
    for x,y,t in [(17,14,.28),(31,31,.5),(45,17,.35)]:
        stone(d,x,y,10,7,t,5,[(-1,.64),(5,1),(11,.56)],lambda p,q:d.project('T',p))


def bed(d):
    def earth(pts,q):
        if q.z > .8:
            return d.project('U',pts)
        return d.paint(pts,q)
    d.box(0,150,0,100,-6,25,earth,bevel=7)
    for x in (34,75,116):
        for y in (30,70):
            ring = [d.p(x+20*math.cos(math.tau*i/5),y+20*math.sin(math.tau*i/5),44)
                    for i in range(5)]
            for i in range(5):
                for a,b,z in [(i-1,i,55),(i,i-1,15)]:
                    d.m.face([ring[a],ring[b],d.p(x,y,z)],lambda p,q:d.project('T',p))


def gate(d):
    half = 8*math.cos(math.pi/6)
    for x in (half,200-half):
        d.bar((x,10,-9),(x,10,140),8,d.strip('R',.27,.03,.73,.98),6)
    rail = d.strip('T',.14,.38,.85,.62)
    for z in (24,69,111):
        d.bar((10,11,z),(190,11,z),4.6,rail,6)
    d.bar((11,4,16),(189,4,118),4.4,rail,6)


def trap(d):
    # Four cross sections include the dark inner funnel and raised mouth.
    rings = []
    for y,w,h in [(55,35,19),(17,47,29),(0,32,32),(19,5,5)]:
        rings.append([d.p(47+w*math.cos(math.tau*i/8),y,70+h*math.sin(math.tau*i/8))
                      for i in range(8)])
    def wicker(pts,q):
        if q.y < -.35:
            return d.project('F',pts)
        return d.paint(pts,q)
    d.m.loft(rings,wicker)
    for x in (17,77):
        d.box(x-2,x+2,11,15,-7,59,d.strip('F',.165,.68,.185,.98))


PROPS = [
    ('SugarCane',180,150,240,plant), ('RiceTuft',60,36,53,plant),
    ('SunflowerClump',100,75,150,plant), ('LantanaBush',110,92,74,plant),
    ('LotusPads',110,93,36,lotus), ('RootTangle',150,122,43,roots),
    ('PebblePatch',100,74,23,pebbles), ('PathStones',150,53,14,path),
    ('FallenMangoes',58,44,16,fruit), ('VegBed',150,100,58,bed),
    ('FieldGate',200,19,140,gate), ('FishTrap',94,55,102,trap),
]


def atlas():
    crops,masks,alpha = {},{},set()
    for suffix,keys in [('', 'FR'),('_back','BL'),('_top','TU')]:
        s = Sheet('props/field_bits'+suffix+'.webp',limit=.049)
        for i,(name,_,_,_,draw) in enumerate(PROPS):
            x = i%4*384
            for row,key in enumerate(keys):
                y = (i//4*2+row)*1024//6
                v,u = np.where(s.solid[y:y+170,x:x+384])
                rgb,mask = s.cut((x+u.min(),y+v.min(),x+u.max()+1,y+v.max()+1),True)
                height,width = mask.shape
                n = name+key
                if draw in (plant,lotus,roots):
                    alpha.add(n)
                if draw == plant and key in 'FRBL':
                    # Break up the lower edge between adjacent stalks.
                    v,u = np.indices(mask.shape)
                    mask &= v < height*(.94+.047*np.sin(u*.79)+.018*np.cos(u*.31))
                if draw == lotus and key == 'T':
                    # Two flowers stand above the pads. Continue the leaf paint below them.
                    v,u = np.indices(mask.shape)
                    flower = (rgb[:,:,0] > rgb[:,:,1]*1.13) & (v>.25*height) & (v<.69*height)
                    pads = rgb.copy()
                    pads[flower] = rgb[(v[flower]+int(.31*height))%height,u[flower]]
                    crops[name+'Pads'] = (pads,0,0,width,height,1)
                    masks[name+'Pads'] = mask
                    crops[name+'Bloom'] = (rgb,0,0,width,height,1)
                    masks[name+'Bloom'] = flower
                    alpha.update([name+'Pads',name+'Bloom'])
                if draw == fruit and key == 'T':
                    leaf = mask & (rgb[:,:,1] > rgb[:,:,0]*.96)
                    crops[name+'Leaves'] = (rgb,0,0,width,height,1)
                    masks[name+'Leaves'] = leaf
                    alpha.add(name+'Leaves')
                crops[n] = (rgb,0,0,width,height,1.25 if draw==plant else 1)
                masks[n] = mask
    a = Atlas(crops,1024,masks=masks)
    _apply_alpha(a,{key:masks[key] for key in alpha},{key[:-1] for key in alpha},1024)
    return a


def build():
    start()
    F.A = atlas()
    mat = material('FieldBits',F.A,metal=0)
    root = pivot('FieldBits',(0,0,0))
    for name,w,b,h,draw in PROPS:
        m = Mesh(None)
        d = Drawing(m,F.A,name,w,b,h,.01)
        draw(d)
        ob = m.build(name,mat,root,angle=150 if draw in (pebbles,bed,fruit) else 55)
        d.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,m.tris,tuple(round(x,4) for x in ob.dimensions))
        assert 4 <= m.tris <= (140 if draw==gate else 90)
    mask = bpy.data.images['FieldBits_RMA']
    mask.scale(512,512)
    mask.pack()
    save('FieldBits','field_bits')
    for suffix,size in [('',1024),('_RMA',512)]:
        path = Path('assets/field_bits/FieldBits'+suffix+'.webp.import')
        if 'process/size_limit' not in path.read_text():
            with path.open('a') as f:
                f.write(f'process/size_limit={size}\n')


build()
