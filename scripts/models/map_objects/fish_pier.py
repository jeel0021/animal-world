"""Fishing pier. Units in the construction drawing are sixtieths of a metre.
The water plane is z=0, the foot of the stairs faces -Y."""
from pathlib import Path
import sys
import math

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, pivot, start
from house import House
from hull import Hull


class Pier(House):
    name, folder = 'FishPier', 'fish_pier'
    s = 1/60
    swatch = Hull.swatch

    def __init__(self):
        start()
        self.A = Atlas({k: ('buildings/fish_pier'+suffix+'.webp', *box, 1) for k,suffix,box in (
            ('front', '', (102,358,347,662)), ('side', '', (560,359,889,662)),
            ('back', '_back', (102,358,347,560)), ('left', '_back', (1071,359,1328,558)),
            ('top', '_top', (315,28,565,994)), ('under', '_top', (974,126,1170,258)))}, 1024)
        self.M = material(self.name, self.A, metal=.08)
        self.root, self.cols = pivot(self.name, (0,0,0)), 0
        self.m = Mesh(None)
        self.m.edge = 0

    def at(self,x,d,z):
        return V((x,d-480,z))*self.s

    def collision(self, x0,x1,d0,d1,z0,z1,thickness):
        # Convex walk surface with its two ends at independently measured heights.
        c = Mesh(lambda pts,n: [(0,0)]*len(pts))
        c.loft([[self.at(x,d,z-t) for x,t in ((x0,0),(x1,0),(x1,thickness),(x0,thickness))]
                for d,z in ((d0,z0),(d1,z1))])
        self.cols += 1
        c.build(f'Solid{self.cols}-convcolonly', self.M, self.root)


def fish_pier():
    h = Pier()
    at, m, A = h.at, h.m, h.A
    def coords(p): return p.x*60, p.y*60+480, p.z*60
    def box(a,b,d,e,z,t,paint): m.box(at(a,d,z), at(b,e,t), paint)
    wood = h.swatch(619,535,726,550,'side')
    beam = h.swatch(1013,169,1034,250,'under')
    boards = h.swatch(358,246,521,406,'top')
    clay = h.swatch(356,708,380,720,'top')
    def brace(a,b,w,t):
        axis = (at(*b)-at(*a)).normalized()
        u = axis.cross(V((0,0,1))).normalized()*w/120
        v = axis.cross(u).normalized()*t/120
        m.loft([[at(*p)+i*u+j*v for i,j in ((1,1),(1,-1),(-1,-1),(-1,1))] for p in (a,b)],wood)

    # Cross-planking. The underside runs in the opposite direction in the sheet.
    def surface(q,n):
        if n.z > .7:
            return A.face('top', [(440+x*.68, 695-(d-138)*.795) for x,d,z in map(coords,q)])
        if n.z < -.7:
            return A.face('top', [(440+x*.65, 42+(d-138)*.79) for x,d,z in map(coords,q)])
        if abs(n.x) > .7:
            return A.face('top',[(343+(z-105),696-(d-138)*.8) for x,d,z in map(coords,q)])
        return beam(q,n)
    bays = [155,286,417,548,679,810,941]
    box(-123,123,138,960,105,114,surface)
    def edging(q,n):
        if abs(n.y) > .7: return wood(q,n)
        return A.face('top',[(342+((abs(x)-105) if abs(n.z) > .7 else z-94 if z < 110 else z-113)*.65,
                              696-(d-138)*.8) for x,d,z in map(coords,q)])
    for sign in (-1,1):
        x = sign*114
        box(x-9,x+9,138,960,94,106,edging)
        box(x-9,x+9,138,960,113,116,edging)

    def pile(x,d,r,z,sides=8):
        # The algae band straddles the water. Keep the grain running down the pile.
        def bark(q,n):
            if abs(n.z) > .9:
                return A.face('under', [(1000+(a-x)*1.05,146+(b-d)*.73) for a,b,c in map(coords,q)])
            return A.face('side', [(740+.85*((a-x) if abs(n.y) > .7 else (b-d)),
                                    658-(c+13)*.94 if c >= -13.01 else 604)
                                   for a,b,c in map(coords,q)])
        m.loft([[at(x+r*math.cos(i*math.tau/sides),d+r*math.sin(i*math.tau/sides),c)
                 for i in range(sides)] for c in (-180,-13,z)],bark)
    for i,d in enumerate(bays):
        box(-133,133,d-10,d+10,85,105,beam)
        for sign in (-1,1):
            x = sign*111
            pile(x,d,16,91)
            for step in (-1,1):
                if 0 <= i+step < len(bays):
                    brace((x,d+step*9,51),(x,d+step*53,96),10,11)
            box(sign*125-10,sign*125+10,d-10,d+10,90,115,wood)
    # Full-width landing, then a continuous path beside the closed hut.
    h.collision(-123,123,138,960,114,114,20)
    h.collision(-113,45,221,381,245,245,131)
    h.collision(-57,57,0,138,0,114,13)
    for i in range(10):
        z = (i+1)*11.4
        box(-61,61,i*13.8,(i+1)*13.8,z-11.4,z,h.swatch(179,556+19*(i%4),272,570+19*(i%4)))
    for sign in (-1,1):
        x = sign*64
        pile(x,16,12,9,6)
        brace((x,5,0),(x,145,115),11,14)

    # Project each wall from its own elevation, including the two gables.
    def wall(q,n):
        if abs(n.z) > .5: return boards(q,n)
        if abs(n.y) > .7:
            return A.face('front' if n.y < 0 else 'back',
                          [(226+(x+34)*(1 if n.y < 0 else -1)*1.1,534-(z-114)*.882)
                           for x,d,z in map(coords,q)])
        return A.face('side' if n.x > 0 else 'left',
                      [(590+(d-221)*1.05 if n.x > 0 else 1290-(d-221)*1.12,532-(z-114)*.87)
                       for x,d,z in map(coords,q)])
    m.loft([[at(x,d,z) for x,z in ((-113,114),(45,114),(45,241),(-34,287),(-113,241))]
            for d in (221,381)],wall)
    for x in (-108,40):
        for d in (226,376): box(x-6,x+6,d-6,d+6,114,242,beam)
    for x in (-71,3): box(x-3,x+3,217,222,114,222,beam)
    box(-75,7,216,222,219,226,wood)
    for x in (-114,46):
        for z in (149,212): box(x-3,x+3,265,337,z,z+5,wood)
    for z in (149,214): box(-73,5,380,385,z,z+5,wood)

    def tiles(q,n):
        if n.z > .7:
            return A.face('top',[(440+(x+34)*1.035,872-(d-206)*.89) for x,d,z in map(coords,q)])
        if n.z < -.7: return boards(q,n)
        if abs(n.y) > .7:
            return A.face('front',[(226+(x+34)*1.052,364+(300-z)*.94) for x,d,z in map(coords,q)])
        return clay(q,n)
    for sign in (-1,1):
        m.loft([[at(-34+sign*u,d,z) for u,z in ((0,294),(108,234),(108,225),(0,285))]
                for d in (206,396)],tiles)
        for d in (211,391): brace((-34,d,282),(-34+sign*102,d,225),9,8)
        for i in range(12):
            d = 214+i*15.8
            m.tube([at(-34+sign*u,d,z) for u,z in ((97,239),(109,232))],4.2/60,4,clay)
    m.tube([at(-34,d,292) for d in (205,397)],8/60,8,h.swatch(431,705,448,860,'top'))
    return h


if __name__ == '__main__':
    fish_pier().save()
