"""Rural roadside props. blender -b --factory-startup --python-exit-code 1 -P scripts/models/street_wild.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, Sheet, bpy, material, np, pivot, save, start


# Drawing dimensions in cm. The part below zero is the ground overlap.
def round_body(d, sides, levels, paint=None, flutes=0):
    rings = []
    for x, y, z, rx, ry in levels:
        ring = []
        for i in range(sides):
            t = math.tau*i/sides
            r = 1-flutes*(i % 2) if i*4 % sides else 1
            ring.append(d.p(x+rx*r*math.cos(t), y+ry*r*math.sin(t), z))
        rings.append(ring)
    d.m.loft(rings, paint)


def bamboo(d):
    for row in range(3):
        for i in range(3-row):
            y, z = 10+17*i+8.5*row, 6+14.8*row
            end = 8*row
            d.bar((end,y,z), (230-end,y,z), 9.3, sides=6)
    for x in (50,181):
        d.section(x-5, x+5, [(0,3),(5,-4),(49,-4),(54,3),(34,45),(20,45)])


def firewood(d):
    for row in range(3):
        for j in range(4-row):
            x, z = 15.5+31*j+15.5*row, 13+25*row
            y = row*2+j%2

            def grain(pts, q):
                if abs(q.y) > .8:
                    return d.paint(pts,q)
                if abs(q.z) > .7:
                    # Each sloping facet samples its own half of one bark strip.
                    key = 'T' if q.z > 0 else 'U'
                    centre = (.18,.41,.64,.87)[j+row//2]
                    return [d.uv(key, centre+(p.x-(x-62.5)*.01)*.62,
                                 .5-p.y*1.17) for p in pts]
                key = 'R' if q.x > 0 else 'L'
                centre = (.82,.46,.16)[row]
                return [d.uv(key, .5+p.y*(1 if q.x > 0 else -1),
                             centre-(p.z-z*.01)*1.18) for p in pts]

            d.bar((x,y,z), (x,75-y,z), 18, grain, sides=6)


def trough(d):
    def rim(inset, z, bevel):
        a, b, c = inset, 165-inset, 75-inset
        return [d.p(x,y,z) for x,y in ((a+bevel,a),(b-bevel,a),(b,a+bevel),
                (b,c-bevel),(b-bevel,c),(a+bevel,c),(a,c-bevel),(a,a+bevel))]
    # The last ring closes over the recessed water surface.
    d.m.loft([rim(3,-5,7),rim(0,5,10),rim(0,54,10),rim(3,58,9),
              rim(10,58,6),rim(12,51,5)], flat=True)


def wall(d):
    rings = []
    for x, h in [(0,66),(14,69),(28,65),(42,70),(70,67),(87,64),
                 (105,68),(126,66),(148,62),(166,67),(180,69),(200,66)]:
        rings.append([d.p(x,y,z) for y,z in [(0,-8),(35,-8),(34,h-6),
                                              (30,h),(5,h),(1,h-5)]])
    d.m.loft(rings, flat=True)


def scarecrow(d):
    d.box(81,89,16,24,-8,175,d.strip('F',.484,.8,.516,.99))
    d.box(0,170,16,24,142,150,d.strip('F',.008,.255,.104,.284))
    round_body(d, 8, [(85,20,z,r,r) for z,r in
                      [(165,12),(173,20),(188,19),(196,14),(200,15)]])
    round_body(d, 8, [(85,20,47,36,18),(85,20,133,29,12),(85,20,155,33,10)])
    for x,X in [(23,60),(110,147)]:
        d.section(x,X,[(11,128),(29,128),(30,153),(10,153)])


def sign(d):
    d.box(43,57,6,18,-9,160,d.strip('B',.447,.03,.55,.98))
    d.box(0,100,0,7,85,151,bevel=1.6)


def stump(d):
    def bark(pts, q):
        if q.z > .95:
            return [d.uv('Cut', .41+p.x, .47-p.y*1.58) for p in pts]
        # End grain in the elevation belongs on the cap, above the bark.
        sides = [p.copy() for p in pts]
        for p in sides:
            p.z *= .84
        return d.paint(sides,q)

    round_body(d, 12, [(42,33,-5,42,33),(42,33,16,35,28),
                       (42,33,45,30,24),(42,33,64,28,22)], paint=bark, flutes=.12)
    d.m.loft([[d.p(x,y,z) for x,z in [(37,60),(53,60),(43,82),(33,78)]]
              for y in (30,36)], d.strip('F',.417,.25,.49,.343), flat=True)
    d.bar((41,33,77),(82,33,97),3.5,d.strip('T',.53,.446,.95,.488),sides=6)
    for x,z in [(65,38),(67,34)]:
        round_body(d, 5, [(x,26,z-2,2,2),(x,26,z,6,4),(x,26,z+1,3,2)])


def cakes(d):
    rings = []
    for row, (z,r) in enumerate([(-4,44),(3,47),(17,35),(20,38),(34,26),
                                  (37,30),(51,19),(54,22),(67,11),(70,14),(81,5)]):
        ring = []
        for j in range(8):
            t = math.tau*(j+.22*(row//2))/8
            ring.append(d.p(47.5+r*math.cos(t),47.5+r*math.sin(t),z))
        rings.append(ring)
    d.m.loft(rings)


def mound(d):
    round_body(d, 12, [(48,40,-6,47,40),(47,40,39,26,28),
                       (47,40,89,19,19),(46,40,120,10,12),(46,40,128,4,5)], flutes=.23)
    for x,z in [(17,72),(76,80)]:
        round_body(d, 6, [(x,39,5,17,20),(x,39,z-23,12,15),(x,39,z,4,5)])


def cairn(d):
    for x,z,h,r in [(36.5,-4,26,36.5),(36,21,21,30),(38,41,16,22),
                    (37,56,13,17),(39,68,13,11)]:
        round_body(d, 6, [(x,30.5,z+h*t,r*k,.96*r*k)
                          for t,k in [(0,.67),(.45,1),(1,.71)]])


PROPS = [
    ('BambooStack',230,54,48,bamboo), ('FirewoodPile',125,75,80,firewood),
    ('CattleTrough',165,75,58,trough), ('MudWall',200,35,70,wall),
    ('Scarecrow',170,40,200,scarecrow), ('ForestSign',100,18,160,sign),
    ('TreeStump',84,66,100,stump), ('DungCakes',95,95,81,cakes),
    ('TermiteMound',95,80,128,mound), ('StoneCairn',73,61,81,cairn),
]


class RuralAtlas(Atlas):
    def mask(self, metal=0):
        rma = np.empty_like(self.rgb)
        rma[:] = (.89,0,1)
        for key in ('CattleTroughT','TreeStumpF','TreeStumpB'):
            x,y,sx,sy,_,_,w,h = self.at[key]
            area = np.s_[y:y+round(h*sy),x:x+round(w*sx)]
            rgb = self.rgb[area]
            if key.endswith('T'):
                rma[area][rgb[:,:,1] > rgb[:,:,0]*1.24] = (.1,0,1)
            else:
                v,u = np.indices(rgb.shape[:2])
                rma[area][(abs(u/rgb.shape[1]-.5)<.09) & (v/rgb.shape[0]>.18)
                          & (v/rgb.shape[0]<.36)] = (.39,.77,1)
        return rma


def atlas():
    # Two banks of five props, each with its own pair of elevations.
    crops, masks = {}, {}
    for suffix, keys in [('', 'FR'), ('_back','BL'), ('_top','TU')]:
        sheet = Sheet('props/street_wild'+suffix+'.webp',limit=.035)
        for i,(name,w,d,h,_) in enumerate(PROPS):
            x = i%5*1536//5
            for offset,key in enumerate(keys):
                y = (i//5*2+offset)*256
                v,u = np.where(sheet.solid[y:y+256,x:x+307])
                rgb,mask = sheet.cut((x+u.min(),y+v.min(),x+u.max()+1,y+v.max()+1),True)
                height,width = mask.shape
                crops[name+key] = (rgb,0,0,width,height,1)
                masks[name+key] = mask
    # Keep the intact overhead view for the axe. On the separate stump cap,
    # continue the growth rings under the axe with grain at the same radius.
    rgb,_,_,w,h,_ = crops['TreeStumpT']
    cut = rgb.copy()
    v,u = np.indices((h,w))
    x,y = u-.41*w,v-.47*h
    covered = (x > -.09*w) & (abs(y)<.095*h) & (x<.31*w)
    r = np.maximum(16,np.hypot(x,y))
    theta = np.arctan2(y,x)
    source = np.where(x>0,theta*.5+math.pi/2,math.pi)
    sy = np.rint(.47*h+r*np.sin(source)).astype(int)
    sx = np.rint(.41*w+r*np.cos(source)).astype(int)
    cut[covered] = rgb[sy[covered],sx[covered]]
    crops['TreeStumpCut'] = (cut,0,0,w,h,1)
    masks['TreeStumpCut'] = masks['TreeStumpT']
    return RuralAtlas(crops,1024,masks=masks)


def build():
    start()
    a = atlas()
    mat = material('StreetWild',a)
    root = pivot('StreetWild',(0,0,0))
    for name,w,depth,h,draw in PROPS:
        mesh = Mesh(None)
        d = Drawing(mesh,a,name,w,depth,h,.01)
        draw(d)
        ob = mesh.build(name,mat,root)
        d.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,mesh.tris,tuple(round(x,4) for x in ob.dimensions))
        assert 30 <= mesh.tris <= 180 and min(v.co.z for v in ob.data.vertices)<0
    mask = bpy.data.images['StreetWild_RMA']
    mask.scale(512,512)
    mask.pack()
    save('StreetWild','street_wild')
    for suffix,size in [('',1024),('_RMA',512)]:
        path = Path('assets/street_wild/StreetWild'+suffix+'.webp.import')
        if 'process/size_limit' not in path.read_text():
            with path.open('a') as f:
                f.write(f'process/size_limit={size}\n')


build()
