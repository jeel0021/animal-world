"""Dock equipment. Drawing units are pixels measured from the ground."""
from prop_views import *


def container(d):
    # Six separate thick walls. The closed door leaves meet at the centre seal.
    ribs = d.strip('R',.14,.16,.84,.86)
    def inside(pts,q):
        if q.z>.8: return ribs(pts,q)
        return d.paint(pts,q)
    d.box(1,156,5,349,4,14,inside)
    d.box(0,157,5,350,160,170)
    for x in (0,149):
        d.box(x,x+8,5,350,0,163)
    d.box(6,151,341,350,8,163)
    for x in (6,78.5):
        d.box(x,x+72.5,4,13,9,162,lambda p,q: ribs(p,q) if q.y>.8 else d.paint(p,q))
    for z in (0,159):
        d.box(0,157,3,12,z,z+11)
    for x in (60,97):
        d.bar((x,2,6),(x,2,165),2,sides=6)
        d.box(x-19 if x<78 else x-4,x+4 if x<78 else x+19,0,6,45,49)
    d.box(74,83,9,345,0,6)
    for y in (119,227):
        d.box(4,153,y,y+9,0,6)
    for x in (0,144):
        for y in (3,337):
            d.box(x,x+13,y,y+13,0,16)
    for z in (25,92,143):
        for x in (2,140):
            d.box(x,x+15,1,7,z,z+7)


def forklift(d):
    # Four compound tyres and the axle housings under the two wheel arches.
    def metal(pts,q):
        k = ('LR','FB','UT')[max(range(3),key=lambda i: abs(q[i]))][max(q,key=abs)>0]
        window = dict(F=(.237,.071,.285,.57), B=(.39,.745,.63,.829),
                      R=(.267,.095,.302,.482), L=(.700,.096,.73,.475),
                      T=(.215,.163,.255,.51), U=(.374,.319,.625,.462))
        return d.strip(k,*window[k])(pts,q)
    for y,r,inset,width in ((140,40,0,29),(302,32,9,28)):
        d.bar((inset+6,y,r),(168-inset,y,r),8,sides=8)
        d.bar((69,y,r),(105,y,r),15,sides=8)
        for x in (inset,174-inset-width):
            def tyre(pts,q):
                if abs(q.x)>.9: return d.paint(pts,q)
                if abs(q.z)>.82: return d.project('T' if q.z>0 else 'U',pts)
                k = 'F' if q.y<0 else 'B'
                return [d.uv(k,(.5+(1 if k=='F' else -1)*p.x/d.k/174),
                             .932-(p.z/d.k-r*.42)*.0029) for p in pts]
            d.m.lathe(d.p(x,y,r),(1,0,0),[(a*d.k,b*d.k) for a,b in
                      ((0,r-4),(4,r),(width-4,r),(width,r-4))],16,tyre,True)
    d.box(37,137,113,332,26,68,bevel=9)
    d.box(52,122,175,287,15,29,bevel=4)
    for x in (32,131):
        d.box(x,x+11,122,316,21,36,metal)
    # Lower side pressings wrap the step and the two circular wheel wells.
    for x,X in ((14,39),(135,160)):
        d.section(x,X,[(181,20),(263,20),(268,47),(281,62),(298,68),(320,66),
                       (334,52),(341,26),(348,32),(348,78),(217,78),
                       (213,55),(186,55),(177,73),(162,85),(138,92),(117,87),
                       (116,81),(140,84),(157,80),(173,64),(180,44)])
        d.section(x,X,[(217,72),(294,72),(294,123),(274,121),(269,114),(228,109)])
        d.section(x,X,[(123,87),(129,122),(149,121),(153,91),(173,81),(156,83)])
    for x in (6,135):
        d.section(x,x+33,[(114,77),(114,87),(135,92),(155,90),(173,77),
                           (182,56),(177,54),(168,72),(152,81),(135,83)])
        d.box(x+4,x+31,118,139,86,127,bevel=5)
        d.bar((x+18,115,108),(x+18,120,108),8,sides=8)
    # Rounded counterweight and rolled bonnet top, measured at successive heights.
    def rim(z,x,y,Y,r):
        X = 174-x
        return [d.p(u,v,z) for u,v in ((x+r,y),(X-r,y),(X,y+r),(X,Y-r),
                (X-.3*r,Y-.3*r),(X-r,Y),(x+r,Y),(x+.3*r,Y-.3*r),(x,Y-r),(x,y+r))]
    d.m.loft([rim(*s) for s in [(19,37,279,345,8),(78,30,274,349,10),
              (81,6,272,349,12),(107,8,272,347,14),(119,12,273,341,18),
              (125,23,274,330,18)]])
    for x in (16,128):
        d.box(x,x+30,345,349,89,110,bevel=2)
    for z in (93,101,109):
        d.box(61,113,347,349,z,z+3)
    d.box(28,146,164,220,55,74,bevel=3)
    d.box(55,119,203,278,68,115,bevel=6)
    # Upholstered cushion and tilted back with rounded shoulders.
    def leather(pts,q):
        if q.z<-.6: return metal(pts,q)
        if q.y<-.65 and min(p.z for p in pts)>133*d.k:
            return d.strip('F',.39,.401,.61,.463)(pts,q)
        return d.paint(pts,q)
    d.m.loft([rim(*s) for s in [(114,59,208,265,6),(119,56,205,267,8),
                                (129,57,206,268,8),(132,62,210,265,7)]],leather)
    d.m.loft([rim(*s) for s in [(126,59,248,267,5),(139,57,250,269,5),
                                (170,61,259,277,5),(176,66,264,276,4)]],leather)
    for x in (27,147):
        # Bends continue over the cab. Each tube has a closed section.
        path = [(x,139,112),(x,165,235),(x,171,246),(x,181,252),
                (x,272,252),(x,278,247),(x,294,116)]
        d.m.tube([d.p(*p) for p in path],7*d.k,6,metal)
        d.box(x-9,x+9,153,169,227,250,bevel=3)
        d.bar((x,149,238),(x,154,238),7,sides=8)
        d.bar((x,136,99),(x,139,107),7,sides=8)
    for y in (155,283):
        d.box(23,151,y,y+10,247,259)
    for x in (37,128):
        d.box(x,x+9,157,289,249,258,metal)
    d.bar((127,273,253),(127,273,274),8,sides=8)
    # Dashboard, inclined column, centre boss and closed steering rim.
    d.section(55,119,[(139,68),(141,112),(163,104),(175,70)])
    d.bar((87,152,93),(87,189,181),9,sides=8)
    centre = d.p(87,189,181)
    ring = [centre+V((math.cos(t),math.sin(t)*.88,-math.sin(t)*.475))*22*d.k
            for t in (i*math.pi/6 for i in range(12))]
    rings = []
    for p in ring:
        axis = (p-centre).normalized()
        rings.append([p+v*3*d.k for v in (axis,V((0,.475,.88)),-axis,V((0,-.475,-.88)))])
    d.m.loft(rings+[rings[0]],d.strip('F',.385,.315,.615,.339),caps=False)
    for i in (0,4,8):
        d.m.tube([centre,ring[i]],2*d.k,3,metal)
    # Nested mast channels and chains run from the carriage to the head rollers.
    for x in (43,131):
        d.box(x-7,x+7,92,112,15,263)
        d.box(x-3,x+3,90,97,26,263)
        u = x+(12 if x<87 else -12)
        d.bar((u,111,93),(u,111,253),2.3,sides=6)
        d.bar((u-6,113,253),(u+6,113,253),7,sides=8)
        d.bar((x,103,112),(x,146,95),4,sides=6)
    for z in (22,95,251):
        d.box(35,139,94,117,z,z+10)
    for z in (25,75):
        d.box(27,147,81,97,z,z+12)
    for x in (39,115):
        d.section(x,x+20,[(0,10),(0,13),(16,15),(73,16),(78,21),(78,92),
                           (88,92),(88,17),(85,11),(79,8),(17,8)])


def mooring(d):
    def base(pts,q):
        if q.z<-.7: return d.strip('F',.05,.88,.95,.98)(pts,q)
        if q.z>.7 and pts[0].z<30*d.k: return d.project("T",pts)
        return d.paint(pts,q)
    d.box(0,180,0,169,0,24,base,5)
    profile = [(22,48),(34,42),(114,42),(124,49),(127,60),
               (133,62),(143,62),(153,57),(160,48),(167,30),(171,9)]
    d.m.lathe(d.p(90,84.5,0),(0,0,1),[(z*d.k,r*d.k) for z,r in profile],20,base,True)
    for x in (26,154):
        for y in (22,147):
            d.bar((x,y,23),(x,y,27),15,base,10)
            d.bar((x,y,27),(x,y,39),12,base,6)
            d.bar((x,y,39),(x,y,45),7,base,8)


def pallets(d):
    oak = d.strip('T',.12,.02,.88,.12)
    def timber(pts,q):
        if abs(q.z)>.8 and 11<pts[0].z/d.k<215: return oak(pts,q)
        return d.paint(pts,q)
    # Each pallet has three runners, six spacers and five cross planks.
    for level in range(5):
        z = 45.4*level
        for x in (0,108,216):
            d.box(x,x+34,0,263,z,z+9,timber)
            for y in (0,228):
                d.box(x,x+34,y,y+35,z+12,z+32,timber)
            d.box(x,x+34,0,263,z+32,z+35,timber)
        for y in (0,228):
            d.box(0,250,y,y+35,z+9,z+12,timber)
        for a,b in ((0,35),(62,98),(125,161),(187,223),(241,263)):
            d.box(0,250,a,b,z+35,z+45.4,timber)


PORT = dict(Container=(container,157,350,170,6/350,1200),
            Forklift=(forklift,174,349,274,3/349,2500),
            MooringPost=(mooring,180,169,171,.6/171,1200),
            PalletStack=(pallets,250,263,227,1.2/227,1200))
