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
                bounds = (x+u.min(), y+v.min(), x+u.max()+1, y+v.max()+1)
                # The zinc roof and fine grating contain studio-grey metal pixels.
                # Keep their enclosed detail, leaving the silhouette and ladder open.
                rgb,solid = s.cut(bounds,True)
                if sheet=='cricket_props' and index==1 and key in 'FB':
                    # The grey seams between white boards are painted grooves.
                    # Keep the original pixels, including their narrow dark cores.
                    region = np.s_[4:167,18:-18]
                    rgb[region] = s.rgb[bounds[1]:bounds[3],bounds[0]:bounds[2]][region]
                    solid[region] = True
                if sheet=='cricket_props' and index==2 and key in 'TU':
                    face = np.s_[14:46,13:-13] if key=='U' else np.s_[14:106,9:-9]
                    full,inside = s.cut(bounds)
                    rgb[face],solid[face] = full[face],inside[face]
                if sheet=='cricket_props' and index==3 and key in 'FB':
                    # The twenty reflectors are solid, including the grey highlights.
                    full,inside = s.cut(bounds)
                    rgb[:94],solid[:94] = full[:94],inside[:94]
                yield key,(rgb,solid)


class Drawing:
    def __init__(self, mesh, atlas, name, width, depth, height, scale):
        self.m, self.a, self.name = mesh, atlas, name
        self.w, self.d, self.h, self.k = width, depth, height, scale
        mesh.paint = self.paint
        mesh.edge = 0

    def p(self, x, y, z):
        return V((x-self.w/2, y-self.d/2, z))*self.k

    def uv(self, key, x, y):
        if key=='R' and self.name+'R' not in self.a.solid: key='S'
        n = self.name+key
        h, w = self.a.solid[n].shape
        return self.a.uv(n, x*w, y*h)

    def unfold_edges(self, ob):
        """A clipped silhouette can put three corners on a line. Unwrap those
        triangles in their own plane on nearby solid paint in the same crop."""
        mesh = ob.data
        layer = mesh.uv_layers[0].data
        patches = {}
        for face in mesh.polygons:
            loops = list(face.loop_indices)
            a,b,c = [layer[i].uv.copy() for i in loops]
            if abs((b-a).cross(c-a)) > 1e-12:
                continue
            u,v = (a+b+c)/3
            for name,(x,y,sx,sy,l,t,r,bottom) in self.a.at.items():
                if not name.startswith(self.name): continue
                px,py = (u*self.a.size-x)/sx, ((1-v)*self.a.size-y)/sy
                if -1 <= px <= r-l+1 and -1 <= py <= bottom-t+1:
                    break
            else:
                raise ValueError((self.name,u,v))
            if name not in patches:
                mask = self.a.solid[name]
                for radius in (5,3,2,1):
                    windows = np.lib.stride_tricks.sliding_window_view(mask,(2*radius+1,)*2)
                    rows,cols = np.where(windows.all(axis=(2,3)))
                    if len(rows): break
                patches[name] = rows+radius+.5,cols+radius+.5,radius
            rows,cols,radius = patches[name]
            i = ((rows-py)**2+(cols-px)**2).argmin()
            pts = [mesh.vertices[j].co for j in face.vertices]
            axis = max((p-pts[j-1] for j,p in enumerate(pts)),key=lambda e:e.length).normalized()
            across = face.normal.cross(axis)
            plane = np.array([(p.dot(axis),p.dot(across)) for p in pts])
            plane -= (plane.min(0)+plane.max(0))/2
            plane *= radius/np.abs(plane).max()
            for j,(du,dv) in zip(loops,plane):
                layer[j].uv = ((x+(cols[i]+du)*sx)/self.a.size,
                               1-(y+(rows[i]+dv)*sy)/self.a.size)
        mesh.update()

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

    def strip(self, key, left, top, right, bottom):
        """Lay the long edge of a beam along an actual strip of its material."""
        if key=='R' and self.name+'R' not in self.a.solid: key='S'
        h,w = self.a.solid[self.name+key].shape
        def paint(pts,q):
            edge = max((p-pts[i-1] for i,p in enumerate(pts)),key=lambda e:e.length)
            u = edge.normalized()
            v = q.cross(u)
            a,b = [(min(p.dot(axis) for p in pts),max(p.dot(axis) for p in pts)) for axis in (u,v)]
            sx,sy = abs(right-left)*w,abs(bottom-top)*h
            if sx<sy:
                u,v,a,b = v,u,b,a
            scale = min(sx/(a[1]-a[0]),sy/(b[1]-b[0]),1.5/self.k)
            return [self.uv(key,(left+right)/2+(p.dot(u)-sum(a)/2)*scale/w,
                            (top+bottom)/2+(p.dot(v)-sum(b)/2)*scale/h) for p in pts]
        return paint
