"""Fort breach, in the coordinates of the front elevation. Depth runs into the wall."""
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, pivot, start
from house import House


class Masonry(House):
    """Map the two elevations independently of the specified width and height."""
    def __init__(self, name, folder, bounds, width, height, crops):
        start()
        self.name, self.folder = name, folder
        l, t, r, self.g = bounds
        self.s, self.z, self.cx = width/(r-l), height/(self.g-t), (r+l)/2
        self.A = Atlas({k: ('buildings/'+folder+suffix+'.webp', *box, scale)
                        for k, (suffix, box, scale) in crops.items()}, 1024)
        self.root, self.M = pivot(name, (0, 0, 0)), material(name, self.A, metal=.16)
        self.m, self.cols = Mesh(None), 0
        self.m.edge = 0

    def at(self, x, y, depth):
        return V(((x-self.cx)*self.s, depth*self.s, (self.g-y)*self.z))

    def coords(self, p):
        return self.cx+p.x/self.s, self.g-p.z/self.z, p.y/self.s

    def grass(self, x, d, y, height, count, sample):
        # Closed, pointed blades leaning out from one root.
        for k in range(count):
            a = k*2.4
            dx, dy = math.cos(a), math.sin(a)
            w = height*.057
            reach = height*(.21+.65*((k*7)%13)/13)
            rise = height*(1.16-reach/height)
            base = [self.at(x+u*dx-v*dy, y, d+u*dy+v*dx)
                    for u, v in ((0, -w), (w*1.8, 0), (0, w), (-w, 0))]
            tip = self.at(x+reach*dx, y-rise, d+reach*dy)
            for i in range(4):
                self.m.face([base[i], base[(i+1)%4], tip], sample)
            self.m.face(base[::-1], sample)


def fort_wall_broken():
    h = Masonry('FortWallBroken', 'fort_wall_broken', (41, 182, 1178, 840), 12, 7, {
        'front': ('', (40, 180, 1179, 844), 1),
        'side': ('', (1299, 180, 1489, 844), .85),
        'back': ('_back', (40, 180, 1179, 844), .91),
        'top': ('_top', (199, 417, 1337, 655), .84)})
    levels = [182, 217, 280, 331, 408, 476, 539, 620, 692, 765, 840]
    for sign, outer, ends in ((1, 41, [333, 350, 393, 473, 531, 565, 604, 658, 686, 691]),
                              (-1, 1178, [901, 916, 930, 887, 898, 850, 855, 834, 811, 790])):
        for row, (top, bottom, end) in enumerate(zip(levels, levels[1:], ends)):
            # Each fractured end has two chipped arrises and a projecting core.
            def ring(y, shift, chip=0):
                e = end+sign*shift
                path = [(outer, 0), (e-sign*(15+chip), 0), (e, 21+chip), (e+sign*(4+row%4-chip*.35), 108),
                        (e-sign*3, 169), (e-sign*17, 188), (outer, 188)]
                return [h.at(x, y, d) for x, d in path]

            def paint(q, n):
                pts = [h.coords(p) for p in q]
                if abs(n.z) > .8:
                    # Lay continuous stone over the slab, including its hidden underside.
                    start = 203 if sign > 0 else 1332
                    return h.A.face('top', [(start+(x-outer)*.94, 605-d*.98) for x, y, d in pts])
                if abs(n.y) > .89:
                    far = n.y > 0
                    # Plants and loose blocks in the bottom row have their own geometry.
                    if row == 9 and not far:
                        return h.A.face('front', [(43+abs(x-outer)*.53, y) for x, y, d in pts])
                    return h.A.face('back' if far else 'front',
                                    [(1219-x if far else x, y) for x, y, d in pts])
                return h.A.face('side', [(1302+d*.98, y) for x, y, d in pts])

            setback = [1, 13, 5, 10, 12, 10, 16, 4, 13, 6][row]
            course = [ring(bottom, 0)]
            if row in (1, 3, 4, 5, 6, 7, 8):
                course.append(ring(top+(bottom-top)*(.27+.13*(row%4)), 6-row%3*4, 9+row%4*3))
            course.append(ring(top, -setback))
            h.m.loft(course, paint)
            h.solid(*sorted((outer, end-sign*12)), top, 0, 188, bottom)

    def fallen(x, d, width, height, depth, tilt, skew):
        angle = math.radians(tilt)
        c, s = math.cos(angle), math.sin(angle)
        rise = (height*c+width*abs(s))/2-4*abs(s)
        ca, sa = math.cos(skew), math.sin(skew)
        def ring(z, inset):
            a, b = width/2-inset, depth/2-inset
            return [h.at(x+(u*c-z*s)*ca+sa*v, 840-rise-u*s-z*c, d+v*ca-(u*c-z*s)*sa)
                    for u, v in ((-a+6, -b), (a-6, -b), (a, -b+5), (a, b-5),
                                 (a-7, b), (-a+5, b), (-a, b-5), (-a, -b+5))]
        def paint(q, n):
            out = []
            for p in q:
                a, y, v = h.coords(p)
                t, depth_at = (a-x)*ca-(v-d)*sa, (v-d)*ca+(a-x)*sa
                u, z = t*c+(840-y-rise)*s, (840-y-rise)*c-t*s
                if abs(n.z) > .68: out.append((724+u*164/width, 629-depth_at*34/depth))
                else: out.append((176+(u if abs(n.y) > .65 else depth_at)*.78, 507-z*58/height))
            return h.A.face('top' if abs(n.z) > .68 else 'front', out)
        h.m.loft([ring(-height/2, 4), ring(5-height/2, 0), ring(height/2-5, 0), ring(height/2, 6)], paint)

    fallen(568, -25, 161, 75, 47, 19, .11)
    fallen(810, -23, 126, 57, 41, -13, -.18)
    for x, d, w, z, a in ((685, 13, 69, 48, 24), (650, -42, 70, 32, -17), (735, 87, 44, 27, 8),
                           (722, 153, 46, 26, -11), (703, 121, 39, 29, 9), (755, 28, 46, 23, -9)):
        fallen(x, d, w, z, 31, a, .23)
    leaf = lambda q, n: [h.A.uv('top', 600+(k%2)*10, 628-k*2) for k in range(len(q))]
    for x, d, z, count in ((448, -24, 76, 11), (602, -55, 31, 6), (720, -31, 40, 8), (916, -17, 51, 9)):
        h.grass(x, d, 840, z, count, leaf)
    return h


if __name__ == '__main__':
    fort_wall_broken().save()
