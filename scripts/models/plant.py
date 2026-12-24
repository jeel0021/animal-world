"""One way to build every plant as a real, reusable model: a solid trunk, solid branches that fork from it, and leafy twigs that grow out of closed leaf masses.
Used by nature.py and wild.py. Every corner carries how it moves in the wind, read by Tree.gdshader:
R the whole plant, 0 at the foot and 1 at the top. G the branch, 0 at its fork and 1 at its end. B the leaf edge, 0 on wood. A a number of its own for every branch."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector as V
from flora import F, px, pic, made, TAU
UP = V((0, 0, 1))

class Plant:
    def __init__(self, name, height, seed=1):
        self.name, self.H, self.rnd = name, height, random.Random(seed); self.v, self.f, self.uv, self.col, self.nor = [], [], [], [], []; self.fork, self.reach, self.id = None, 1, 0; self.foot = 0   # height where it starts to move: the rim of a pot. A hanging plant has a height below zero.
    def branch(self, number, fork, reach):
        """Everything made after this hangs on one branch and swings with it. reach: metres from the fork to its end."""
        self.fork, self.reach, self.id = V(fork), reach, .05+.85*((number*.618) % 1)
    def wood(self): self.fork = None; self.id = .05
    def sway(self, p, leaf): return (min(max((p.z-self.foot)/(self.H-self.foot), 0), 1)**2, min((p-self.fork).length/self.reach, 1)**1.5 if self.fork else 0, leaf, self.id)
    def face(self, pts, uv, leaf=None, normal=None):
        """normal: one for each corner, or none for the true one."""
        pts = [V(p) for p in pts]; n = (pts[1]-pts[0]).cross(pts[2]-pts[0])
        if n.length < 1e-9 and len(pts) > 3: n = (pts[2]-pts[0]).cross(pts[3]-pts[0])
        k = len(self.v); self.v += pts; self.f.append(tuple(range(k, k+len(pts)))); self.uv += uv; self.nor += [V(q).normalized() for q in normal] if normal else [n.normalized()]*len(pts); self.col += [self.sway(p, l) for p, l in zip(pts, leaf or [0]*len(pts))]
    def limb(self, path, picture, crop, sides=6, tip=True, alt=False):
        """Round wood along (x, y, z, radius). crop: a clean window of bark, left, right, top, bottom. The bark turns back halfway round, so there is no seam. alt: every face takes the whole window, turned over each time, for an odd number of sides where one face would else be striped."""
        u0, u1, v0, v1 = crop; P = [V(p[:3]) for p in path]; up = None; rings = []; dirs = []
        for i, p in enumerate(P):
            d = ((P[min(i+1, len(P)-1)]-p).normalized()+(p-P[max(i-1, 0)]).normalized()).normalized(); up = (V((0, 1, 0)) if abs(d.z) > .7 else UP) if up is None else up; up = (up-d*up.dot(d)).normalized(); w = d.cross(up); dirs.append([up*math.cos(TAU*j/sides)+w*math.sin(TAU*j/sides) for j in range(sides)]); rings.append([p+q*path[i][3] for q in dirs[-1]])
        f = lambda j: u0+(u1-u0)*(1-abs(j/sides*2-1)); t = lambda i: v1 if i % 2 == 0 else v0
        for i in range(len(P)-1):
            for j in range(sides): k = (j+1) % sides; a, b = ((u0, u1) if j % 2 == 0 else (u1, u0)) if alt else (f(j), f(j+1)); self.face([rings[i][j], rings[i][k], rings[i+1][k], rings[i+1][j]], [px(picture, a, t(i)), px(picture, b, t(i)), px(picture, b, t(i+1)), px(picture, a, t(i+1))], None, [dirs[i][j], dirs[i][k], dirs[i+1][k], dirs[i+1][j]])
    def mass(self, at, size, picture, crop, light, sides=6):
        """The closed, shaded inside of a leafy part, so nobody looks through it. Its corners are uneven and the twigs cover it."""
        at = V(at); u0, u1, v0, v1 = crop; r = self.rnd; pts = [at+V((0, 0, size[2]*.9))]; turn = r.random()*TAU
        for e, s in ((.55, 0), (-.35, .5)):
            for j in range(sides): a = turn+TAU*(j+s)/sides; g = r.uniform(.84, 1.06); pts.append(at+V((math.cos(a)*math.cos(e)*size[0]*g, math.sin(a)*math.cos(e)*size[1]*g, math.sin(e)*size[2]*g)))
        pts.append(at-V((0, 0, size[2]*.62))); a = lambda j: 1+j % sides; b = lambda j: 1+sides+j % sides; F_ = []
        for j in range(sides): F_ += [(0, a(j), a(j+1)), (a(j), b(j), a(j+1)), (a(j+1), b(j), b(j+1)), (b(j), len(pts)-1, b(j+1))]
        for t in F_:
            q = [pts[i] for i in t]; n = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); x = n.cross(UP); x = x.normalized() if x.length > .1 else V((1, 0, 0)); y = n.cross(x); c = sum(q, V())/3; k = 1/(max(size)*2.1); o = r.uniform(.35, .65), r.uniform(.35, .65)
            self.face(q, [px(picture, u0+(u1-u0)*min(max(o[0]+(p-c).dot(x)*k, 0), 1), v0+(v1-v0)*min(max(o[1]+(p-c).dot(y)*k, 0), 1)) for p in q], [.35]*3, [(p-V(light)).normalized()+n*.35 for p in q])
    def twig(self, picture, at, along, face, length, box=(0, 1, 0, 1), stem=.5, bend=.25, light=(0, 0, 0), steps=2):
        """A leafy twig from its own picture, whose stem starts at the left edge. It leaves the wood at `at`, grows `along`, shows its face to `face` and bends down to its end. stem: how high the stem starts in the picture, from the top."""
        at = V(at); d = V(along).normalized(); n = V(face); n = (n-d*n.dot(d)).normalized(); s = n.cross(d); h, w = pic[picture].shape; u0, u1, v0, v1 = box; W = length*(h*(v1-v0))/(w*abs(u1-u0)); rows = []; p = at.copy()
        for i in range(steps+1): rows.append((p+s*W*stem, p-s*W*(1-stem), i/steps)); e = (d-n*bend*2*(i+.5)/steps).normalized(); p = p+e*length/steps
        for (a, b, i), (c, e, j) in zip(rows, rows[1:]): q = [b, e, c, a]; self.face(q, [px(picture, u0+(u1-u0)*i, v1), px(picture, u0+(u1-u0)*j, v1), px(picture, u0+(u1-u0)*j, v0), px(picture, u0+(u1-u0)*i, v0)], [.15+.85*i, .15+.85*j, .15+.85*j, .15+.85*i], [(o-V(light)).normalized()+n*.25+V((0, 0, .25)) for o in q])
    def leafy(self, at, size, twigs, count, length, light, low=-.55, top_twigs=None, split=.35, radial=.72, **k):
        """Twigs all round one leaf mass, laid over each other like tiles: they grow out of it and show their face outwards. twigs: pictures with their box and stem."""
        at = V(at); r = self.rnd
        for i in range(count):
            z = 1-(i+.5)/count*(1-low); a = i*2.39996+r.uniform(-.25, .25); c = math.sqrt(max(0, 1-z*z)); n = V((math.cos(a)*c, math.sin(a)*c, z)); p = at+V((n.x*size[0], n.y*size[1], n.z*size[2]))*radial; side = n.cross(UP); side = side.normalized() if side.length > .1 else V((math.cos(a), math.sin(a), 0)); down = side.cross(n) if side.cross(n).z < 0 else -side.cross(n); q = r.uniform(-1.1, 1.1); t = (down*math.cos(q)+side*math.sin(q)); pool = top_twigs if (top_twigs and z >= split) else twigs; picture, box, stem = pool[i % len(pool)]; L = length*r.uniform(.82, 1.15)
            self.twig(picture, p-t*L*.42, t*.86+n*.62, n, L, box, stem, light=light, **k)
    def petal(self, picture, a, path, width=1, box=(0, 1, 0, 1), light=(0, 0, 0), flip=False, fold=0):
        """One bent panel of a low plant, leaning out from the middle towards the angle a and showing its face outwards. path: (distance from the middle, height, place in the picture from the top), from the foot up. width: metres at each point, or one for all. fold: how far its middle stands out, for a rounded panel."""
        d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); u0, u1, v0, v1 = box; u0, u1 = (u1, u0) if flip else (u0, u1); W = width if isinstance(width, (tuple, list)) else [width]*len(path); cols = (0, .5, 1) if fold else (0, 1); L = V(light); R = []
        for (r, z, v), w in zip(path, W): R.append([(d*(r+(fold if c == .5 else 0))+s*w*(c-.5)+V((0, 0, z)), px(picture, u0+(u1-u0)*c, v0+(v1-v0)*v)) for c in cols])
        k = len(R)-1
        for i, (x, y) in enumerate(zip(R, R[1:])):
            for j in range(len(cols)-1): q = [x[j], x[j+1], y[j+1], y[j]]; self.face([p for p, _ in q], [t for _, t in q], [i/k, i/k, (i+1)/k, (i+1)/k], [(p-L).normalized()+d*.25+V((0, 0, .35)) for p, _ in q])
    def build(self):
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.v, [], self.f); me.uv_layers.new(name='UV').data.foreach_set('uv', np.array(self.uv, np.float32).ravel()); a = me.attributes.new('turned', 'FLOAT_VECTOR', 'CORNER'); a.data.foreach_set('vector', np.array(self.nor, np.float32).ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.array(self.col, np.float32).ravel()); me.materials.append(F.M)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); n = np.empty(len(me.loops)*3, np.float32); me.attributes['turned'].data.foreach_get('vector', n); me.attributes.remove(me.attributes['turned']); me.normals_split_custom_set([tuple(q) for q in n.reshape(-1, 3)]); me.color_attributes.active_color_index = me.color_attributes.render_color_index = 0
        o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o); o.parent = F.root; made.append(o); print('PLANT', self.name, len(me.polygons), 'triangles', tuple(round(q, 2) for q in o.dimensions)); return o
