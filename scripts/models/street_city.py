"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/street_city.py

Two banks of five props. Dimensions and stations are in sheet pixels,
measured from left, front and ground. The last column is real width in m.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import (Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot,
                      save, start, _alpha_px, _apply_alpha)

NAME = 'StreetCity'
SHEET = 'street_city'
PARTS = {
    'FootRail': (288, 42, 172, 2),
    'Bollard': (68, 68, 186, .31),
    'TreeGuard': (192, 192, 222, 1.04),
    'TwinBins': (222, 94, 182, 1.32),
    'CashBooth': (218, 188, 230, 2.28),
    'CableBox': (193, 102, 204, 1.17),
    'Hydrant': (136, 86, 186, .58),
    'SandHeap': (288, 204, 172, 2),
    'PipeStack': (224, 222, 210, 1.6),
    'CementMixer': (286, 174, 204, 2.2),
}


def atlas():
    crops, masks = {}, {}
    for suffix, keys in (('', 'FR'), ('_back', 'BL'), ('_top', 'TU')):
        sheet = Sheet(f'props/{SHEET}{suffix}.webp', rows=4, limit=.035)
        for i, (name, (w, d, h, _)) in enumerate(PARTS.items()):
            for row, key in enumerate(keys):
                a, b = (w, d) if key in 'TU' else (d if row else w, h)
                x = round((i%5+.5)*1536/5)-a//2
                y = (2*(i//5)+row)*256+128-b//2
                rgb, mask = sheet.cut((x, y, x+a, y+b), True)
                masks[name+key] = mask
                crops[name+key] = (rgb, 0, 0, a, b, .6 if key == 'U' else 1)
    a = Atlas(crops, 1024, masks=masks)
    _apply_alpha(a, masks, {'TreeGuard'}, 1024)
    return a


def post(d, x, y, profile, sides=8, paint=None):
    d.m.lathe(d.p(x,y,0), (0,0,1), [(z*d.k,r*d.k) for z,r in profile],
              sides, paint, caps=True)


def rail(d):
    for x in (22,266):
        d.box(x-22,x+22,0,42,0,9)
        d.box(x-11,x+11,10,32,7,147)
        post(d,x,21,[(145,13),(172,2)],4)
    for z in (28,128):
        # Carry each course to the joint so consecutive 2 m units meet.
        d.box(0,288,15,27,z,z+11,d.strip('F',.14,.20,.86,.24))
    for x in (64,96,128,160,192,224):
        post(d,x,21,[(37,4),(130,4)],3,d.strip('F',.066,.22,.099,.86))


def bollard(d):
    d.box(0,68,0,68,0,9)
    post(d,34,34,[(8,25),(16,21),(160,21),(164,23),(174,20),(184,12),(186,5)],10)


def guard(d):
    # Eight real uprights and top hoop. Cut the two low rails out of
    # the clear span of each elevation, leaving the centre open.
    def ring(r,z):
        return [d.p(96+r*math.cos(i*math.pi/4),96+r*math.sin(i*math.pi/4),z)
                for i in range(8)]
    rings = [ring(96,210),ring(96,222),ring(87,222),ring(87,210)]
    for i, p in enumerate(ring(91,0)):
        key = 'RRBBLLFF'[i]
        upright = d.strip(key,.482,.08,.518,.42)
        band = d.strip(key,.04,.46,.96,.50)
        d.m.tube([p,p+V((0,0,212*d.k))],5*d.k,3,upright)
        j = (i+1)%8
        for a,b in zip(rings,rings[1:]+rings[:1]):
            d.m.face([a[i],a[j],b[j],b[i]],band,True)
        lo, hi = ring(91,0), ring(91,211)
        def panel(pts, normal):
            return [_alpha_px(d.a,d.name+key,u,v) for u,v in
                    ((.31,1),(.46,1),(.46,.055),(.31,.055))]
        d.m.face([lo[i],lo[j],hi[j],hi[i]],panel,True)


def bins(d):
    steel = d.strip('F',.047,.37,.072,.91)
    for x in (13,111,209):
        d.box(x-12,x+12,34,60,0,6,steel)
        d.box(x-5,x+5,42,52,5,133,steel)
    d.box(12,210,43,51,35,43,steel)
    for x,side in ((62,'L'),(160,'R')):
        def plastic(pts,q):
            if abs(q.x)>.7:
                # The mounting bracket on the outside belongs to the post.
                return d.strip(side,.24,.29,.39,.65)(pts,q)
            return d.paint(pts,q)
        d.m.loft([[d.p(x+i*a,47+j*b,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                  for z,a,b in ((42,36,32),(140,45,42),(151,48,47))],plastic)
        d.m.loft([[d.p(x+i*a,y,z) for i,y in ((-1,f),(1,f),(1,b),(-1,b))]
                  for z,a,f,b in ((150,45,4,90),(182,36,31,80))])


def booth(d):
    d.box(12,202,16,180,0,17)
    d.box(23,195,21,174,15,219)
    d.box(14,202,10,178,175,220)
    d.box(0,218,0,188,218,230)
    d.box(74,161,15,24,16,176)
    d.box(85,151,9,20,65,150)


def cabinet(d):
    d.box(0,193,0,102,0,30)
    d.box(11,182,8,94,28,193)
    d.box(7,186,5,97,190,204)
    for x in (15,97):
        d.box(x,x+81,5,10,33,189)
    for x in (83,103):
        d.box(x,x+8,2,7,97,123)


def hydrant(d):
    def cast(pts,q):
        # The flange overhangs the narrower neck. Unwrap its shoulders
        # onto solid cast iron away from the chain and cap silhouette.
        if abs(q.z)>.8 and min(p.z for p in pts)>0:
            return d.strip('T',.36,.25,.64,.66)(pts,q)
        return d.paint(pts,q)
    post(d,68,43,[(0,43),(16,43),(18,30),(132,28),(134,39),(146,39),
                  (150,29),(173,21),(186,10)],6,cast)
    for s in (-1,1):
        def outlet(pts,q):
            side = 'R' if s>0 else 'L'
            if abs(q.x)>.95:
                return d.project(side,pts)
            return d.strip('F',.81,.39,.91,.53)(pts,q)
        d.m.lathe(d.p(68,43,101),(s,0,0),
                  [(x*d.k,r*d.k) for x,r in ((22,18),(53,20),(68,13))],
                  4,outlet,caps=True)


def sand(d):
    # The top view supplies the sloping faces without projecting the
    # standing shovel onto the mound a second time.
    def grain(pts,q):
        if q.z<0: return d.project('U',pts)
        return [d.uv('T',.05+.78*(.5+p.x/(288*d.k)),.5-.85*p.y/(204*d.k)) for p in pts]
    d.m.loft([[d.p(x+a*math.cos(i*math.pi/5),102+b*math.sin(i*math.pi/5),z)
               for i in range(10)] for x,a,b,z in
              ((144,144,102,0),(136,97,69,29),(138,30,23,75),(137,5,4,86))],grain)
    wood = d.strip('F',.742,.24,.76,.54)
    d.box(196,239,99,105,10,52)
    post(d,217,102,[(44,5),(140,5)],5,wood)
    red = d.strip('F',.72,.014,.79,.034)
    for x in (205,229):
        d.bar((217,102,136),(x,102,168),3,red)
    d.bar((202,102,168),(232,102,168),4,red)


def pipes(d):
    # A hollow hexagonal section costs 48 triangles with both rims.
    # Opposite vertices meet across the bottom course. The upper pipe
    # sits on the two inclined flats. Radius is measured across corners.
    r = 56
    dz = r*math.sqrt(3)/2
    for x,z in ((56,dz),(168,dz),(112,3*dz)):
        def ring(radius,y):
            return [d.p(x+radius*math.cos(i*math.pi/3),y,z+radius*math.sin(i*math.pi/3))
                    for i in range(6)]
        a,b,c,e = ring(r,0),ring(r,222),ring(43,222),ring(43,0)
        for i in range(6):
            j = (i+1)%6
            side = 'RTLLUR'[i]
            outer = (d.strip(side,.35,.08,.65,.92) if side in 'TU'
                     else d.strip(side,.08,.12,.92,.39))
            inner = d.strip('F',.41,.16,.59,.37)
            for u,v,paint in ((a,b,outer),(b,c,d.paint),(c,e,inner),(e,a,d.paint)):
                d.m.face([u[j],u[i],v[i],v[j]],paint)


def mixer(d):
    steel = d.strip('U',.32,.36,.91,.63)
    gold = d.strip('F',.38,.12,.5,.31)
    d.box(78,286,26,148,39,69,steel)
    d.box(0,87,81,93,48,56,steel)
    d.box(43,51,82,92,3,68,steel)
    d.box(34,60,75,99,0,6,steel)
    d.box(209,281,49,125,68,148)
    d.box(185,211,59,115,64,132,gold)
    for x in (131,244):
        for y in (0,146):
            def tyre(pts,q):
                if abs(q.y)>.9: return d.paint(pts,q)
                return d.strip('U',.3,.055,.46,.147)(pts,q)
            d.m.lathe(d.p(x,y,32),(0,1,0),[(0,32*d.k),(28*d.k,32*d.k)],8,tyre,True)
    axis = V((-.87,0,.493)).normalized()
    def drum(pts,q):
        if q.dot(axis)>.96 or all((p-d.p(177,87,107)).dot(axis)>68*d.k and (p-d.p(177,87,107)).cross(axis).length<38*d.k for p in pts): return d.strip('L',.33,.21,.65,.46)(pts,q)
        if abs(q.y)>.58: return d.paint(pts,q)
        return gold(pts,q)
    d.m.lathe(d.p(177,87,107),axis,
              [(t*d.k,r*d.k) for t,r in ((0,28),(24,58),(45,64),(102,42),(102,36),(69,35))],
              8,drum,True)
    for y in (26,148):
        d.bar((83,y,63),(133,87+(y-87)*.84,132),7,gold,3)


def build():
    start()
    a = atlas()
    mat = material(NAME,a,metal=.32)
    root = pivot(NAME,(0,0,0))
    builders = (rail,bollard,guard,bins,booth,cabinet,hydrant,sand,pipes,mixer)
    for (name,(w,d,h,width)),draw in zip(PARTS.items(),builders,strict=True):
        mesh = Mesh(None)
        drawing = Drawing(mesh,a,name,w,d,h,width/w)
        draw(drawing)
        ob = mesh.build(name,mat,root)
        drawing.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,mesh.tris,tuple(round(v,4) for v in ob.dimensions))
        assert 20 <= mesh.tris <= (300 if draw == mixer else 150), name
        assert abs(min(v.co.z for v in ob.data.vertices)) < .00001, name
    bpy.data.images[NAME+'_RMA'].scale(512,512)
    save(NAME,SHEET)
    for suffix,limit in (('',1024),('_RMA',512)):
        path = ROOT/'assets'/SHEET/f'{NAME}{suffix}.webp.import'
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as f:
                print('process/size_limit='+str(limit),file=f)


if __name__ == '__main__':
    build()
