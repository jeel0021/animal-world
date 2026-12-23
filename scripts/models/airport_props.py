"""Airport ground equipment, in pixels on the 1536-wide sheet."""
from prop_views import *


def wheels(d, axles):
    rubber = d.sample('R',.22,.98)
    steel = d.sample('U',.5,.55)
    for y,r,left,width in axles:
        d.bar((left+2,y,r),(d.w-left-2,y,r),r*.22,steel,8)
        for x in (left,d.w-left-width):
            d.bar((x,y,r),(x+width,y,r),r,
                  lambda p,q: d.paint(p,q) if abs(q.x)>.9 else rubber(p,q),16)


def stairs(d):
    gold = d.sample('F',.49,.012)
    dark = d.sample('R',.48,.84)
    cream = d.sample('R',.65,.50)
    wheels(d,[(78,30,10,25),(262,30,10,25)])
    d.box(26,128,0,307,24,65)
    d.box(10,144,0,36,22,56)
    for x in (31,115):
        d.bar((x,65,151),(x,65,204),5,dark)
    d.box(9,145,0,110,54,77)
    d.section(18,136,[(4,74),(4,86),(34,153),(108,153),(110,74)])
    d.box(21,133,34,108,150,155)
    d.bar((77,78,155),(77,78,171),8,sides=8)
    for x in (0,139):
        d.box(x,x+15,24,42,107,130)
        d.bar((x+7,33,110),(x+(-5 if x else 20),33,102),2,dark)
    # Cantilevered landing, telescoping supports and rear bumper.
    d.box(7,147,31,125,201,211)
    d.box(7,147,31,37,210,254)
    d.box(25,129,295,349,26,44)
    for x in (36,118):
        d.bar((x,190,59),(x,149,128),8,dark,8)
        d.bar((x,151,122),(x,117,188),5,dark,8)
        d.bar((x,125,62),(x,165,112),3,dark)
    d.section(31,123,[(105,181),(123,194),(329,36),(306,33)],dark)
    # The tread plane meets the landing at 3.63 m. Risers come from the rear view.
    for i in range(18):
        y = 125+i*218/18
        z = 211-(i+1)*167/18
        d.box(32,122,y-2,y+218/18,z-19,z,
              lambda p,q: d.paint(p,q) if q.z>.8 or q.y>.8 else dark(p,q))
    for x in (7,139):
        d.box(x,x+8,32,126,208,254)
        d.bar((x+4,32,286),(x+4,124,286),3,gold)
        for y in (34,54,80,106,123):
            d.bar((x+4,y,252),(x+4,y,287),2.5,gold)
        d.bar((x+4,123,286),(35 if x==7 else 119,123,286),3,gold)
    for x in (31,115):
        d.section(x,x+8,[(121,198),(121,255),(344,85),(344,38),(319,38)],
                  lambda p,q: d.paint(p,q) if abs(q.x)>.8 else cream(p,q))
        d.bar((x+4,122,286),(x+4,343,117),3,gold)
        for y in (123,164,207,250,294,342):
            z = 286-(y-122)*169/221
            d.bar((x+4,y,z-36),(x+4,y,z),2.5,gold)
    d.bar((10,34,286),(144,34,286),3,gold)
    for x in (39,77,115):
        d.bar((x,34,253),(x,34,286),2.5,gold)


def tug(d):
    steel = d.strip('U',.42,.13,.58,.32)
    gold = d.strip('R',.619,.454,.972,.471)
    cream = d.strip('F',.18,.47,.82,.52)
    def bonnet(p,q):
        if q.z>.5 and min(a.z for a in p)<76*d.k: return cream(p,q)
        return d.paint(p,q)
    wheels(d,[(42,23,9,21),(141,23,9,21),(239,17,3,20),(320,17,3,20)])
    d.box(26,105,0,178,19,52)
    d.box(10,121,0,20,19,50)
    for y in (239,320):
        for x in (28,94):
            d.box(x,x+9,y-6,y+6,16,35,steel)
    d.section(18,113,[(5,46),(6,70),(39,77),(57,136),(108,136),(108,46)],bonnet)
    d.box(14,117,106,168,46,87,bevel=5)
    d.box(18,113,56,109,133,139)
    d.bar((65,83,138),(65,83,154),8,sides=8)
    for x in (0,116):
        d.box(x,x+15,48,57,89,113)
        d.bar((x+7,53,90),(x+(-6 if x else 21),53,85),2,steel)
    # Clevis and vertical pin at the tractor, drawbar running under the cart.
    for z in (19,30):
        d.box(56,75,169,190,z,z+5,steel)
    d.bar((65,185,16),(65,185,38),4,steel,8)
    d.bar((65,185,27),(65,224,27),5,steel,8)
    cart = d.strip("R",.63,.49,.97,.71)
    def tail(p,q):
        return cart(p,q) if abs(q.y)>.7 else d.paint(p,q)
    d.box(15,116,209,349,33,43,tail)
    d.box(57,73,207,241,23,36,steel)
    def load(pts,q):
        if abs(q.y)>.8:
            return d.strip("R",.793,.239,.959,.396)(pts,q)
        return d.paint(pts,q)
    for x in (20,111):
        d.box(x-4,x+4,211,347,40,80)
        d.bar((x,210,85),(x,348,85),3,gold)
        for y in (212,237,265,293,321,346):
            d.bar((x,y,42),(x,y,86),2,gold)
    for y in (210,344):
        d.box(18,113,y,y+5,42,81,tail)
        d.bar((18,y,85),(113,y,85),3,gold)
        for x in (44,66,88):
            d.bar((x,y+2,42),(x,y+2,85),2,gold)
    for x in (25,66):
        for y,z in ((217,104),(267,119),(299,124)):
            d.box(x,x+40,y,y+(49 if y==217 else 31 if y==267 else 43),43,z,load,bevel=5)


def light(d):
    brass = d.strip('F',.07,.927,.93,.982)
    dark = d.strip('F',.115,.886,.21,.922)
    def base(pts,q):
        if q.z<-.8: return d.sample('F',.3,.95)(pts,q)
        if q.z>.8:
            return [d.uv('F',.5+p.x/d.k/107,.954-p.y/d.k*.00075) for p in pts]
        return d.paint(pts,q)
    d.box(0,96,0,89,0,15,base)
    for x in (12,84):
        for y in (10,79):
            d.bar((x,y,14),(x,y,24),5,dark,4)
    def glass(pts,q):
        if abs(q.z)>.5 and pts[0].z<120*d.k: return brass(pts,q)
        if q.z>.58: return d.project('T',pts)
        return d.paint(pts,q)
    profile = [(14,21),(40,18),(42,30),(61,30),(65,39),
               (131,37),(151,32),(166,21),(172,7)]
    d.m.lathe(d.p(48,44.5,0),(0,0,1),[(z*d.k,r*d.k) for z,r in profile],8,glass,True)
    # Two closed hoops meet at the crown, spanning front/back and left/right.
    for dx,dy in ((1,0),(0,1)):
        path = [d.p(48+dx*r,44.5+dy*r,z) for r,z in
                [(-37,64),(-41,133),(-35,155),(-21,170),(0,175.268),
                 (21,170),(35,155),(41,133),(37,64)]]
        d.m.tube(path,2*d.k,3,dark)


def sock(d):
    bronze = d.sample('F',.128,.79)
    d.m.lathe(d.p(37,41,0),(0,0,1),[(z*d.k,r*d.k) for z,r in
              [(0,36),(30,31),(31,18),(45,16),(46,7),(439,7),(451,11),(462,7),(465,3)]],6,caps=True)
    for z in (382,425):
        d.bar((37,41,z),(89,41,359 if z==382 else 437),3,bronze)
    # Hollow fabric returns around both lips. The top is level at the mouth.
    stations = [(81,398,41),(132,398,39),(193,391,32),(249,378,24),(291,369,15)]
    def rim(x,z,r):
        return [d.p(x,41+r*math.cos(t),z+r*math.sin(t)) for t in (i*math.pi/4 for i in range(8))]
    outside = [rim(*s) for s in stations]
    inside = [rim(x,z,r-2) for x,z,r in stations]
    def cloth(pts,q):
        if abs(q.z)>.55:
            return d.project('T' if q.z>0 else 'U',pts)
        return d.project('F' if q.y<0 else 'B',pts)
    d.m.loft(outside,cloth,caps=False)
    d.m.loft(inside[::-1],d.sample('L',.31,.14),caps=False)
    for rings in ([inside[0],outside[0]],[outside[-1],inside[-1]]):
        d.m.loft(rings,caps=False)


AIRPORT = dict(StairsTruck=(stairs,154,349,289,6/349,1500),
               BaggageTug=(tug,131,349,154,5/349,1500),
               RunwayLight=(light,96,89,177,.5/177,300),
               WindSock=(sock,291,82,465,5/465,300))
