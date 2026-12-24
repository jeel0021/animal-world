"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/street_coast.py

Two banks of five props. Dimensions and stations are in sheet pixels,
measured from left, front and ground. The last column is real width in m.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import (Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot,
                      save, start)

NAME = 'StreetCoast'
SHEET = 'street_coast'
PARTS = {
    'RopeCoil': (204,204,80,.9),
    'AnchorOld': (174,144,232,.87),
    'NetFloats': (244,224,160,1),
    'IceBox': (194,136,210,.8),
    'LifeRing': (140,84,238,.88),
    'BeachShower': (88,100,238,.86),
    'ShellCart': (174,188,236,1.65),
    'Driftwood': (238,88,94,1.5),
    'SeaRailing': (274,40,146,2),
    'BaggageCone': (216,100,146,.83),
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
    return a


def post(d, x, y, profile, sides=8, paint=None):
    d.m.lathe(d.p(x,y,0), (0,0,1), [(z*d.k,r*d.k) for z,r in profile],
              sides, paint, caps=True)


def tube(d, points, radius, sides, paint=None):
    d.m.tube([d.p(*p) for p in points],radius*d.k,sides,paint)


def hoop(d, centre, profile, count, paint=None, horizontal=False):
    # A closed section spun around the vertical or the fore-aft axis.
    x,y,z = centre
    rings = []
    for radius,t in profile:
        ring = []
        for i in range(count):
            a = math.tau*i/count
            u,v = radius*math.cos(a),radius*math.sin(a)
            ring.append(d.p(x+u,y+v,z+t) if horizontal else d.p(x+u,y-t,z+v))
        rings.append(ring)
    for a,b in zip(rings,rings[1:]+rings[:1]):
        for i in range(count):
            d.m.face([a[i-1],a[i],b[i],b[i-1]],paint)


def coil(d):
    def rope(pts,q):
        if abs(q.z)>.8:
            return d.paint(pts,q)
        key = 'RBLF'[round(math.atan2(q.y,q.x)*2/math.pi)%4]
        # Each quadrant covers one continuous run of the twisted fibres.
        axis = 'RBLF'.index(key)*math.pi/2
        return [d.uv(key,.5+(p.y*math.cos(axis)-p.x*math.sin(axis))/(202*d.k),
                     .035+.93*(1-p.z/(80*d.k))) for p in pts]
    hoop(d,(102,102,0),[(96,0),(102,7),(102,73),(96,80),(33,80),(33,0)],
         14,rope,horizontal=True)


def anchor(d):
    def rock(pts,q):
        if q.z>.35:
            return d.strip('U',.24,.38,.77,.79)(pts,q)
        return d.paint(pts,q)
    d.m.loft([[d.p(87+a*math.cos(i*math.pi/3),72+b*math.sin(i*math.pi/3),z)
               for i in range(6)] for a,b,z in ((84,83,0),(80,78,26),(60,59,48))],rock)
    iron = d.strip('F',.46,.28,.54,.69)
    tube(d,[(87,47,43),(87,109,206)],11,4,iron)
    d.bar((29,99,177),(145,99,177),8,d.strip('F',.18,.212,.82,.25))
    tube(d,[(14,65,99),(33,51,63),(60,47,52),(87,46,51),
            (114,47,52),(141,51,63),(160,65,99)],9,4,iron)
    def fluke(pts,q):
        if abs(q.y)>.9: return d.paint(pts,q)
        return iron(pts,q)
    for s in (-1,1):
        d.m.loft([[d.p(87+s*x,y,z) for x,z in
                   ([(47,92),(86,79),(76,127)][::s])] for y in (72,56)],fluke)
    hoop(d,(87,111,211),[(21,-5),(21,5),(11,5),(11,-5)],7,iron)


def floats(d):
    # Pinch the net between adjacent floats at successive courses.
    rings = []
    for z,a,b,dx,dy in ((0,118,108,0,0),(26,122,112,0,0),(54,106,95,-4,0),
                        (65,88,84,-6,3),(99,74,64,3,5),(128,51,45,8,0),
                        (151,32,28,12,-3),(160,13,12,13,-6)):
        rings.append([d.p(122+dx+a*math.cos(i*math.pi/5),
                          112+dy+b*math.sin(i*math.pi/5),z) for i in range(10)])
    def net(pts,q):
        if abs(q.z)>.87:
            return d.paint(pts,q)
        centre = sum(pts,V())/len(pts)
        key = 'RBLF'[round(math.atan2(centre.y,centre.x)*2/math.pi)%4]
        if abs(q.x if key in 'RL' else q.y)<.35:
            return d.paint(pts,q)
        return d.project(key,pts)
    d.m.loft(rings,net)


def cooler(d):
    def shell(pts,q):
        if q.z>.8 or (min(p.z for p in pts)>0 and max(p.z for p in pts)<=106*d.k
                       and min(p.z for p in pts)<30*d.k):
            return d.strip('T',.18,.44,.82,.79)(pts,q)
        if q.y<-.8:
            return [d.uv('F',.5+p.x/(194*d.k),1-.42*p.z/(106*d.k)) for p in pts]
        return d.paint(pts,q)
    def rim(a,b,z):
        return [d.p(x,y,z) for x,y in ((a,b),(194-a,b),(194-a,110-b),(a,110-b))]
    d.m.loft([rim(6,5,0),rim(3,3,91),rim(0,0,93),rim(0,0,105),
              rim(10,10,105),rim(13,13,12)],shell)
    def lid(pts,q):
        if abs(q.y)>.9:
            return d.paint(pts,q)
        return d.strip('F',.14,.045,.86,.075)(pts,q)
    d.section(7,187,[(94,102),(109,99),(136,207),(121,210)],lid)
    for x in (36,148):
        d.box(x,x+10,96,111,98,111,d.strip('B',.19,.54,.25,.59))


def life(d):
    def stone(pts,q):
        if q.z>.9:
            return d.strip('U',.26,.47,.74,.91)(pts,q)
        return d.paint(pts,q)
    d.box(27,113,0,84,0,32,stone)
    d.box(53,87,44,78,30,238,d.strip('B',.42,.04,.58,.84))
    def rubber(pts,q):
        if abs(q.y)>.45:
            return d.project('F' if q.y<0 else 'B',pts)
        return d.strip('R',.07,.22,.29,.65)(pts,q)
    hoop(d,(70,28,133),[(50,-18),(65,-9),(65,10),(49,18),(33,0)],14,rubber)
    d.bar((70,49,220),(70,24,193),4,d.strip('B',.45,.04,.55,.15))


def shower(d):
    def tile(pts,q):
        if q.z>.9:
            return [d.uv('T',.025+.37*(.5+p.x/(88*d.k)),
                         .04+.41*(.625-p.y/(80*d.k))) for p in pts]
        return d.paint(pts,q)
    d.box(0,88,20,100,0,40,tile)
    enamel = d.strip('B',.45,.30,.55,.48)
    post(d,44,75,[(38,13),(55,10),(56,7),(208,7)],5,enamel)
    tube(d,[(44,75,206),(44,70,221),(44,57,231),(44,38,231),
            (44,26,224),(44,23,211)],6,4,enamel)
    def spray(pts,q):
        if q.z<-.9:
            return d.strip('U',.29,.04,.71,.22)(pts,q)
        return d.paint(pts,q)
    post(d,44,23,[(192,23),(197,22),(211,9),(214,7)],5,spray)
    brass = d.strip('R',.49,.50,.61,.54)
    tube(d,[(44,74,111),(44,49,111),(44,45,102)],5,4,brass)
    d.bar((44,55,110),(44,55,127),3,brass)
    d.bar((33,55,127),(55,55,127),3,brass)


def cart(d):
    steel = d.strip('U',.22,.49,.78,.515)
    tyre = d.strip('F',.107,.76,.155,.97)
    def body(pts,q):
        if abs(q.x)>.9 and min(p.z for p in pts)<40*d.k:
            return d.strip('B',.24,.63,.76,.81)(pts,q)
        if q.z>.9:
            return d.strip('U',.24,.385,.76,.443)(pts,q)
        return d.paint(pts,q)
    d.box(33,141,29,133,28,96,body)
    d.box(26,148,24,138,94,102,body)
    d.bar((24,85,32),(150,85,32),5,steel,3)
    for s in (-1,1):
        x = 87+s*62
        def wheel(pts,q):
            if abs(q.x)<.9:
                return tyre(pts,q)
            key = 'R' if s>0 else 'L'
            return [d.uv(key,(.463 if s>0 else .56)+s*(p.y/d.k+9)/172,1-p.z/(226*d.k)) for p in pts]
        d.bar((x-7,85,32),(x+7,85,32),32,wheel,8)
        x = 87+s*35
        d.bar((x,39,0),(x,39,31),5,steel,3)
        tube(d,[(x,130,92),(x,146,92),(x,159,107),(x,188,107)],4,3,steel)
    post(d,87,85,[(100,3),(201,3)],3,steel)
    post(d,57,85,[(101,16),(129,16),(138,4)],4,d.strip('F',.255,.45,.39,.55))
    for x in (109,125):
        post(d,x,85,[(101,6),(117,6),(127,2)],4,
             d.strip('F',(x-4)/174,.51,(x+4)/174,.56))
    def cloth(pts,q):
        if q.z>.35:
            return [d.uv('T',.5+p.x/(202*d.k),.604-(p.y/d.k+9)/224) for p in pts]
        if q.z<-.35:
            return d.strip('U',.36,.16,.64,.26)(pts,q)
        return d.paint(pts,q)
    post(d,87,87,[(171,87),(191,87),(236,4)],8,cloth)


def wood(d):
    # Cross sections follow the forks in plan as well as elevation.
    def limb(stations):
        rings = []
        for x,y,z,a,b in stations:
            rings.append([d.p(x,y+a*math.cos(i*math.pi/3),z+b*math.sin(i*math.pi/3))
                          for i in range(6)])
        def grain(pts,q):
            if abs(q.x)>.95:
                return d.strip('R' if q.x>0 else 'L',.23,.68,.77,.91)(pts,q)
            if abs(q.z)>.55:
                return d.strip('T' if q.z>0 else 'U',.05,.46,.51,.6)(pts,q)
            return d.paint(pts,q)
        d.m.loft(rings,grain)
    r = 20/math.sin(math.pi/3)
    limb([(0,39,20,14,16),(17,40,20,19,r),(81,42,24,18,21),
          (132,41,22,21,23),(173,30,16,13,15),(221,18,8,6,8)])
    limb([(94,46,29,14,14),(134,59,46,15,19),(158,73,72,10,13),
          (195,83,89,5,5)])
    limb([(148,34,18,12,14),(192,29,27,10,12),(238,39,43,5,5)])


def rail(d):
    for x in (20,254):
        d.box(x-20,x+20,0,40,0,7)
        post(d,x,20,[(6,13),(28,11),(31,8),(122,8),(134,12),(146,4)],5)
    for z in (46,81,116):
        v = 1-z/146
        d.bar((0,20,z),(274,20,z),4.5,d.strip('F',.13,v-.02,.87,v+.02),4)


def cone(d):
    def rubber(pts,q):
        if q.z<-.9: return d.project('U',pts)
        return d.strip('U',.33,.13,.66,.87)(pts,q)
    d.box(59,157,0,100,0,15,rubber,bevel=5)
    def marker(pts,q):
        if abs(q.x)>.7:
            key = 'R' if q.x>0 else 'L'
            # The lower stripe is hidden behind a chock in profile.
            if min(p.z for p in pts)>45*d.k:
                return d.project(key,pts)
        key = 'F' if q.y<0 else 'B'
        return [d.uv(key,.5+(q.y*p.x-q.x*p.y)/(216*d.k),1-p.z/(146*d.k))
                for p in pts]
    post(d,108,50,[(13,35),(139,8),(146,6),(146,4),(133,4)],12,marker)
    def chock(pts,q):
        if abs(q.x)>.9:
            key = 'R' if q.x>0 else 'L'
            return [d.uv(key,.53+.43*(p.y/d.k+43)/86 if key=='R' else
                         .47-.43*(p.y/d.k+43)/86,.985-.24*p.z/(43*d.k)) for p in pts]
        if q.z>.1:
            return [d.uv('T',(.12 if p.x<0 else .88)+(abs(p.x/d.k)-80)/310,
                         .5-p.y/(120*d.k)) for p in pts]
        if q.z<-.9: return d.project('U',pts)
        return d.strip('B',.025,.76,.195,.96)(pts,q)
    for x in (0,160):
        d.section(x,x+56,[(7,0),(93,0),(93,43),(62,43),(7,8)],chock)


def build():
    start()
    a = atlas()
    mat = material(NAME,a,metal=.32)
    root = pivot(NAME,(0,0,0))
    builders = (coil,anchor,floats,cooler,life,shower,cart,wood,rail,cone)
    for (name,(w,d,h,width)),draw in zip(PARTS.items(),builders,strict=True):
        mesh = Mesh(None)
        drawing = Drawing(mesh,a,name,w,d,h,width/w)
        draw(drawing)
        # Keep the pivot on the ground under the measured bounding centre.
        for axis in (0,1):
            coords = [p[axis] for p in mesh.v]
            centre = (max(coords)+min(coords))/2
            for p in mesh.v:
                p[axis] -= centre
        ob = mesh.build(name,mat,root)
        drawing.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',name,mesh.tris,tuple(round(v,4) for v in ob.dimensions))
        assert 30 <= mesh.tris <= (260 if draw == cart else 180), name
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
