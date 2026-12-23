"""Six orthographic crops. Coordinates are drawing pixels from left, front and ground."""
from cutout import *


def views(sheet, index):
    for suffix, keys in (('', 'FR'), ('_back', 'BL'), ('_top', 'TU')):
        s = Sheet('props/'+sheet+suffix+'.webp',limit=.05 if sheet=='water_boats' and index==2 else .018)
        for row, key in enumerate(keys):
            h, w = s.solid.shape
            x, y = index*w//4, row*h//2
            mask = s.solid[y:y+h//2, x:x+w//4]
            v, u = np.where(mask)
            if len(u):
                yield key, s.cut((x+u.min(), y+v.min(), x+u.max()+1, y+v.max()+1), True)


class Drawing:
    def __init__(self, mesh, atlas, name, width, depth, height, scale):
        self.m, self.a, self.name = mesh, atlas, name
        self.w, self.d, self.h, self.k = width, depth, height, scale
        mesh.paint = self.paint
        mesh.edge = 0

    def p(self, x, y, z):
        return V((x-self.w/2, y-self.d/2, z))*self.k

    def uv(self, key, x, y):
        n = self.name+key
        h, w = self.a.solid[n].shape
        return self.a.uv(n, x*w, y*h)

    def sample(self, key, x, y):
        return lambda pts, q: [self.uv(key, x, y)]*len(pts)

    def project(self, key, pts):
        def xy(p):
            x, y, z = p/self.k
            u, v, t = .5+x/self.w, .5+y/self.d, 1-z/self.h
            return dict(F=(u,t), B=(1-u,t), R=(v,t), L=(1-v,t),
                        T=(u,1-v), U=(1-u,1-v))[key]
        return [self.uv(key, *xy(p)) for p in pts]

    def paint(self, pts, q):
        axis = max(range(3), key=lambda i: abs(q[i]))
        key = ('LR', 'FB', 'UT')[axis][q[axis] > 0]
        return self.project(key, pts)

    def box(self, x, X, y, Y, z, Z, paint=None, bevel=0):
        self.m.box(self.p(x,y,z), self.p(X,Y,Z), paint, bevel*self.k)

    def bar(self, a, b, radius, paint=None, sides=4):
        self.m.tube([self.p(*a), self.p(*b)], radius*self.k, sides, paint)

    def section(self, x, X, yz, paint=None):
        self.m.loft([[self.p(u,y,z) for y,z in yz] for u in (x,X)], paint, flat=True)
